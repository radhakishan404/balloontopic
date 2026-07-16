#!/usr/bin/env python3
"""Create and run the complete BalloonTopic Drift Guard demo."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BT = ROOT / "scripts" / "bt.py"


def run(repo: Path, *command: str, capture: bool = False) -> str:
    result = subprocess.run(
        command,
        cwd=repo,
        text=True,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
        check=True,
    )
    return result.stdout.strip() if capture else ""


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def build_demo_repo(repo: Path) -> None:
    run(repo, "git", "init", "-b", "main")
    run(repo, "git", "config", "user.name", "BalloonTopic Demo")
    run(repo, "git", "config", "user.email", "demo@balloontopic.dev")
    write(repo / ".gitignore", ".balloontopic/\n")
    write(
        repo / "shared" / "user_schema.py",
        '"""Shared identity contract."""\n\nUSER_ID_TYPE = "integer"\n',
    )
    write(
        repo / "payments" / "retry.py",
        '"""Retry failed payments."""\n\n\ndef retry_payment(user_id: int) -> int:\n'
        '    """Return the user ID queued for retry."""\n'
        "    return user_id\n",
    )
    run(repo, "git", "add", ".")
    run(repo, "git", "commit", "-m", "Create payment and shared identity contracts")
    run(repo, "git", "switch", "-c", "feature/payment-retry")

    topic = {
        "id": "payment-retry",
        "title": "Payment Retry",
        "branch": "feature/payment-retry",
        "base_branch": "main",
        "status": "active",
        "created_at": "2026-07-16T00:00:00Z",
        "last_active": "2026-07-16T00:00:00Z",
        "description": "Retry failed payments using the shared user identifier.",
        "progress": ["Added the retry entry point."],
        "todos": [{"text": "Add integration coverage", "done": False}],
        "key_files": ["payments/retry.py", "shared/user_schema.py"],
        "notes": "Retry payloads currently use integer user IDs.",
        "deploy_notes": "Run payment integration tests before deployment.",
        "pr": None,
    }
    write(
        repo / ".balloontopic" / "topics" / "payment-retry.json",
        json.dumps(topic, indent=2) + "\n",
    )
    write(
        repo / ".balloontopic" / "active.json",
        json.dumps({"active_topic_id": "payment-retry"}, indent=2) + "\n",
    )


def introduce_drift(repo: Path) -> None:
    run(repo, "git", "switch", "main")
    write(
        repo / "shared" / "user_schema.py",
        '"""Shared identity contract."""\n\nUSER_ID_TYPE = "uuid"\n',
    )
    write(
        repo / "migrations" / "024_user_uuid.sql",
        "ALTER TABLE users ALTER COLUMN id TYPE uuid USING gen_random_uuid();\n",
    )
    run(repo, "git", "add", ".")
    run(repo, "git", "commit", "-m", "Migrate shared user identifiers to UUID")
    run(repo, "git", "switch", "feature/payment-retry")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(line_buffering=True)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--path",
        type=Path,
        help="Create the demo at this path instead of a temporary directory.",
    )
    parser.add_argument(
        "--keep",
        action="store_true",
        help="Keep an automatically created temporary demo repository.",
    )
    args = parser.parse_args()

    temporary = args.path is None
    repo = args.path.resolve() if args.path else Path(tempfile.mkdtemp(prefix="balloontopic-demo-"))
    if args.path:
        repo.mkdir(parents=True, exist_ok=True)
        if any(repo.iterdir()):
            raise SystemExit(f"Demo path must be empty: {repo}")

    print("\nBALLOONTOPIC DRIFT GUARD — COMPLETE OFFLINE DEMO")
    print("================================================")
    print(f"Demo repository: {repo}\n")

    try:
        build_demo_repo(repo)
        print("1. CAPTURE PAYMENT FEATURE")
        print("--------------------------")
        run(repo, "python3", str(BT), "capture", "payment-retry", "--demo")

        print("\n2. CHANGE A SHARED CONTRACT ON MAIN")
        print("-----------------------------------")
        introduce_drift(repo)
        print("main: shared/user_schema.py changed from integer IDs to UUIDs")

        print("\n3. RESUME THE PAYMENT FEATURE")
        print("-----------------------------")
        run(repo, "python3", str(BT), "resume", "payment-retry", "--demo")

        print("\n4. EXPLAIN WHAT THE DEVELOPER MUST UNDERSTAND")
        print("---------------------------------------------")
        run(repo, "python3", str(BT), "explain", "payment-retry", "--demo")
    finally:
        if temporary and not args.keep:
            shutil.rmtree(repo, ignore_errors=True)

    if not temporary or args.keep:
        print(f"\nDemo repository kept at: {repo}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
