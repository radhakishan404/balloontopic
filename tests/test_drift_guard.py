import importlib.util
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("balloon_bt", ROOT / "scripts" / "bt.py")
assert SPEC and SPEC.loader
bt = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bt)


def git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=repo,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    return result.stdout.strip()


class DriftGuardTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.repo = Path(self.temp.name)
        git(self.repo, "init", "-b", "main")
        git(self.repo, "config", "user.email", "balloon@example.com")
        git(self.repo, "config", "user.name", "Balloon Test")

        (self.repo / "shared").mkdir()
        (self.repo / "payments").mkdir()
        (self.repo / "shared" / "user_schema.py").write_text(
            "USER_ID_TYPE = 'integer'\n",
            encoding="utf-8",
        )
        (self.repo / "payments" / "retry.py").write_text(
            "def retry(user_id: int):\n    return user_id\n",
            encoding="utf-8",
        )
        (self.repo / ".gitignore").write_text(".balloontopic/\n", encoding="utf-8")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-m", "Initial project")

        git(self.repo, "switch", "-c", "feature/payment-retry")
        (self.repo / ".balloontopic" / "topics").mkdir(parents=True)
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
            "key_files": ["shared/user_schema.py", "payments/retry.py"],
            "notes": "",
            "deploy_notes": "",
            "pr": None,
        }
        (self.repo / ".balloontopic" / "topics" / "payment-retry.json").write_text(
            json.dumps(topic),
            encoding="utf-8",
        )
        (self.repo / ".balloontopic" / "active.json").write_text(
            json.dumps({"active_topic_id": "payment-retry"}),
            encoding="utf-8",
        )
        self.previous_cwd = Path.cwd()
        os.chdir(self.repo)

    def tearDown(self) -> None:
        os.chdir(self.previous_cwd)
        self.temp.cleanup()

    def test_demo_capture_writes_context_capsule(self) -> None:
        capsule = bt.capture(None, demo=True, model="gpt-5.6")
        saved = json.loads(
            (self.repo / ".balloontopic" / "topics" / "payment-retry.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(capsule["generated_by"], "offline-demo")
        self.assertEqual(saved["capsule"]["head_sha"], git(self.repo, "rev-parse", "HEAD"))
        self.assertIn("shared/user_schema.py", saved["capsule"]["key_files"])

    def test_resume_flags_shared_file_changed_on_base_branch(self) -> None:
        bt.capture(None, demo=True, model="gpt-5.6")
        git(self.repo, "switch", "main")
        (self.repo / "shared" / "user_schema.py").write_text(
            "USER_ID_TYPE = 'uuid'\n",
            encoding="utf-8",
        )
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-m", "Migrate user IDs to UUID")
        git(self.repo, "switch", "feature/payment-retry")

        report = bt.resume("payment-retry", demo=True, model="gpt-5.6")

        self.assertEqual(report["status"], "blocked")
        self.assertTrue(
            any("shared/user_schema.py" in item["evidence"] for item in report["drift"])
        )

    def test_explain_keeps_scope_to_saved_feature(self) -> None:
        bt.capture(None, demo=True, model="gpt-5.6")
        report = bt.explain("payment-retry", demo=True, model="gpt-5.6")
        paths = [item["path"] for item in report["files_to_read"]]
        self.assertEqual(report["feature"], "Payment Retry")
        self.assertIn("payments/retry.py", paths)

    def test_openai_request_uses_gpt56_structured_output(self) -> None:
        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def read(self):
                return json.dumps(
                    {
                        "output_text": json.dumps(
                            {
                                "summary": "Captured.",
                                "completed": [],
                                "next_actions": [],
                                "key_files": [],
                                "decisions": [],
                                "assumptions": [],
                                "must_understand": [],
                                "infrastructure": [],
                                "verification": [],
                                "risk_files": [],
                            }
                        )
                    }
                ).encode("utf-8")

        observed = {}

        def fake_urlopen(request, timeout):
            observed["payload"] = json.loads(request.data.decode("utf-8"))
            observed["timeout"] = timeout
            return FakeResponse()

        with (
            mock.patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}),
            mock.patch.object(bt.urllib.request, "urlopen", side_effect=fake_urlopen),
        ):
            result = bt.call_openai(
                name="capsule",
                instructions="Use evidence.",
                input_text="{}",
                schema=bt.CAPSULE_SCHEMA,
                model="gpt-5.6",
            )

        self.assertEqual(result["summary"], "Captured.")
        self.assertEqual(observed["payload"]["model"], "gpt-5.6")
        self.assertEqual(
            observed["payload"]["text"]["format"]["type"],
            "json_schema",
        )
        self.assertTrue(observed["payload"]["text"]["format"]["strict"])


if __name__ == "__main__":
    unittest.main()
