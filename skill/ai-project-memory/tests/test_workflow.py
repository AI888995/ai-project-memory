"""Self-contained functional tests; run with python -m unittest discover -s tests."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "memory_workflow.py"

class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "project space"
        self.root.mkdir()
        (self.root / ".ai-memory").mkdir()
        (self.root / "docs").mkdir()
        (self.root / "src").mkdir()
        self.write(".ai-memory/HANDOVER.md", "# Handover\n订单")
        self.write("docs/API.md", "# API\n订单查询")
        self.write("src/order.py", "value = 1\n")

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, path, content):
        (self.root / path).write_text(content, encoding="utf-8")

    def run_cli(self, *args, code=0, stdin=None):
        run = subprocess.run([sys.executable, str(SCRIPT), "--project", str(self.root), *args],
                             input=stdin, capture_output=True, text=True)
        self.assertEqual(run.returncode, code, run.stdout + run.stderr)
        return json.loads(run.stdout)

    def checkpoint(self, phase="start", task="TASK-1", *extra):
        return self.run_cli("checkpoint", "--task", task, "--phase", phase, "--actor", "A",
                            "--summary", "订单", "--next", "review", *extra)["id"]

    def test_legacy_read_only(self):
        result = self.run_cli("resume")
        self.assertEqual(result["latest"], [])
        self.assertIn(".ai-memory/HANDOVER.md", result["inputs"])
        self.assertFalse((self.root / ".ai-memory/checkpoints").exists())
        self.assertFalse((self.root / ".git").exists())

    def test_handoff_and_changes(self):
        cp = self.checkpoint("handoff", "TASK-1", "--file", "src/order.py")
        self.assertTrue(self.run_cli("verify", "--checkpoint", cp)["matches"])
        receipt = self.run_cli("accept", "--checkpoint", cp, "--actor", "B")
        self.assertTrue(receipt["accepted"])
        self.assertTrue((self.root / receipt["path"]).is_file())
        self.write("src/order.py", "value = 2\n")
        self.assertEqual(self.run_cli("verify", "--checkpoint", cp, code=1)["changes"][0]["status"], "changed")
        self.assertFalse(self.run_cli("accept", "--checkpoint", cp, "--actor", "B", code=1)["accepted"])
        self.assertEqual((self.root / ".ai-memory/HANDOVER.md").read_text(encoding="utf-8"), "# Handover\n订单")

    def test_stale_and_empty_handoff(self):
        first = self.checkpoint("handoff", "TASK-1", "--file", "src/order.py")
        self.checkpoint("progress", "TASK-1", "--file", "src/order.py")
        self.run_cli("accept", "--checkpoint", first, "--actor", "B", code=1)
        empty = self.checkpoint("handoff", "TASK-2")
        self.run_cli("verify", "--checkpoint", empty, code=1)
        absent = self.checkpoint("handoff", "TASK-3", "--file", "src/absent.py")
        self.run_cli("accept", "--checkpoint", absent, "--actor", "B", code=1)

    def test_doc_mapping(self):
        cp = self.checkpoint("start", "TASK-1", "--map", "src/order.py=docs/API.md")
        self.assertEqual(self.run_cli("docs-check", "--checkpoint", cp)["findings"][0]["result"], "unchanged")
        self.write("src/order.py", "value = 2\n")
        self.assertEqual(self.run_cli("docs-check", "--checkpoint", cp, code=1)["findings"][0]["result"], "review_required")
        self.write("docs/API.md", "Updated")
        self.assertEqual(self.run_cli("docs-check", "--checkpoint", cp, code=1)["findings"][0]["result"], "changed_review_semantics")
        (self.root / "docs/API.md").unlink()
        self.assertEqual(self.run_cli("docs-check", "--checkpoint", cp, code=1)["findings"][0]["result"], "missing_document")
        empty = self.checkpoint("start", "TASK-2")
        self.run_cli("docs-check", "--checkpoint", empty, code=1)

    def test_search_review_and_immutable(self):
        first = self.checkpoint("start")
        before = (self.root / ".ai-memory/checkpoints" / (first + ".json")).read_bytes()
        second = self.checkpoint("completed")
        self.assertNotEqual(first, second)
        self.assertEqual(before, (self.root / ".ai-memory/checkpoints" / (first + ".json")).read_bytes())
        self.write("src/order.py", "# 订单")
        results = self.run_cli("search", "--query", "订单")
        self.assertEqual({x["path"] for x in results["hits"]}, {".ai-memory/HANDOVER.md", "docs/API.md"})
        review = self.run_cli("review")
        self.assertIn(second, review["completed_checkpoint_candidates"])
        self.assertEqual(set(review["repeated_same_task_summary_candidates"][0]), {first, second})
        self.assertEqual(self.run_cli("resume", "--task", "TASK-1")["latest"][0]["id"], second)

    def test_exclusions_and_invalid_inputs(self):
        for path in ("../outside", "/etc/passwd", "C:/secret", ".env", "docs/../src/order.py",
                     "AI更新备份/example.txt", "src/order.py:stream"):
            self.run_cli("checkpoint", "--task", "TASK-1", "--phase", "start", "--actor", "A",
                         "--summary", "record", "--next", "review", "--file", path, code=2)
        self.run_cli("checkpoint", "--task", "../TASK", "--phase", "start", "--actor", "A",
                     "--summary", "record", "--next", "review", code=2)
        self.run_cli("verify", "--checkpoint", "CP-nonexistent", code=2)

    def test_symlink(self):
        outside = Path(self.tmp.name) / "outside.md"
        outside.write_text("secret", encoding="utf-8")
        try:
            (self.root / "docs/link.md").symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest("Symlinks unavailable")
        self.run_cli("checkpoint", "--task", "TASK-1", "--phase", "start", "--actor", "A",
                     "--summary", "record", "--next", "review", "--file", "docs/link.md", code=2)
        result = self.run_cli("search", "--query", "secret", code=1)
        self.assertEqual(result["hits"], [])

    def test_hook_context(self):
        before = sorted(p.relative_to(self.root).as_posix() for p in self.root.rglob("*"))
        for event in ("SessionStart", "UserPromptSubmit"):
            event_json = json.dumps({"hook_event_name": event, "cwd": str(self.root), "prompt": "PRIVATE",
                                     "transcript_path": "/ignored"})
            data = self.run_cli("hook-context", "--event", event, stdin=event_json)
            self.assertEqual(data["hookSpecificOutput"]["hookEventName"], event)
            self.assertNotIn("PRIVATE", str(data))
        data = self.run_cli("hook-context", "--event", "SessionStart",
                           stdin=json.dumps({"hook_event_name": "SessionStart", "cwd": self.tmp.name}))
        self.assertEqual(data, {})
        self.assertEqual(before, sorted(p.relative_to(self.root).as_posix() for p in self.root.rglob("*")))

if __name__ == "__main__":
    unittest.main()
