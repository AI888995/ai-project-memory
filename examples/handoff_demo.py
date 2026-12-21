#!/usr/bin/env python3
"""Run a real CLI handoff against a disposable non-Git project; actors are simulated."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

SCRIPT = Path(__file__).resolve().parents[1] / "skill/ai-project-memory/scripts/memory_workflow.py"

def main():
    with tempfile.TemporaryDirectory(prefix="ai-memory-demo-") as tmp:
        root = Path(tmp) / "example project"
        for folder in (".ai-memory", "docs", "src"):
            (root / folder).mkdir(parents=True, exist_ok=True)
        def write(path, value):
            (root / path).write_text(value, encoding="utf-8")
        def run(*args, code=0):
            p = subprocess.run([sys.executable, "-X", "utf8", str(SCRIPT), "--project", str(root), *args],
                               capture_output=True, text=True, encoding="utf-8")
            if p.returncode != code:
                raise RuntimeError(p.stdout + p.stderr)
            return json.loads(p.stdout)
        write(".ai-memory/HANDOVER.md", "# Handover\nOrder API needs verification.\n")
        write("docs/API.md", "# Order API\nStatus: pending.\n")
        write("src/orders.py", "status = 'pending'\n")
        print("AI Project Memory — local CLI demonstration")
        print("Disposable project | No Git | Simulated actors A and B")
        start = run("checkpoint", "--task", "TASK-1", "--phase", "start", "--actor", "Agent-A",
                    "--summary", "Implement order status", "--next", "Update API", "--map", "src/orders.py=docs/API.md")
        print("[A] Start checkpoint saved.")
        write("src/orders.py", "status = 'confirmed'\n")
        assert run("docs-check", "--checkpoint", start["id"], code=1)["findings"][0]["result"] == "review_required"
        print("[A] Document check: REVIEW REQUIRED (source changed).")
        write("docs/API.md", "# Order API\nStatus: confirmed.\n")
        handoff = run("checkpoint", "--task", "TASK-1", "--phase", "handoff", "--actor", "Agent-A",
                      "--summary", "Order status updated", "--next", "Review API semantics",
                      "--file", "src/orders.py", "--file", "docs/API.md")
        print("[A] Handoff saved with SHA-256 for two files.")
        assert run("resume", "--task", "TASK-1")["latest"][0]["id"] == handoff["id"]
        print("[B] Latest task checkpoint recovered.")
        assert run("verify", "--checkpoint", handoff["id"])["matches"]
        assert run("accept", "--checkpoint", handoff["id"], "--actor", "Agent-B")["accepted"]
        print("[B] File verification passed; receipt recorded.")
        write("src/orders.py", "status = 'cancelled'\n")
        assert not run("verify", "--checkpoint", handoff["id"], code=1)["matches"]
        assert not run("accept", "--checkpoint", handoff["id"], "--actor", "Agent-B", code=1)["accepted"]
        print("[B] Subsequent file change detected; stale acceptance refused.")
        assert not (root / ".git").exists()
        print("PASS | No Git, account data or external API required.")
        print("File checks do not establish application correctness.")

if __name__ == "__main__":
    main()
