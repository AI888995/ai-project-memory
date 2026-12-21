"""V5.0 offline integration tests; no real AI client or network."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS=Path(__file__).resolve().parents[1]/"scripts"
ENV=dict(os.environ,PYTHONUTF8="1",PYTHONDONTWRITEBYTECODE="1")
class TestV46(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)/"共享项目"
        self.root.mkdir()
        self.cli("project_assistant.py","init","--apply")
        self.write("src/orders/a.py","version one")
        self.write("src/order_other/b.py","other")
        self.write(".ai-memory/TASKS.md","# Task\n| TASK-001 | 订单审批 | 进行中 |\n")
    def tearDown(self):self.tmp.cleanup()
    def write(self,p,s):
        p=self.root/p;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding="utf-8")
    def command(self,script,*args):
        return [sys.executable,str(SCRIPTS/script),"--project",str(self.root),*args]
    def cli(self,script,*args,code=0):
        r=subprocess.run(self.command(script,*args),capture_output=True,env=ENV)
        self.assertEqual(r.returncode,code,r.stdout.decode("utf-8")+r.stderr.decode("utf-8"))
        return json.loads(r.stdout),len(r.stdout)
    def coord(self,*args,code=0):
        return self.cli("memory_coordination.py",*args,code=code)[0]
    def ctx(self,*args,code=0):
        return self.cli("memory_context.py",*args,code=code)
    def claim(self,task,actor,path):
        return self.coord("claim","--task",task,"--actor",actor,"--scope",path,"--apply")["claim"]["id"]
    def test_context_budget_and_relevance(self):
        # Large old records must not flood the context output.
        for i in range(30):
            self.write(".ai-memory/archive/old-%02d.md"%i,("# old history\n"+"无关记录 x"*80+"\n")*60)
        self.write("docs/API/orders.md","# 订单审批\n审批需审核权限。\n")
        self.write(".ai-memory/CHANGELOG/2025-10.md","# 2025\n## 历史\nTASK-001 订单审批曾调整。\n")
        self.write("docs/API/private.md","订单 api_key: ghp_aaaaaaaaaaaaaaaaaaaaaaaaaaaa\n")
        data,n=self.ctx("context","--task","TASK-001","--query","订单 审批","--budget-bytes","4096")
        self.assertLessEqual(n,4096)
        # Windows stdout may translate LF into CRLF; logical serialized UTF-8 budget still applies.
        self.assertLessEqual(abs(n-data["bytes_used"]),1)
        self.assertTrue(any(x["path"]=="docs/API/orders.md" or x["path"]==".ai-memory/CHANGELOG/2025-10.md" for x in data["sources"]))
        self.assertIn("TASK-001",json.dumps(data,ensure_ascii=False))
        self.assertNotIn("ghp_aaaaaaaaaaaaaaaaaaaaaaaaaaaa",json.dumps(data))
        self.assertGreater(data["scan"]["bytes_read"],n*10)
        quick,_=self.ctx("context","--budget-bytes","4096")
        self.assertLess(quick["scan"]["files_read"],data["scan"]["files_read"])
    def test_seal_stale_preserve_and_refresh(self):
        self.write(".ai-memory/MEMORY-DIGEST.md","已核验订单审批存在。")
        self.write(".ai-memory/STATUS.md","订单审批存在。")
        r,_=self.ctx("seal-digest","--source",".ai-memory/STATUS.md")
        self.assertFalse(r["sealed"])
        self.assertFalse((self.root/".ai-memory/context/DIGEST-SOURCES.json").exists())
        self.ctx("seal-digest","--source",".ai-memory/STATUS.md","--apply")
        d,_=self.ctx("digest-status")
        self.assertEqual(d["status"],"matches_sealed_sources")
        content,_=self.ctx("context")
        self.assertTrue(any(x["path"]==".ai-memory/MEMORY-DIGEST.md" for x in content["sources"]))
        self.write(".ai-memory/STATUS.md","订单审批已撤销。")
        stale,_=self.ctx("digest-status")
        self.assertEqual(stale["status"],"stale")
        content,_=self.ctx("context","--query","订单")
        self.assertFalse(any(x["path"]==".ai-memory/MEMORY-DIGEST.md" for x in content["sources"]))
        self.ctx("seal-digest","--source",".ai-memory/STATUS.md","--apply",code=1)
        self.write(".ai-memory/MEMORY-DIGEST.md","订单审批已撤销。")
        self.ctx("seal-digest","--source",".ai-memory/STATUS.md","--expected",d["manifest_sha256"],"--apply")
        self.assertEqual(self.ctx("digest-status")[0]["status"],"matches_sealed_sources")
    def test_claim_overlap_task_and_independent_scope(self):
        preview=self.coord("claim","--task","TASK-001","--actor","A","--scope","src/orders")
        self.assertIsNone(preview["claim"]["id"])
        self.assertFalse((self.root/".ai-memory/coordination").exists())
        ca=self.claim("TASK-001","A","src/orders")
        self.coord("claim","--task","TASK-002","--actor","B","--scope","src/orders/a.py","--apply",code=1)
        self.coord("claim","--task","TASK-001","--actor","B","--scope","src/order_other","--apply",code=1)
        cb=self.claim("TASK-002","B","src/order_other")
        self.assertEqual(len(self.coord("list")["active"]),2)
        self.coord("renew","--claim",cb,"--actor","B","--scope","src/orders/a.py","--apply",code=1)
        self.coord("release","--claim",ca,"--actor","B","--apply",code=1)
        self.coord("release","--claim",ca,"--actor","A","--apply")
        self.assertTrue((self.root/".ai-memory/coordination/history"/(ca+".json")).exists())
        self.claim("TASK-003","C","src/orders/a.py")
    def test_guard_and_publish_conflict(self):
        ca=self.claim("TASK-001","A","src/orders/a.py")
        self.coord("guard","--claim",ca,"--actor","A","--path","src/orders/a.py")
        self.write("src/orders/a.py","someone changed it")
        self.coord("guard","--claim",ca,"--actor","A","--path","src/orders/a.py",code=1)
        target=".ai-memory/HANDOVER.md";draft="AI临时目录文件/tasks/draft.md"
        self.write(draft,"# merged A")
        fp=self.coord("fingerprint","--path",target)["sha256"]
        base=("publish","--claim",ca,"--actor","A","--target",target,"--draft",draft,"--expected",fp)
        preview=self.coord(*base)
        self.write(draft,"# changed since reviewed")
        self.coord(*base,"--draft-sha",preview["draft_sha256"],"--apply",code=1)
        preview=self.coord(*base)
        self.write(target,"another agent updated")
        self.coord(*base,"--draft-sha",preview["draft_sha256"],"--apply",code=1)
        self.assertEqual((self.root/target).read_text(encoding="utf-8"),"another agent updated")
        fp=self.coord("fingerprint","--path",target)["sha256"]
        self.write(draft,"# merged A and B")
        base=("publish","--claim",ca,"--actor","A","--target",target,"--draft",draft,"--expected",fp)
        preview=self.coord(*base)
        self.coord(*base,"--draft-sha",preview["draft_sha256"],"--apply")
        self.assertEqual((self.root/target).read_text(encoding="utf-8"),"# merged A and B")
    def test_overdue_remains_blocking(self):
        ca=self.claim("TASK-001","A","src/orders")
        p=self.root/".ai-memory/coordination/active"/(ca+".json")
        d=json.loads(p.read_text(encoding="utf-8"));d["expires_at"]="2020-01-01T00:00:00+00:00"
        p.write_text(json.dumps(d),encoding="utf-8")
        self.assertTrue(self.coord("list")["active"][0]["overdue"])
        self.coord("claim","--task","TASK-002","--actor","B","--scope","src/orders","--apply",code=1)
        self.coord("renew","--claim",ca,"--actor","A","--apply",code=1)
        health=self.cli("project_assistant.py","doctor")[0]
        self.assertEqual(health["coordination"]["overdue"],1)
    def test_real_process_race(self):
        commands=[self.command("memory_coordination.py","claim","--task",t,"--actor",t,"--scope","src/orders","--apply") for t in ("A","B")]
        ps=[subprocess.Popen(c,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=ENV) for c in commands]
        results=[(p.communicate(timeout=10),p.returncode) for p in ps]
        self.assertEqual(sorted(x[1] for x in results),[0,1],results)
        self.assertEqual(len(self.coord("list")["active"]),1)
    def test_stale_lock_and_no_history_publish(self):
        ca=self.claim("TASK-001","A","src/orders")
        lock=self.root/".ai-memory/coordination/.writer-lock"
        lock.mkdir()
        self.coord("claim","--task","TASK-002","--actor","B","--scope","src/order_other","--apply",code=1)
        self.assertTrue(lock.exists())
        lock.rmdir()
        self.write("AI临时目录文件/draft.md","oops")
        self.coord("publish","--claim",ca,"--actor","A","--target",".ai-memory/CHANGELOG.md","--expected","0"*64,"--draft","AI临时目录文件/draft.md",code=1)
    def test_symlink_scope_blocked(self):
        outside=Path(self.tmp.name)/"outside";outside.mkdir()
        try:(self.root/"link").symlink_to(outside,target_is_directory=True)
        except (OSError,NotImplementedError):self.skipTest("symlink unavailable")
        self.coord("claim","--task","TASK-001","--actor","A","--scope","link/file","--apply",code=1)
        self.assertEqual(list(outside.iterdir()),[])
if __name__=="__main__":unittest.main()
