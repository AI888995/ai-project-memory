#!/usr/bin/env python3
"""V5.0 cooperative task reservations and compare-before-write publication.
Python 3.8+, standard library only; no Git or service. Not a distributed lock.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import unicodedata
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone

from project_assistant import Problem, checked, root_dir, parts_of
from memory_workflow import clean_text, identifier, forbidden, WorkflowError

BASE = ".ai-memory/coordination"
ACTIVE = BASE + "/active"
HISTORY = BASE + "/history"
LOCK = BASE + "/.writer-lock"
SHARED = {".ai-memory/" + name for name in (
    "STATUS.md", "TASKS.md", "HANDOVER.md", "MEMORY-DIGEST.md")}
LIMIT = 1000
MAX_RECORD = 128 * 1024
MAX_FILE = 64 * 1024 * 1024
HEX = re.compile(r"[a-f0-9]{64}\Z")
CLAIM_ID = re.compile(r"CLAIM-[a-f0-9]{32}\Z")

def utc():
    return datetime.now(timezone.utc)

def stamp():
    return utc().isoformat(timespec="microseconds")

def payload(data):
    return (json.dumps(data,ensure_ascii=False,indent=2)+"\n").encode("utf-8")

def require(root):
    if checked(root, ".ai-memory")[1] != "directory":
        raise Problem("Initialize the real project's .ai-memory first.")

def ensure_dirs(root):
    for rel in (BASE,ACTIVE,HISTORY):
        path,kind=checked(root,rel)
        if kind=="missing":
            try: path.mkdir()
            except FileExistsError: pass
        if checked(root,rel)[1]!="directory":
            raise Problem("Unsafe coordination directory: "+rel)

@contextmanager
def writer(root):
    """Short mutex around registry/publication operations, never around user editing."""
    ensure_dirs(root)
    p,kind=checked(root,LOCK)
    if kind!="missing":
        raise Problem("Coordination writer lock exists; retry after writer completes. Stale lock requires manual review.")
    try:
        p.mkdir()
    except FileExistsError as exc:
        raise Problem("Coordination writer busy; retry later.") from exc
    owner=p/"owner.json"
    try:
        with owner.open("xb") as f:
            f.write(payload({"pid":os.getpid(),"started_at":stamp()}))
        yield
    finally:
        # Remove only our short-lock marker, never arbitrary directory contents.
        try:
            if checked(root,LOCK+"/owner.json")[1]=="file":
                owner.unlink()
            p.rmdir()
        except (OSError,Problem):
            print("WARN: inspect residual writer lock manually",file=sys.stderr)

def safe_scope(root,name):
    name=name.replace("\\","/")
    parts=parts_of(name)
    if any(forbidden(p) or any(c in p for c in "*?[]") for p in parts):
        raise Problem("Excluded or wildcard scope: "+name)
    if parts[0].casefold() in {".ai-memory","ai临时目录文件","ai更新备份"}:
        raise Problem("Claim business/source/docs scopes only; shared memory uses short publication lock.")
    checked(root,name)
    return name

def canonical(name):
    return tuple(unicodedata.normalize("NFC",p).casefold() for p in name.split("/"))

def overlap(a,b):
    a,b=canonical(a),canonical(b)
    return a[:len(b)]==b or b[:len(a)]==a

def within(name,scope):
    a,b=canonical(name),canonical(scope)
    return a[:len(b)]==b

def file_digest(root,name,limit=MAX_FILE):
    p,kind=checked(root,name)
    if kind=="missing":
        return "missing"
    if kind=="directory":
        return "directory"
    if p.stat().st_size>limit:
        raise Problem("Fingerprint file exceeds limit: "+name)
    h=hashlib.sha256()
    with p.open("rb") as f:
        total=0
        while True:
            data=f.read(65536)
            if not data: break
            total+=len(data)
            if total>limit: raise Problem("Fingerprint file grew beyond limit: "+name)
            h.update(data)
    return h.hexdigest()

def atomic_replace(root,rel,data,expected):
    p,kind=checked(root,rel)
    if file_digest(root,rel)!=expected:
        raise Problem("Compare-before-write conflict: "+rel)
    fd,tmp=tempfile.mkstemp(prefix=".memory-v46-",dir=str(p.parent))
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(data);f.flush();os.fsync(f.fileno())
        if file_digest(root,rel)!=expected:
            raise Problem("File changed before publication: "+rel)
        if kind=="file":
            os.chmod(tmp,stat.S_IMODE(p.stat().st_mode))
        os.replace(tmp,p)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def read_claim(root,rel):
    p,kind=checked(root,rel)
    if kind!="file" or p.stat().st_size>MAX_RECORD:
        raise Problem("Unreadable/oversized claim: "+rel)
    data=json.loads(p.read_text(encoding="utf-8"))
    if not isinstance(data,dict) or data.get("schema")!=1 or not CLAIM_ID.fullmatch(str(data.get("id",""))):
        raise Problem("Invalid claim schema: "+rel)
    if p.stem!=data["id"]:
        raise Problem("Claim ID/path mismatch")
    identifier(data["task"]);clean_text(data["actor"],"actor",120)
    if not isinstance(data.get("scopes"),list) or not 1<=len(data["scopes"])<=100:
        raise Problem("Invalid claim scopes")
    for scope in data["scopes"]:
        safe_scope(root,scope)
    baselines=data.get("baselines")
    if not isinstance(baselines,dict) or set(baselines)!=set(data["scopes"]) or any(v not in ("missing","directory") and not HEX.fullmatch(str(v)) for v in baselines.values()):
        raise Problem("Invalid claim baseline")
    if data.get("status") not in ("active","releasing"):
        raise Problem("Invalid active claim status")
    expires=datetime.fromisoformat(data["expires_at"])
    if not expires.tzinfo: raise Problem("Unzoned claim timestamp")
    return data

def claims(root):
    p,kind=checked(root,ACTIVE)
    if kind=="missing": return []
    if kind!="directory": raise Problem("Invalid active claims directory")
    result=[]
    for i,f in enumerate(p.iterdir()):
        if i>=LIMIT: raise Problem("Claim registry limit reached; do not publish until reviewed.")
        if not CLAIM_ID.fullmatch(f.stem) or f.suffix!=".json":
            raise Problem("Unknown entry in active registry; manual review required: "+f.name)
        result.append(read_claim(root,f.relative_to(root).as_posix()))
    return sorted(result,key=lambda x:x["id"])

def with_overdue(c):
    return dict(c,overdue=datetime.fromisoformat(c["expires_at"])<=utc())

def conflict(all_claims,task,scopes,exclude=None):
    for c in all_claims:
        if c["id"]==exclude: continue
        if c["task"].casefold()==task.casefold():
            raise Problem("Task already claimed by "+c["actor"]+": "+c["id"])
        for a in scopes:
            for b in c["scopes"]:
                if overlap(a,b):
                    raise Problem("Overlapping scope "+a+" with "+b+" ("+c["id"]+")")

def normalized_scopes(root,values):
    if not values or len(values)>100:
        raise Problem("Supply 1-100 actual project-relative scopes.")
    scopes=[]
    for name in values:
        s=safe_scope(root,name)
        if canonical(s) not in [canonical(v) for v in scopes]: scopes.append(s)
    return scopes

def expiration(minutes):
    if not 5<=minutes<=1440: raise Problem("Lease reminder range is 5-1440 minutes.")
    return (utc()+timedelta(minutes=minutes)).isoformat(timespec="microseconds")

def claim(root,a):
    task=identifier(a.task);actor=clean_text(a.actor,"actor",120)
    scopes=normalized_scopes(root,a.scope)
    expires=expiration(a.minutes)
    def operation():
        conflict(claims(root),task,scopes)
        baselines={s:file_digest(root,s) for s in scopes}
        rec={"schema":1,"id":"CLAIM-"+uuid.uuid4().hex,"task":task,"actor":actor,
             "scopes":scopes,"baselines":baselines,"created_at":stamp(),"expires_at":expires,"status":"active"}
        if a.apply:
            atomic_replace(root,ACTIVE+"/"+rec["id"]+".json",payload(rec),"missing")
        return {"mode":"apply" if a.apply else "preview","claim":rec if a.apply else dict(rec,id=None),
                "note":"Deadline is a reminder, never automatic release; reserve before writing."}
    if not a.apply: return operation()
    with writer(root): return operation()

def owner(root,a,allow_releasing=False):
    if not CLAIM_ID.fullmatch(a.claim): raise Problem("Invalid claim ID.")
    rel=ACTIVE+"/"+a.claim+".json"
    previous=file_digest(root,rel)
    c=read_claim(root,rel)
    if file_digest(root,rel)!=previous: raise Problem("Reservation changed while reading.")
    if c["actor"]!=a.actor: raise Problem("Actor does not match the reservation.")
    if c["status"]!="active" and not allow_releasing: raise Problem("Claim is being released; inspect it.")
    return rel,c,previous

def renew(root,a):
    with writer(root):
        rel,c,previous=owner(root,a)
        if datetime.fromisoformat(c["expires_at"])<=utc():
            raise Problem("Overdue claim: review concurrent activity and explicitly release/reclaim; no silent renewal.")
        if a.scope:
            scopes=normalized_scopes(root,c["scopes"]+a.scope)
            conflict(claims(root),c["task"],scopes,c["id"])
            for s in scopes:
                if s not in c["baselines"]: c["baselines"][s]=file_digest(root,s)
            c["scopes"]=scopes
        c["expires_at"]=expiration(a.minutes)
        atomic_replace(root,rel,payload(c),previous)
        return with_overdue(c)

def release(root,a):
    with writer(root):
        rel,c,previous=owner(root,a,allow_releasing=True)
        dst=HISTORY+"/"+c["id"]+".json"
        if checked(root,dst)[1]!="missing": raise Problem("Archive already exists; inspect both records.")
        if c["status"]!="releasing":
            c["status"]="releasing";c["released_at"]=stamp()
            atomic_replace(root,rel,payload(c),previous)
        p,_=checked(root,rel);target,_=checked(root,dst)
        os.replace(p,target)
        return {"released":c["id"],"history":dst,"note":"Reservation released; task completion must be recorded separately."}

def guard(root,a):
    _,c,_=owner(root,a)
    if datetime.fromisoformat(c["expires_at"])<=utc(): raise Problem("Claim overdue; stop modifying and coordinate.")
    name=safe_scope(root,a.path)
    if not any(within(name,s) for s in c["scopes"]): raise Problem("Path not in claimed scope.")
    expected=a.expected or c["baselines"].get(name)
    if expected not in ("missing",) and not HEX.fullmatch(str(expected or "")):
        raise Problem("For child/file changes, supply the hash or missing state captured before editing.")
    current=file_digest(root,name)
    if expected!=current:
        return {"ok":False,"path":name,"expected":expected,"actual":current,"note":"Stop; review intervening modifications."},1
    return {"ok":True,"path":name,"sha256":current,"note":"Advisory verification only; all writers must honor reservation."},0

def publish(root,a):
    target=a.target.replace("\\","/")
    if target not in SHARED: raise Problem("Publication only supports current shared projections, never historical logs.")
    if not HEX.fullmatch(a.expected): raise Problem("Supply prior SHA-256 of the existing target.")
    # Draft must be a safe file in the project, outside shared memory and backups.
    draft=a.draft.replace("\\","/")
    parts_of(draft)
    if draft==target or not draft.startswith("AI临时目录文件/") or any(forbidden(x) for x in draft.split("/")[1:]):
        raise Problem("Put the reviewed draft in the project AI temporary directory.")
    p,kind=checked(root,draft)
    if kind!="file" or p.stat().st_size>2*1024*1024:
        raise Problem("Missing or oversized draft.")
    data=p.read_bytes()
    if not data.strip(): raise Problem("Refuse empty projection.")
    data.decode("utf-8-sig")
    draft_hash=hashlib.sha256(data).hexdigest()
    if a.apply and a.draft_sha!=draft_hash:
        raise Problem("Draft differs from reviewed preview; preview again.")
    def operation():
        _,c,_=owner(root,a)
        if datetime.fromisoformat(c["expires_at"])<=utc(): raise Problem("Claim overdue; stop publishing.")
        prior=file_digest(root,target)
        if prior!=a.expected: raise Problem("Shared projection changed; keep draft, re-read and merge manually.")
        p,kind=checked(root,target)
        if kind!="file": raise Problem("Initialize target first.")
        # Preserve existing encoding responsibility; only UTF-8 projections accepted.
        existing=p.read_bytes()
        existing.decode("utf-8-sig")
        if existing.startswith(b"\xef\xbb\xbf")!=data.startswith(b"\xef\xbb\xbf"):
            raise Problem("Preserve existing UTF-8 BOM intentionally.")
        if a.apply: atomic_replace(root,target,data,a.expected)
        return {"mode":"apply" if a.apply else "preview","target":target,"previous_sha256":prior,
                "draft_sha256":hashlib.sha256(data).hexdigest(),"applied":a.apply}
    if not a.apply: return operation()
    with writer(root): return operation()

def base_claim_args(p):
    p.add_argument("--claim",required=True);p.add_argument("--actor",required=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--project",required=True)
    sub=ap.add_subparsers(dest="action",required=True)
    p=sub.add_parser("claim");p.add_argument("--task",required=True);p.add_argument("--actor",required=True)
    p.add_argument("--scope",action="append",required=True);p.add_argument("--minutes",type=int,default=120);p.add_argument("--apply",action="store_true")
    p=sub.add_parser("renew");base_claim_args(p);p.add_argument("--minutes",type=int,default=120);p.add_argument("--scope",action="append");p.add_argument("--apply",action="store_true",required=True)
    p=sub.add_parser("release");base_claim_args(p);p.add_argument("--apply",action="store_true",required=True)
    p=sub.add_parser("guard");base_claim_args(p);p.add_argument("--path",required=True);p.add_argument("--expected")
    p=sub.add_parser("fingerprint");p.add_argument("--path",required=True)
    p=sub.add_parser("publish");base_claim_args(p);p.add_argument("--target",required=True);p.add_argument("--expected",required=True);p.add_argument("--draft",required=True);p.add_argument("--draft-sha");p.add_argument("--apply",action="store_true")
    p=sub.add_parser("list");p.add_argument("--task");p.add_argument("--scope")
    a=ap.parse_args()
    try:
        root=root_dir(a.project);require(root)
        code=0
        if a.action=="claim": result=claim(root,a)
        elif a.action=="renew": result=renew(root,a)
        elif a.action=="release": result=release(root,a)
        elif a.action=="guard": result,code=guard(root,a)
        elif a.action=="fingerprint":
            name=a.path.replace("\\","/")
            if name not in SHARED: name=safe_scope(root,name)
            result={"path":name,"sha256":file_digest(root,name)}
        elif a.action=="publish": result=publish(root,a)
        else:
            all_claims=claims(root)
            if a.task: identifier(a.task);all_claims=[c for c in all_claims if c["task"].casefold()==a.task.casefold()]
            if a.scope:
                scope=safe_scope(root,a.scope);all_claims=[c for c in all_claims if any(overlap(scope,s) for s in c["scopes"])]
            result={"active":[with_overdue(c) for c in all_claims],"note":"Overdue/releasing reservations still prevent overlap."}
        print(json.dumps(result,ensure_ascii=False,indent=2));return code
    except (Problem,WorkflowError,OSError,UnicodeError,ValueError,TypeError,KeyError) as exc:
        print(json.dumps({"error":str(exc),"note":"No automatic force, overwrite or release; review current files."},ensure_ascii=False));return 1

if __name__=="__main__":sys.exit(main())
