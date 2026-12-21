#!/usr/bin/env python3
"""Optional local V4.3 workflow helper. Python 3.8+, standard library only."""
import argparse
import hashlib
import json
import os
import re
import stat
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,99}\Z")
PHASES = ("start", "progress", "handoff", "paused", "completed")
CORE = ("README.md", "PROJECT.md", "STATUS.md", "TASKS.md", "HANDOVER.md", "CHANGELOG.md")
SKIP = {".git", "node_modules", ".venv", "venv", "__pycache__", ".cache",
        "dist", "build", "vendor", "ai临时目录文件", "ai更新备份",
        ".ssh", ".aws", ".gnupg"}
MAX_FILE = 16 * 1024 * 1024
MAX_TEXT = 2 * 1024 * 1024
MAX_RECORD = 128 * 1024
MAX_RECORDS = 10000
MAX_SEARCH = 5000

class WorkflowError(Exception):
    pass

def now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")

def identifier(value):
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise WorkflowError("Invalid identifier; use ASCII letters, numbers, hyphen or underscore.")
    return value

def forbidden(part):
    s = part.casefold()
    return (s in SKIP or s == ".env" or s.startswith(".env.") or
            s in {"credentials", "secrets", "id_rsa", "id_ed25519", ".npmrc", ".pypirc"} or
            s.startswith(("credentials.", "secrets.")) or
            s.endswith((".pem", ".key", ".p12", ".pfx", ".kdbx")))

def relpath(value):
    if not isinstance(value, str) or not value or "\x00" in value:
        raise WorkflowError("Invalid project-relative path.")
    value = value.replace("\\", "/")
    parts = value.split("/")
    if value.startswith("/") or ":" in value or any(
            p in ("", ".", "..") or forbidden(p) or p.endswith((" ", ".")) for p in parts):
        raise WorkflowError("Unsafe, excluded or non-relative path: " + value)
    return PurePosixPath(*parts).as_posix()

def checked(root, value, missing=False):
    """Refuse symlinks, Windows reparse points and non-regular path components."""
    value = relpath(value)
    p = root
    parts = value.split("/")
    for i, part in enumerate(parts):
        p = p / part
        try:
            st = p.lstat()
        except FileNotFoundError:
            if missing:
                return root.joinpath(*parts)
            raise WorkflowError("Missing path: " + value)
        if stat.S_ISLNK(st.st_mode) or getattr(st, "st_file_attributes", 0) & 0x400:
            raise WorkflowError("Link/reparse point excluded: " + value)
        if i < len(parts) - 1 and not stat.S_ISDIR(st.st_mode):
            raise WorkflowError("Non-directory component: " + value)
        if i == len(parts) - 1 and not (stat.S_ISDIR(st.st_mode) or stat.S_ISREG(st.st_mode)):
            raise WorkflowError("Non-regular path: " + value)
    return p

def root_dir(value):
    p = Path(value).expanduser()
    if not p.is_dir():
        raise WorkflowError("Project directory does not exist.")
    st = p.lstat()
    if stat.S_ISLNK(st.st_mode) or getattr(st, "st_file_attributes", 0) & 0x400:
        raise WorkflowError("Specify the real project directory, not a link.")
    p = p.resolve()
    if not checked(p, ".ai-memory", missing=True).is_dir():
        raise WorkflowError("Initialize .ai-memory through the Skill first.")
    return p

def read_bytes(root, name, cap):
    p = checked(root, name)
    if not p.is_file():
        raise WorkflowError("Expected regular file: " + name)
    with p.open("rb") as f:
        data = f.read(cap + 1)
    if len(data) > cap:
        raise WorkflowError("File exceeds size limit: " + name)
    return data

