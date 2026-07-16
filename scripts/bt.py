#!/usr/bin/env python3
"""BalloonTopic Drift Guard.

Captures a compact, structured feature handoff and compares it with later Git
history so developers can see when saved AI context has become stale.

The CLI uses only Python's standard library. Set OPENAI_API_KEY to use GPT-5.6,
or pass --demo for a deterministic, offline walkthrough.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


BT_DIR = Path(".balloontopic")
TOPICS_DIR = BT_DIR / "topics"
ACTIVE_FILE = BT_DIR / "active.json"
DEFAULT_MODEL = "gpt-5.6"
MAX_DIFF_CHARS = 36_000
MAX_COMMITS = 12


class BalloonError(RuntimeError):
    """A user-facing BalloonTopic failure."""


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def run_git(*args: str, check: bool = True) -> str:
    result = subprocess.run(
        ["git", *args],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if check and result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip() or "Git command failed."
        raise BalloonError(detail)
    return result.stdout.strip()


def ensure_git_repo() -> None:
    if run_git("rev-parse", "--is-inside-work-tree", check=False) != "true":
        raise BalloonError("Run BalloonTopic inside a Git repository.")


def read_json(path: Path) -> dict[str, Any]:
    try:
        with path.open(encoding="utf-8") as handle:
            value = json.load(handle)
    except FileNotFoundError as exc:
        raise BalloonError(f"Missing {path}. Run `bt init` first.") from exc
    except json.JSONDecodeError as exc:
        raise BalloonError(f"{path} contains invalid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise BalloonError(f"{path} must contain a JSON object.")
    return value


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2, ensure_ascii=False)
        handle.write("\n")


def topic_path(topic_id: str) -> Path:
    if not re.fullmatch(r"[a-zA-Z0-9._-]+", topic_id):
        raise BalloonError("Topic IDs may contain only letters, numbers, dots, underscores, and hyphens.")
    return TOPICS_DIR / f"{topic_id}.json"


def active_topic_id() -> str:
    data = read_json(ACTIVE_FILE)
    topic_id = data.get("active_topic_id")
    if not topic_id:
        raise BalloonError("No active topic. Use `bt set-active <id>` or pass a topic ID.")
    return str(topic_id)


def load_topic(topic_id: str | None) -> tuple[Path, dict[str, Any]]:
    resolved = topic_id or active_topic_id()
    path = topic_path(resolved)
    return path, read_json(path)


def resolve_ref(ref: str) -> str:
    candidates = [ref]
    if not ref.startswith("origin/"):
        candidates.insert(0, f"origin/{ref}")
    for candidate in candidates:
        sha = run_git("rev-parse", "--verify", candidate, check=False)
        if sha:
            return candidate
    return ref


def changed_files_between(old_sha: str, new_ref: str) -> list[dict[str, str]]:
    if not old_sha or not run_git("rev-parse", "--verify", f"{old_sha}^{{commit}}", check=False):
        return []
    output = run_git("diff", "--name-status", old_sha, new_ref, check=False)
    changes: list[dict[str, str]] = []
    for line in output.splitlines():
        parts = line.split("\t")
        if len(parts) >= 2:
            changes.append({"status": parts[0], "path": parts[-1]})
    return changes


def compact_commits(revision: str) -> list[str]:
    output = run_git(
        "log",
        f"-{MAX_COMMITS}",
        "--pretty=format:%h %s",
        revision,
        check=False,
    )
    return [line for line in output.splitlines() if line.strip()]


def repo_snapshot(topic: dict[str, Any]) -> dict[str, Any]:
    ensure_git_repo()
    branch = run_git("branch", "--show-current") or "(detached)"
    head_sha = run_git("rev-parse", "HEAD")
    base_branch = str(topic.get("base_branch") or "main")
    base_ref = resolve_ref(base_branch)
    base_sha = run_git("rev-parse", base_ref, check=False) or head_sha
    status = run_git("status", "--short", check=False)
    diff_stat = run_git("diff", "--stat", "HEAD", check=False)
    diff = run_git("diff", "--unified=1", "HEAD", check=False)
    staged_diff = run_git("diff", "--cached", "--unified=1", check=False)
    combined_diff = "\n".join(part for part in [diff, staged_diff] if part)
    if len(combined_diff) > MAX_DIFF_CHARS:
        combined_diff = combined_diff[:MAX_DIFF_CHARS] + "\n… diff truncated by BalloonTopic …"
    changed = run_git("diff", "--name-only", "HEAD", check=False).splitlines()
    staged = run_git("diff", "--cached", "--name-only", check=False).splitlines()
    changed_files = sorted({path for path in [*changed, *staged] if path})
    return {
        "branch": branch,
        "head_sha": head_sha,
        "base_branch": base_branch,
        "base_ref": base_ref,
        "base_sha": base_sha,
        "status": status,
        "diff_stat": diff_stat,
        "diff": combined_diff,
        "changed_files": changed_files,
        "recent_commits": compact_commits("HEAD"),
    }


CAPSULE_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "summary": {"type": "string"},
        "completed": {"type": "array", "items": {"type": "string"}},
        "next_actions": {"type": "array", "items": {"type": "string"}},
        "key_files": {"type": "array", "items": {"type": "string"}},
        "decisions": {"type": "array", "items": {"type": "string"}},
        "assumptions": {"type": "array", "items": {"type": "string"}},
        "must_understand": {"type": "array", "items": {"type": "string"}},
        "infrastructure": {"type": "array", "items": {"type": "string"}},
        "verification": {"type": "array", "items": {"type": "string"}},
        "risk_files": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "summary",
        "completed",
        "next_actions",
        "key_files",
        "decisions",
        "assumptions",
        "must_understand",
        "infrastructure",
        "verification",
        "risk_files",
    ],
}


DRIFT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "status": {"type": "string", "enum": ["clear", "review", "blocked"]},
        "welcome_back": {"type": "string"},
        "drift": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "severity": {"type": "string", "enum": ["info", "warning", "critical"]},
                    "message": {"type": "string"},
                    "evidence": {"type": "string"},
                },
                "required": ["severity", "message", "evidence"],
            },
        },
        "must_understand": {"type": "array", "items": {"type": "string"}},
        "recommended_next_action": {"type": "string"},
        "verification": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "status",
        "welcome_back",
        "drift",
        "must_understand",
        "recommended_next_action",
        "verification",
    ],
}


EXPLAIN_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "feature": {"type": "string"},
        "purpose": {"type": "string"},
        "data_flow": {"type": "array", "items": {"type": "string"}},
        "boundaries": {"type": "array", "items": {"type": "string"}},
        "human_decisions": {"type": "array", "items": {"type": "string"}},
        "failure_modes": {"type": "array", "items": {"type": "string"}},
        "files_to_read": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "path": {"type": "string"},
                    "reason": {"type": "string"},
                },
                "required": ["path", "reason"],
            },
        },
    },
    "required": [
        "feature",
        "purpose",
        "data_flow",
        "boundaries",
        "human_decisions",
        "failure_modes",
        "files_to_read",
    ],
}


def extract_response_text(response: dict[str, Any]) -> str:
    output_text = response.get("output_text")
    if isinstance(output_text, str) and output_text:
        return output_text
    for item in response.get("output", []):
        for content in item.get("content", []):
            text = content.get("text")
            if isinstance(text, str) and text:
                return text
    raise BalloonError("OpenAI returned no text output.")


def call_openai(
    *,
    name: str,
    instructions: str,
    input_text: str,
    schema: dict[str, Any],
    model: str,
) -> dict[str, Any]:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise BalloonError(
            "OPENAI_API_KEY is not set. Export it to use GPT-5.6, or add `--demo` for offline mode."
        )
    payload = {
        "model": model,
        "instructions": instructions,
        "input": input_text,
        "reasoning": {"effort": "medium"},
        "text": {
            "format": {
                "type": "json_schema",
                "name": name,
                "strict": True,
                "schema": schema,
            }
        },
    }
    request = urllib.request.Request(
        "https://api.openai.com/v1/responses",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            body = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise BalloonError(f"OpenAI request failed ({exc.code}): {detail}") from exc
    except urllib.error.URLError as exc:
        raise BalloonError(f"Could not reach OpenAI: {exc.reason}") from exc
    try:
        parsed = json.loads(extract_response_text(body))
    except json.JSONDecodeError as exc:
        raise BalloonError("GPT-5.6 returned invalid structured JSON.") from exc
    if not isinstance(parsed, dict):
        raise BalloonError("GPT-5.6 returned an unexpected response.")
    return parsed


def known_paths(snapshot: dict[str, Any], topic: dict[str, Any]) -> list[str]:
    values = [
        *snapshot.get("changed_files", []),
        *topic.get("key_files", []),
    ]
    return sorted({str(value) for value in values if value})


def demo_capsule(topic: dict[str, Any], snapshot: dict[str, Any]) -> dict[str, Any]:
    files = known_paths(snapshot, topic)
    title = str(topic.get("title") or topic.get("id") or "Current feature")
    todos = [
        str(item.get("text"))
        for item in topic.get("todos", [])
        if isinstance(item, dict) and not item.get("done") and item.get("text")
    ]
    progress = [str(item) for item in topic.get("progress", []) if item]
    risky = [
        path
        for path in files
        if re.search(r"(schema|migration|auth|config|env|queue|database|model)", path, re.I)
    ]
    return {
        "summary": f"{title} is saved as a drift-aware handoff on {snapshot['branch']}.",
        "completed": progress[-4:] or ["Captured the current branch, Git evidence, and working state."],
        "next_actions": todos[:4] or ["Review the saved diff and continue from the first unfinished change."],
        "key_files": files[:12],
        "decisions": ["Git history remains the evidence source; the capsule is an explanation layer."],
        "assumptions": [f"The feature still targets {snapshot['base_branch']} without incompatible changes."],
        "must_understand": [
            "The feature boundary and shared contracts it depends on.",
            "Which generated changes require human review before merge.",
            "How to verify behavior before deployment.",
        ],
        "infrastructure": risky[:6],
        "verification": ["git status --short", "git diff --check"],
        "risk_files": risky[:8],
    }


def capsule_prompt(topic: dict[str, Any], snapshot: dict[str, Any]) -> str:
    prompt_data = {
        "topic": topic,
        "repository": snapshot,
        "allowed_file_paths": known_paths(snapshot, topic),
    }
    return json.dumps(prompt_data, indent=2)


def capture(topic_id: str | None, *, demo: bool, model: str) -> dict[str, Any]:
    path, topic = load_topic(topic_id)
    snapshot = repo_snapshot(topic)
    if demo:
        analysis = demo_capsule(topic, snapshot)
        generated_by = "offline-demo"
    else:
        analysis = call_openai(
            name="balloon_context_capsule",
            model=model,
            schema=CAPSULE_SCHEMA,
            instructions=(
                "You are BalloonTopic Drift Guard. Create a compact engineering handoff from Git "
                "evidence. Focus on decisions, assumptions, shared infrastructure, verification, "
                "and what a human must understand. Never claim work not supported by the provided "
                "topic or repository evidence. Only return file paths from allowed_file_paths."
            ),
            input_text=capsule_prompt(topic, snapshot),
        )
        generated_by = model
    capsule = {
        "version": 1,
        "captured_at": now_iso(),
        "generated_by": generated_by,
        "head_sha": snapshot["head_sha"],
        "base_sha": snapshot["base_sha"],
        "branch": snapshot["branch"],
        **analysis,
    }
    topic["capsule"] = capsule
    topic["last_active"] = now_iso()
    if analysis.get("key_files"):
        topic["key_files"] = analysis["key_files"]
    write_json(path, topic)
    return capsule


def drift_evidence(topic: dict[str, Any]) -> dict[str, Any]:
    capsule = topic.get("capsule")
    if not isinstance(capsule, dict):
        raise BalloonError("This topic has no capsule. Run `bt capture` before resuming it.")
    base_branch = str(topic.get("base_branch") or "main")
    base_ref = resolve_ref(base_branch)
    current_base_sha = run_git("rev-parse", base_ref, check=False)
    current_head = run_git("rev-parse", "HEAD")
    base_changes = changed_files_between(str(capsule.get("base_sha") or ""), base_ref)
    branch_changes = changed_files_between(str(capsule.get("head_sha") or ""), current_head)
    changed_paths = sorted(
        {
            item["path"]
            for item in [*base_changes, *branch_changes]
            if item.get("path")
        }
    )
    relevant = set(str(value) for value in capsule.get("key_files", []))
    relevant.update(str(value) for value in capsule.get("risk_files", []))
    overlaps = sorted(path for path in changed_paths if path in relevant)
    return {
        "current_head_sha": current_head,
        "current_base_sha": current_base_sha,
        "base_ref": base_ref,
        "base_changes": base_changes,
        "branch_changes": branch_changes,
        "changed_paths": changed_paths,
        "direct_overlaps": overlaps,
        "commits_since_capture": compact_commits(f"{capsule.get('head_sha')}..HEAD"),
    }


def demo_drift(topic: dict[str, Any], evidence: dict[str, Any]) -> dict[str, Any]:
    capsule = topic["capsule"]
    changes = evidence["changed_paths"]
    overlaps = evidence["direct_overlaps"]
    risk_pattern = re.compile(r"(schema|migration|auth|config|env|queue|database|model)", re.I)
    risky = [path for path in changes if risk_pattern.search(path)]
    drift: list[dict[str, str]] = []
    for path in overlaps:
        drift.append(
            {
                "severity": "critical",
                "message": f"A saved feature dependency changed: {path}",
                "evidence": path,
            }
        )
    for path in risky:
        if path not in overlaps:
            drift.append(
                {
                    "severity": "warning",
                    "message": f"Shared infrastructure may have drifted: {path}",
                    "evidence": path,
                }
            )
    if not drift and changes:
        drift.append(
            {
                "severity": "info",
                "message": f"{len(changes)} repository file(s) changed since capture; no direct overlap was found.",
                "evidence": ", ".join(changes[:4]),
            }
        )
    status = "blocked" if overlaps else ("review" if changes else "clear")
    title = str(topic.get("title") or topic.get("id") or "feature")
    return {
        "status": status,
        "welcome_back": f"{title} restored from its context capsule.",
        "drift": drift,
        "must_understand": capsule.get("must_understand", [])[:4],
        "recommended_next_action": (
            f"Review {overlaps[0]} before continuing."
            if overlaps
            else (
                "Review the repository changes, then continue with the first saved next action."
                if changes
                else (capsule.get("next_actions") or ["Continue from the saved feature plan."])[0]
            )
        ),
        "verification": capsule.get("verification", [])[:5],
    }


def resume(topic_id: str | None, *, demo: bool, model: str) -> dict[str, Any]:
    _, topic = load_topic(topic_id)
    ensure_git_repo()
    evidence = drift_evidence(topic)
    if demo:
        return demo_drift(topic, evidence)
    return call_openai(
        name="balloon_drift_report",
        model=model,
        schema=DRIFT_SCHEMA,
        instructions=(
            "You are BalloonTopic Drift Guard. Compare a saved feature capsule with current Git "
            "evidence. Identify stale assumptions and shared-contract risk without exaggeration. "
            "Every drift finding must cite an exact changed file path or commit from the evidence. "
            "If evidence is insufficient, say review rather than inventing a conflict."
        ),
        input_text=json.dumps(
            {"topic": topic, "drift_evidence": evidence},
            indent=2,
        ),
    )


def demo_explanation(topic: dict[str, Any]) -> dict[str, Any]:
    capsule = topic.get("capsule") or {}
    key_files = [str(path) for path in capsule.get("key_files", [])]
    return {
        "feature": str(topic.get("title") or topic.get("id") or "Current feature"),
        "purpose": str(capsule.get("summary") or topic.get("description") or "No purpose saved."),
        "data_flow": capsule.get("infrastructure", [])[:5]
        or ["Input enters the feature boundary.", "Business logic changes state.", "Verification confirms the result."],
        "boundaries": capsule.get("assumptions", [])[:5],
        "human_decisions": capsule.get("must_understand", [])[:5],
        "failure_modes": [
            "Saved assumptions may be stale after shared files change.",
            "Generated code may pass locally while deployment configuration remains incomplete.",
        ],
        "files_to_read": [
            {"path": path, "reason": "Saved as a key file for this feature."}
            for path in key_files[:8]
        ],
    }


def explain(topic_id: str | None, *, demo: bool, model: str) -> dict[str, Any]:
    _, topic = load_topic(topic_id)
    capsule = topic.get("capsule")
    if not isinstance(capsule, dict):
        raise BalloonError("This topic has no capsule. Run `bt capture` first.")
    if demo:
        return demo_explanation(topic)
    return call_openai(
        name="balloon_feature_brief",
        model=model,
        schema=EXPLAIN_SCHEMA,
        instructions=(
            "Explain only the architecture relevant to this feature. Help an AI-assisted developer "
            "understand shared boundaries, data flow, failure modes, and decisions that must remain "
            "human-owned. Do not provide a generic repository overview. Reference only file paths "
            "present in the capsule."
        ),
        input_text=json.dumps({"topic": topic}, indent=2),
    )


def print_heading(text: str) -> None:
    print(f"\n{text}")
    print("─" * min(len(text), 72))


def print_list(items: list[Any], empty: str = "None recorded.") -> None:
    if not items:
        print(f"  {empty}")
        return
    for item in items:
        print(f"  • {item}")


def render_capsule(capsule: dict[str, Any]) -> None:
    print(f"\n🎈 Context captured at {capsule['captured_at']}")
    print(f"   Branch: {capsule['branch']}  ·  Model: {capsule['generated_by']}")
    print_heading("Feature state")
    print(capsule["summary"])
    print_heading("Completed")
    print_list(capsule["completed"])
    print_heading("Next actions")
    print_list(capsule["next_actions"])
    print_heading("Human attention")
    print_list(capsule["must_understand"])
    print_heading("Verification")
    print_list(capsule["verification"])


def render_drift(report: dict[str, Any]) -> None:
    icons = {"clear": "✓", "review": "!", "blocked": "×"}
    print(f"\n{icons.get(report['status'], '•')} {report['welcome_back']}")
    print(f"  Status: {report['status'].upper()}")
    print_heading("Repository drift")
    if not report["drift"]:
        print("  ✓ No repository drift detected from the available Git evidence.")
    for item in report["drift"]:
        marker = {"info": "•", "warning": "!", "critical": "×"}.get(item["severity"], "•")
        print(f"  {marker} {item['message']}")
        print(f"    Evidence: {item['evidence']}")
    print_heading("You must understand")
    print_list(report["must_understand"])
    print_heading("Recommended next action")
    print(f"  {report['recommended_next_action']}")
    print_heading("Verify")
    print_list(report["verification"])


def render_explanation(report: dict[str, Any]) -> None:
    print(f"\n◎ {report['feature']}")
    print(report["purpose"])
    print_heading("Relevant data flow")
    print_list(report["data_flow"])
    print_heading("System boundaries")
    print_list(report["boundaries"])
    print_heading("Human-owned decisions")
    print_list(report["human_decisions"])
    print_heading("Failure modes")
    print_list(report["failure_modes"])
    print_heading("Read these files")
    if not report["files_to_read"]:
        print("  No key files were captured.")
    for item in report["files_to_read"]:
        print(f"  • {item['path']} — {item['reason']}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bt",
        description="Persistent, drift-aware context for AI-assisted development.",
    )
    parser.add_argument(
        "--model",
        default=os.environ.get("BALLOONTOPIC_MODEL", DEFAULT_MODEL),
        help=f"OpenAI model (default: {DEFAULT_MODEL})",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        default=os.environ.get("BALLOONTOPIC_DEMO") == "1",
        help="Run without an API key using deterministic local analysis.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    for name, help_text in [
        ("capture", "Capture the current feature context."),
        ("resume", "Compare saved context with current Git history."),
        ("explain", "Explain only the architecture relevant to a feature."),
    ]:
        command = subparsers.add_parser(name, help=help_text)
        command.add_argument("topic", nargs="?", help="Topic ID (defaults to active topic).")
        command.add_argument("--json", action="store_true", help="Print machine-readable JSON.")
        command.add_argument(
            "--demo",
            action="store_true",
            dest="command_demo",
            help="Run this command without an API key.",
        )
        command.add_argument(
            "--model",
            dest="command_model",
            help="Override the OpenAI model for this command.",
        )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    demo = args.demo or args.command_demo
    model = args.command_model or args.model
    try:
        if args.command == "capture":
            result = capture(args.topic, demo=demo, model=model)
            renderer = render_capsule
        elif args.command == "resume":
            result = resume(args.topic, demo=demo, model=model)
            renderer = render_drift
        else:
            result = explain(args.topic, demo=demo, model=model)
            renderer = render_explanation
        if args.json:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            renderer(result)
        return 0
    except BalloonError as exc:
        print(f"BalloonTopic: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
