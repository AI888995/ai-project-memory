#!/usr/bin/env python3
"""Actual V4.6 CLI demonstration on a synthetic, disposable no-Git project."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

SCRIPTS=Path(__file__).resolve().parents[1]/"skill/ai-project-memory/scripts"

def main():
    with tempfile.TemporaryDirectory(prefix="memory-v46-demo-") as tmp:
        root=Path(tmp)/"sample project";root.mkdir()
        def cli(script,*args,code=0):
            r=subprocess.run([sys.executable,"-X","utf8",str(SCRIPTS/script),"--project",str(root),*args],capture_output=True)
            if r.returncode!=code:raise RuntimeError(r.stdout.decode("utf-8")+r.stderr.decode("utf-8"))
            return json.loads(r.stdout),len(r.stdout)
        def write(p,text):
            f=root/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(text,encoding="utf-8")
        cli("project_assistant.py","init","--apply")
        write(".ai-memory/TASKS.md","# 虚构任务\n| TASK-001 | 订单审批 | 进行中 |\n")
        write(".ai-memory/STATUS.md","# 当前状态\n订单审批待验证。")
        write("docs/API/orders.md","# 订单审批\n审批需要审核权限。\n")
        for i in range(60):
            write(".ai-memory/archive/old-%02d.md"%i,("# historical fixture\n"+"无关历史记录 "*60+"\n")*100)
        data,n=cli("memory_context.py","context","--task","TASK-001","--query","订单 审批","--budget-bytes","16384")
        full=sum(p.stat().st_size for p in (root/".ai-memory/archive").glob("*.md"))
        assert n<=16384 and any(x["path"]=="docs/API/orders.md" for x in data["sources"])
        a=cli("memory_coordination.py","claim","--task","TASK-001","--actor","Tool-A","--scope","src/orders","--apply")[0]["claim"]
        cli("memory_coordination.py","claim","--task","TASK-002","--actor","Tool-B","--scope","src/orders/api.py","--apply",code=1)
        cli("memory_coordination.py","claim","--task","TASK-003","--actor","Tool-B","--scope","src/reports","--apply")
        cli("memory_coordination.py","release","--claim",a["id"],"--actor","Tool-A","--apply")
        print("Synthetic archive bytes:",full,"; bounded context output bytes:",n,"; rough estimated tokens:",data["estimated_tokens_rough"])
        print("PASS: overlap refused, independent scope accepted, explicit release; not actual model token or client testing.")

if __name__=="__main__":main()