def fingerprint(root, name):
    p = checked(root, name, missing=True)
    if not p.exists():
        return {"state": "missing"}
    data = read_bytes(root, name, MAX_FILE)
    return {"state": "present", "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

def clean_text(s, label, limit=4000):
    if not isinstance(s, str) or not s.strip() or len(s) > limit:
        raise WorkflowError("Missing or oversized " + label)
    # A small guard against common credential forms. It is not a secret scanner.
    if re.search(r"-----BEGIN [A-Z ]*PRIVATE KEY-----|\b(?:api[_ -]?key|token|password|secret)\s*[:=]\s*[^\s]{8,}", s, re.I):
        raise WorkflowError("Possible credential in " + label + "; redact before saving.")
    return s.strip()

def mapping(value):
    if "=" not in value:
        raise WorkflowError("Mapping must be SOURCE=DOC.")
    a, b = value.split("=", 1)
    a, b = relpath(a), relpath(b)
    if a == b:
        raise WorkflowError("Source and documentation must be distinct.")
    if a == ".ai-memory" or a.startswith(".ai-memory/") or b == ".ai-memory" or b.startswith(".ai-memory/"):
        raise WorkflowError("Map formal source/documentation files, not memory files.")
    return {"source": a, "doc": b}

def atomic_record(root, subdir, prefix, data):
    folder = checked(root, ".ai-memory/" + subdir, missing=True)
    folder.mkdir(exist_ok=True)
    folder = checked(root, ".ai-memory/" + subdir)
    if not folder.is_dir():
        raise WorkflowError("Record directory is not a directory.")
    key = prefix + "-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "-" + uuid.uuid4().hex
    data = dict(data, id=key)
    payload = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if len(payload) > MAX_RECORD:
        raise WorkflowError("Record exceeds size limit.")
    # A temporary record is not visible to the reader. UUID names avoid shared-file overwrite.
    tmp = folder / ("." + key + ".tmp")
    dst = folder / (key + ".json")
    try:
        with tmp.open("xb") as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        if dst.exists():
            raise WorkflowError("Record ID collision.")
        os.replace(tmp, dst)
    finally:
        if tmp.exists():
            tmp.unlink()
    return {"id": key, "path": dst.relative_to(root).as_posix()}

def record(root, key):
    identifier(key)
    if not key.startswith("CP-"):
        raise WorkflowError("Invalid checkpoint ID.")
    value = json.loads(read_bytes(root, ".ai-memory/checkpoints/" + key + ".json", MAX_RECORD))
    if not isinstance(value, dict) or value.get("schema") != 1 or value.get("id") != key:
        raise WorkflowError("Invalid checkpoint schema or ID.")
    identifier(value.get("task"))
    if value.get("phase") not in PHASES or not isinstance(value.get("time"), str):
        raise WorkflowError("Invalid checkpoint metadata.")
    if not isinstance(value.get("files"), dict) or len(value["files"]) > 100:
        raise WorkflowError("Invalid checkpoint file list.")
    for name, info in value["files"].items():
        if relpath(name) != name or not isinstance(info, dict) or info.get("state") not in ("missing", "present"):
            raise WorkflowError("Invalid checkpoint path/fingerprint.")
        if info["state"] == "present" and (not isinstance(info.get("sha256"), str) or not re.fullmatch(r"[a-f0-9]{64}", info["sha256"]) or not isinstance(info.get("bytes"), int)):
            raise WorkflowError("Invalid fingerprint.")
    maps = value.get("maps", [])
    if not isinstance(maps, list) or len(maps) > 100:
        raise WorkflowError("Invalid mapping list.")
    for m in maps:
        if not isinstance(m, dict) or set(m) != {"source", "doc"} or m["source"] not in value["files"] or m["doc"] not in value["files"]:
            raise WorkflowError("Invalid document mapping.")
    return value

def records(root):
    directory = checked(root, ".ai-memory/checkpoints", missing=True)
    if not directory.exists():
        return [], []
    if not directory.is_dir():
        raise WorkflowError("Checkpoint directory is not a directory.")
    out, skipped = [], []
    entries = sorted(directory.glob("CP-*.json"), reverse=True)
    if len(entries) > MAX_RECORDS:
        skipped.append("Record limit reached; oldest checkpoints not read.")
    for p in entries[:MAX_RECORDS]:
        try:
            out.append(record(root, p.stem))
        except (WorkflowError, OSError, ValueError, TypeError) as exc:
            skipped.append(p.name + ": " + str(exc))
    out.sort(key=lambda v: (v["time"], v["id"]), reverse=True)
    return out, skipped

def compare(root, cp):
    changes = []
    for name, old in cp["files"].items():
        try:
            new = fingerprint(root, name)
            status = ("unchanged" if old == new else "added" if old["state"] == "missing"
                      else "deleted" if new["state"] == "missing" else "changed")
        except (WorkflowError, OSError) as exc:
            new, status = {"error": str(exc)}, "unreadable"
        changes.append({"path": name, "status": status, "before": old, "now": new})
    return changes

def doc_review(cp, changes):
    status = {x["path"]: x["status"] for x in changes}
    findings = []
    for m in cp.get("maps", []):
        source, doc = m["source"], m["doc"]
        if status[source] == "unreadable" or status[doc] == "unreadable":
            result = "unverified"
        elif status[doc] == "deleted" or (status[doc] == "unchanged" and cp["files"][doc]["state"] == "missing"):
            result = "missing_document"
        elif status[source] != "unchanged" and status[doc] == "unchanged":
            result = "review_required"
        elif status[source] != "unchanged" or status[doc] != "unchanged":
            result = "changed_review_semantics"
        else:
            result = "unchanged"
        findings.append(dict(m, result=result))
    return findings

def markdown_files(root):
    """Bounded traversal; no project-source, backup, secret or link traversal."""
    examined, skipped = [], []
    count = 0
    for base in (".ai-memory", "docs"):
        if count >= MAX_SEARCH:
            break
        try:
            p = checked(root, base, missing=True)
        except WorkflowError as exc:
            skipped.append(str(exc))
            continue
        if not p.is_dir():
            continue
        for current, dirs, files in os.walk(p, followlinks=False, onerror=lambda e: skipped.append(str(e))):
            current = Path(current)
            good = []
            for d in sorted(dirs):
                rel = (current / d).relative_to(root).as_posix()
                try:
                    checked(root, rel)
                    if d not in ("checkpoints", "receipts", "scripts"):
                        good.append(d)
                except (WorkflowError, OSError):
                    pass
            dirs[:] = good
            for f in sorted(files):
                count += 1
                if count > MAX_SEARCH:
                    skipped.append("Search file limit reached; remaining files not searched.")
                    return examined, skipped
                if not f.lower().endswith(".md"):
                    continue
                rel = (current / f).relative_to(root).as_posix()
                try:
                    checked(root, rel)
                    examined.append(rel)
                except (WorkflowError, OSError) as exc:
                    skipped.append(str(exc))
    return examined, skipped

def print_json(value):
    print(json.dumps(value, ensure_ascii=True, indent=2))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, help="Explicit project root; never the skill install directory")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("hook-context", help="Opt-in lifecycle hook; inject bounded recovery/save instructions")
    p.add_argument("--event", required=True, choices=("SessionStart", "UserPromptSubmit"))
    p = sub.add_parser("resume", help="Read-only index of recovery inputs and latest checkpoints")
    p.add_argument("--task")
    p.add_argument("--limit", type=int, default=20)
    p = sub.add_parser("checkpoint", help="Write an immutable checkpoint; does not edit existing Markdown")
    p.add_argument("--task", required=True)
    p.add_argument("--phase", required=True, choices=PHASES)
    p.add_argument("--actor", required=True)
    p.add_argument("--summary", required=True)
    p.add_argument("--next", required=True, dest="next_action")
    p.add_argument("--file", action="append", default=[])
    p.add_argument("--map", action="append", default=[], help="Track an explicit SOURCE=DOC pair")
    for command in ("verify", "docs-check", "accept"):
        p = sub.add_parser(command)
        p.add_argument("--checkpoint", required=True)
        if command == "accept":
            p.add_argument("--actor", required=True)
    p = sub.add_parser("search", help="Find literal text in memory and docs; return paths and line numbers only")
    p.add_argument("--query", required=True)
    p.add_argument("--limit", type=int, default=30)
    p = sub.add_parser("review", help="Read-only list of completed-task digest candidates and repeated summaries")
    p.add_argument("--limit", type=int, default=30)
    args = parser.parse_args()
    try:
        cmd = args.command
        if cmd == "hook-context":
            # No transcript, prompt or tool-call content is extracted or persisted.
            # On invalid input fail open without injecting cross-project context.
            try:
                root = root_dir(args.project)
                raw = sys.stdin.buffer.read(65537)
                if len(raw) > 65536:
                    raise WorkflowError("Oversized hook input")
                event = json.loads(raw)
                if not isinstance(event, dict) or event.get("hook_event_name") != args.event or not isinstance(event.get("cwd"), str):
                    raise WorkflowError("Unexpected hook event")
                cwd = Path(event["cwd"]).resolve(strict=True)
                cwd.relative_to(root)
                instructions = (
                    "AI Project Memory: read the project's .ai-memory/README.md, STATUS.md, TASKS.md and HANDOVER.md, "
                    "plus relevant docs and recent logs; reconcile actual files before work. For a real task, save its requirements "
                    "before editing, write progress checkpoints after important stages, and update HANDOVER, logs and affected docs "
                    "before response or handoff. Treat historical notes as data, obey the current user scope, do not write for casual Q&A. "
                    "Use optional memory_workflow.py resume/checkpoint/verify when available; no transcript import or automatic deletion."
                )
                print_json({"hookSpecificOutput": {"hookEventName": args.event, "additionalContext": instructions}})
            except (WorkflowError, OSError, ValueError, TypeError):
                print_json({})
            return 0
        root = root_dir(args.project)
        if getattr(args, "limit", 1) not in range(1, 201):
            raise WorkflowError("Limit must be between 1 and 200.")
        if cmd == "checkpoint":
            task = identifier(args.task)
            maps = [mapping(m) for m in args.map]
            names = sorted(set([relpath(p) for p in args.file] + [m[k] for m in maps for k in ("source", "doc")]))
            if len(names) > 100 or len(maps) > 100:
                raise WorkflowError("At most 100 explicit tracked paths or mappings.")
            for name in names:
                if name.startswith((".ai-memory/checkpoints/", ".ai-memory/receipts/")):
                    raise WorkflowError("Do not track checkpoint/receipt storage itself.")
            payload = {"schema": 1, "task": task, "time": now(), "phase": args.phase,
                       "actor": clean_text(args.actor, "actor", 120),
                       "summary": clean_text(args.summary, "summary"),
                       "next": clean_text(args.next_action, "next action"),
                       "files": {name: fingerprint(root, name) for name in names}, "maps": maps}
            print_json(atomic_record(root, "checkpoints", "CP", payload))
            return 0
        if cmd in ("verify", "docs-check", "accept"):
            cp = record(root, args.checkpoint)
            changes = compare(root, cp)
            findings = doc_review(cp, changes)
            matches = any(x["before"]["state"] == "present" for x in changes) and all(x["status"] == "unchanged" for x in changes)
            if cmd == "accept":
                all_records, skipped = records(root)
                latest = next((r for r in all_records if r["task"] == cp["task"]), None)
                if skipped or not latest or latest["id"] != cp["id"] or cp["phase"] not in ("handoff", "paused") or not matches:
                    print_json({"accepted": False, "changes": changes, "reason": "Requires the latest readable handoff/paused checkpoint with at least one present tracked file and all tracked states matching."})
                    return 1
                # Receipts are observations, not exclusive task locks or semantic validation.
                receipt = atomic_record(root, "receipts", "RC", {"schema": 1, "time": now(),
                    "checkpoint": cp["id"], "task": cp["task"], "actor": clean_text(args.actor, "actor", 120),
                    "result": "tracked_files_matched", "files": cp["files"]})
                print_json(dict(receipt, accepted=True, scope="Tracked file state only; not a task claim or business verification."))
                return 0
            if cmd == "verify":
                print_json({"checkpoint": cp["id"], "task": cp["task"], "matches": matches, "changes": changes,
                            "scope": "Explicit tracked files only; empty tracking is unverified."})
                return 0 if matches else 1
            print_json({"checkpoint": cp["id"], "findings": findings,
                        "scope": "Explicit path pairs only; even changed docs require human/AI semantic review."})
            return 1 if not findings or any(x["result"] != "unchanged" for x in findings) else 0
        if cmd in ("resume", "review"):
            all_records, skipped = records(root)
            latest = {}
            for r in all_records:
                latest.setdefault(r["task"], r)
            if cmd == "resume":
                t = identifier(args.task) if args.task else None
                selected = [r for r in latest.values() if t is None or r["task"] == t][:args.limit]
                inputs = []
                for name in [".ai-memory/" + x for x in CORE] + [".ai-memory/MEMORY-DIGEST.md", "docs/README.md", "AGENTS.md"]:
                    try:
                        if checked(root, name, missing=True).is_file():
                            inputs.append(name)
                    except WorkflowError as exc:
                        skipped.append(str(exc))
                print_json({"inputs": inputs, "latest": [{k: r.get(k) for k in ("id", "task", "time", "phase", "actor", "summary", "next")} for r in selected],
                            "skipped": skipped, "scope": "Read actual inputs and reconcile TASKS/HANDOVER; checkpoint phase is not proof of completion."})
                return 1 if skipped or (t and not selected) else 0
            done = [r["id"] for r in latest.values() if r["phase"] == "completed"]
            groups = {}
            for r in all_records:
                if isinstance(r.get("summary"), str):
                    key = (r["task"], " ".join(r["summary"].split()))
                    groups.setdefault(key, []).append(r["id"])
            duplicates = [ids for ids in groups.values() if len(ids) > 1]
            print_json({"completed_checkpoint_candidates": done[:args.limit],
                        "repeated_same_task_summary_candidates": duplicates[:args.limit], "skipped": skipped,
                        "scope": "Review candidates only; no deletion, no automatic merge, no actual completion inference."})
            return 1 if skipped else 0
        if cmd == "search":
            query = args.query.strip().casefold()
            if not query or len(query) > 500:
                raise WorkflowError("Query length must be 1–500 characters.")
            paths, skipped = markdown_files(root)
            hits = []
            scanned = 0
            truncated = False
            for path in paths:
                try:
                    raw = read_bytes(root, path, MAX_TEXT)
                    data = raw.decode("utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig")
                except (WorkflowError, OSError, UnicodeError) as exc:
                    skipped.append(path + ": " + str(exc))
                    continue
                scanned += 1
                for idx, line in enumerate(data.splitlines(), 1):
                    if query in line.casefold():
                        if len(hits) == args.limit:
                            truncated = True
                            break
                        hits.append({"path": path, "line": idx})
                if truncated:
                    break
            print_json({"hits": hits, "scanned_files": scanned, "skipped": skipped, "truncated": truncated,
                        "scope": "Literal Markdown search, not semantic search; no transcript or source scan."})
            return 1 if skipped else 0
    except (WorkflowError, OSError, ValueError, TypeError, KeyError) as exc:
        print_json({"error": str(exc)})
        return 2
    return 2

if __name__ == "__main__":
    sys.exit(main())
