#!/usr/bin/env python3
"""Generate a real offline dashboard from a disposable synthetic project."""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skill/ai-project-memory/scripts/project_assistant.py"

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path, help="Optional HTML output path; never overwrites")
    args = ap.parse_args()
    with tempfile.TemporaryDirectory(prefix="memory-dashboard-demo-") as tmp:
        root = Path(tmp) / "sample project"
        root.mkdir()
        def cli(*words, code=0):
            r = subprocess.run([sys.executable, "-X", "utf8", str(SCRIPT), "--project", str(root), *words],
                               capture_output=True, text=True, encoding="utf8")
            if r.returncode != code:
                raise RuntimeError(r.stdout + r.stderr)
            return json.loads(r.stdout)
        def write(rel, text):
            p = root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf8")
        cli("init", "--with-doc-folders", "--apply")
        write(".ai-memory/TASKS.md", """# 示例任务（虚构项目）
| ID | 标题 | 状态 | 优先级 | 验收 |
| --- | --- | --- | --- | --- |
| TASK-001 | 商品分类列表优化 | 已完成 | P1 | 完成 |
| TASK-002 | 订单状态同步 | 进行中 | P0 | 待核对 |
| TASK-003 | 供应商接口联调 | 待验证 | P0 | 待验收 |
| TASK-004 | 导出报表 | 待办 | P1 | 待执行 |
| TASK-005 | 登录权限回归 | 已完成 | P0 | 完成 |
| TASK-006 | 文档与 API 对齐 | 进行中 | P1 | 待核对 |
| TASK-007 | 部署操作手册 | 待办 | P2 | 待执行 |
| TASK-008 | 分页组件调整 | 已完成 | P1 | 完成 |
""")
        log = """> 虚构数据，仅作为界面演示。

## 2026-12-21 10:30:00 【优化】商品分类列表
**日志 ID：** LOG-20261221-103000-a01
示例记录（非真实项目）。
---
## 2026-12-21 09:45:00 【开发】订单状态同步
**日志 ID：** LOG-20261221-094500-a02
示例记录（非真实项目）。
---
## 2026-12-20 16:10:00 【修复】登录权限
**日志 ID：** LOG-20261220-161000-a03
示例记录（非真实项目）。
"""
        write(".ai-memory/CHANGELOG.md", log)
        write(".ai-memory/CHANGELOG/2026-12.md", log)
        write("docs/API/orders.md", "# 示例订单 API\n待核验。")
        write("docs/各模块功能说明/订单管理.md", "# 示例订单模块\n模拟数据。")
        write("docs/数据库脚本/README.md", "# 示例数据库文档\n不含可执行脚本。")
        write("CLAUDE.md", "# Candidate rule — not a verified client integration.")
        write(".cursor/rules/example.mdc", "Candidate rule only.")
        write("CHANGELOG.md", "# 示例旧日志（待人工核对）")
        unit = "AI更新备份/normal/TASK-002"
        write(unit+"/src/order.py", "# synthetic backup")
        write(unit+"/recovery.md", "模拟恢复说明；不执行。")
        write(unit+"/manifest.json", json.dumps({"schema_version":1,"managed_by":"ai-project-memory",
              "task_id":"TASK-002","category":"normal","created_at":"2026-12-21T00:00:00Z",
              "closed_at":None,"status":"active","disposable":False,"pinned":False,
              "inventory":["src/order.py","recovery.md"]}))
        coord_script=SCRIPT.parent/"memory_coordination.py"
        cmd=[sys.executable,"-X","utf8",str(coord_script),"--project",str(root),"claim","--task","TASK-002","--actor","Demo-A","--scope","src/orders","--apply"]
        subprocess.run(cmd,check=True,capture_output=True)
        status = cli("doctor")
        assert status["coordination"]["active"] == 1
        assert status["tasks"]["recognized"] == 8
        assert status["logs"]["main_ids"] == status["logs"]["archive_ids"] == 3
        assert not (root / ".git").exists()
        result = cli("dashboard", "--include-titles")
        content = (root / result["path"]).read_bytes()
        assert b"TASK-002" in content and b"Content-Security-Policy" in content
        if args.output:
            with args.output.open("xb") as f:
                f.write(content)
            print("Demo HTML:", args.output)
        print("PASS: synthetic dashboard, 8 tasks, 3 log IDs, no Git.")
        print("Simulated project only; not client integration testing.")

if __name__ == "__main__":
    main()
