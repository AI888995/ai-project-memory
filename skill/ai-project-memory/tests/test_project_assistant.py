"""Test V4.5 operations against disposable projects; no client or network required."""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/project_assistant.py"
TEMP = "AI临时目录文件"
BACKUP = "AI更新备份"

class AssistantTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "项目 space"
        self.root.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, text):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        return p

    def cli(self, *args, code=0):
        r = subprocess.run([sys.executable, "-X", "utf8", str(SCRIPT), "--project", str(self.root), *args],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        self.assertFalse(r.stderr, r.stderr)
        return json.loads(r.stdout)

    def snapshot(self):
        return {p.relative_to(self.root).as_posix(): "directory" if p.is_dir() else hashlib.sha256(p.read_bytes()).hexdigest()
                for p in self.root.rglob("*")}

    def initialize(self):
        return self.cli("init", "--apply")

    def test_preview_is_read_only(self):
        self.write("CHANGELOG.md", "legacy record")
        self.write("docs/README.md", "existing docs")
        before = self.snapshot()
        plan = self.cli("init")
        self.assertEqual(before, self.snapshot())
        self.assertIn("CHANGELOG.md", plan["existing_candidates"])
        self.assertEqual(plan["created"], [])
        self.assertNotIn(".git", before)

    def test_no_git_idempotent_preservation(self):
        self.write("AGENTS.md", "Existing constraints")
        self.write(".ai-memory/STATUS.md", "existing progress")
        self.write("CHANGELOG/2020-01.md", "old log")
        self.write("docs/README.md", "official documents")
        before = self.snapshot()
        result = self.cli("init", "--apply", "--with-doc-folders")
        after = self.snapshot()
        for k, v in before.items():
            self.assertEqual(after[k], v)
        self.assertTrue(result["created"])
        self.assertTrue((self.root / "docs/API").is_dir())
        self.assertTrue((self.root / TEMP).is_dir())
        self.assertTrue((self.root / BACKUP).is_dir())
        self.assertFalse((self.root / ".git").exists())
        self.assertEqual(self.cli("init", "--apply", "--with-doc-folders")["created"], [])
        self.assertEqual(after, self.snapshot())

    def test_conflict_stops_entire_batch(self):
        self.write("docs", "not a directory")
        before = self.snapshot()
        r = self.cli("init", "--apply", code=1)
        self.assertTrue(r["blocked"])
        self.assertEqual(before, self.snapshot())

    def test_symlink_blocks_writes(self):
        outside = Path(self.tmp.name) / "outside"
        outside.mkdir()
        try:
            (self.root / ".ai-memory").symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("Symlinks unavailable")
        self.cli("init", "--apply", code=1)
        self.assertEqual(list(outside.iterdir()), [])
        self.assertFalse((self.root / "docs").exists())

    def test_hardlink_is_not_read_or_overwritten(self):
        outside = Path(self.tmp.name) / "outside.txt"
        outside.write_text("external data", encoding="utf-8")
        (self.root / ".ai-memory").mkdir()
        try:
            os.link(outside, self.root / ".ai-memory/STATUS.md")
        except (OSError, NotImplementedError):
            self.skipTest("Hardlinks unavailable")
        self.cli("init", "--apply", code=1)
        self.assertEqual(outside.read_text(encoding="utf-8"), "external data")

    def test_health_missing_and_initialized_read_only(self):
        self.assertTrue(self.cli("doctor", code=1)["issue_counts"]["error"])
        self.initialize()
        before = self.snapshot()
        h = self.cli("doctor")
        self.assertEqual(h["core_present"], h["core_expected"])
        self.assertEqual(h["secret_scan"]["enabled"], False)
        self.assertEqual(before, self.snapshot())

    def test_protected_subfolder_cannot_be_project(self):
        self.initialize()
        old = self.root
        self.root = old / ".ai-memory"
        try:
            self.cli("init", "--apply", code=2)
            self.assertFalse((self.root / ".ai-memory").exists())
        finally:
            self.root = old

    def test_invalid_policy_detected(self):
        self.initialize()
        self.write(".ai-memory/STORAGE-POLICY.json", "invalid")
        self.assertTrue(any(x["path"] == ".ai-memory/STORAGE-POLICY.json" and x["severity"] == "error"
                            for x in self.cli("doctor", code=1)["issues"]))

    def test_real_log_parity_and_task_status(self):
        self.initialize()
        log = "## 2026-12-21 10:00:00 改动\n**日志 ID：** LOG-20261221-100000-a1\nbody\n"
        self.write(".ai-memory/CHANGELOG.md", log)
        self.write(".ai-memory/CHANGELOG/2026-12.md", log)
        self.write(".ai-memory/TASKS.md", "| ID | 标题 | 状态 | 优先级 |\n| --- | --- | --- |---|\n| TASK-1 | A | 进行中 | P0 |\n| TASK-2 | B | 已完成 | P1 |")
        r = self.cli("doctor")
        self.assertEqual(r["logs"]["main_ids"], 1)
        self.assertEqual(r["logs"]["archive_ids"], 1)
        self.assertEqual(r["tasks"]["counts"], {"进行中":1,"已完成":1})
        self.write(".ai-memory/CHANGELOG/2026-12.md", log+"different")
        self.assertEqual(self.cli("doctor", code=1)["logs"]["body_mismatch"], 1)

    def test_secret_scan_redacts_and_opt_in(self):
        self.initialize()
        value = "example".replace("example", "synthetic") + "-not-a-real-token-999"
        self.write("docs/API/private-example.md", "api_key = "+value+"\n")
        self.write("src/.env", "password = "+value+"\n")
        self.assertFalse(self.cli("doctor")["secret_scan"]["enabled"])
        r = self.cli("doctor", "--scan-secrets", code=1)["secret_scan"]
        self.assertTrue(any(x["path"]=="docs/API/private-example.md" for x in r["findings"]))
        self.assertFalse(any(x["path"].startswith("src/") for x in r["findings"]))
        self.assertNotIn(value, json.dumps(r))
        self.assertTrue((self.root/"docs/API/private-example.md").is_file())

    def test_detect_does_not_read_config(self):
        self.write(".cursor/rules/example.mdc", "custom private content")
        self.write("CLAUDE.md", "instructions")
        before = self.snapshot()
        found = self.cli("detect")["found"]
        self.assertIn(".cursor/rules", [item["path"] for item in found])
        self.assertIn("CLAUDE.md", [item["path"] for item in found])
        self.assertNotIn("custom private content", json.dumps(found))
        self.assertEqual(before, self.snapshot())

    def test_dashboard_is_metadata_default_and_escaped(self):
        self.initialize()
        attack = "<script>alert(777)</script>"
        self.write(".ai-memory/TASKS.md", "| ID | 标题 | 状态 |\n| --- | --- | --- |\n| TASK-1 | "+attack+" | 进行中 |")
        res = self.cli("dashboard")
        p = self.root / res["path"]
        meta = p.read_text(encoding="utf-8")
        self.assertTrue(res["metadata_only"])
        self.assertNotIn(attack, meta)
        self.assertIn("TASK-1", meta)
        self.assertIn("Content-Security-Policy", meta)
        manifest = json.loads((p.parent/"manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["inventory"], [p.name])
        res = self.cli("dashboard", "--include-titles")
        text = (self.root/res["path"]).read_text(encoding="utf-8")
        self.assertIn("&lt;script&gt;alert(777)&lt;/script&gt;", text)
        self.assertNotIn(attack, text)
        self.assertTrue(p.is_file())
        self.assertFalse(any(x.suffix==".html" for x in (self.root/".ai-memory").rglob("*")))

    def make_backup(self):
        unit = BACKUP + "/normal/TASK-1"
        self.write(unit+"/src/order.py", "old")
        self.write(unit+"/manifest.json", json.dumps({
            "schema_version":1,"managed_by":"ai-project-memory","category":"normal",
            "status":"closed","pinned":False,"inventory":["src/order.py"]}))
        return unit

    def test_restore_is_preview_only(self):
        self.initialize()
        unit = self.make_backup()
        self.write("src/order.py", "new")
        before = self.snapshot()
        self.assertTrue(self.cli("backups")["sets"][0]["inventory_matches"])
        r = self.cli("restore-plan","--set",unit,"--map","src/order.py=src/order.py")
        self.assertTrue(r["preview_only"])
        self.assertEqual(r["files"][0]["action"],"replace_after_review")
        self.assertEqual(before, self.snapshot())

    def test_restore_rejects_invalid_mapping(self):
        self.initialize()
        unit = self.make_backup()
        for path in ("../outside", ".env", ".ai-memory/STATUS.md", ".git/config", BACKUP+"/another"):
            self.cli("restore-plan","--set",unit,"--map","src/order.py="+path,code=2)
        self.write(unit+"/unlisted.txt", "unexpected")
        self.assertFalse(self.cli("backups")["sets"][0]["inventory_matches"])
        self.cli("restore-plan","--set",unit,"--map","src/order.py=src/order.py",code=2)

    def test_oversize_text_partial_report(self):
        self.initialize()
        self.write("docs/large.md", "x" * (2*1024*1024+1))
        result = self.cli("doctor","--scan-secrets")
        self.assertTrue(result["secret_scan"]["partial"])
        self.assertGreater(result["secret_scan"]["skipped_files"],0)

if __name__ == "__main__":
    unittest.main()
