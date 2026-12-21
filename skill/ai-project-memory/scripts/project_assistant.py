#!/usr/bin/env python3
"""V4.5 local bootstrap, bounded health review, dashboard and recovery planning."""
import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import sys
import uuid
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from check_memory import CORE, HEADER, ID_LINE
from manage_storage import load_policy
from memory_workflow import forbidden

SKILL = Path(__file__).resolve().parents[1]
TEMPLATES = SKILL / "assets/templates"
TEMP, BACKUP = "AI临时目录文件", "AI更新备份"
DOC_FOLDERS = ("API", "各模块功能说明", "数据库脚本", "系统架构", "需求与设计",
               "部署与运维", "测试与验收", "用户操作手册")
TOOLS = {
    "AGENTS.md": "通用 / AGENTS.md", "CLAUDE.md": "Claude Code",
    ".claude/CLAUDE.md": "Claude Code", ".claude/skills": "Claude Code",
    ".agents/skills": "Agent Skills / Codex", ".cursor/rules": "Cursor",
    ".cursorrules": "Cursor (legacy)", ".agent/rules": "Antigravity candidate",
    ".agents/rules": "Agent rules candidate", ".dsh/skills": "DeepSeek Harness candidate",
    ".trae/rules": "TRAE candidate", ".qoder/rules": "Qoder candidate",
    ".qoder/skills": "Qoder candidate", ".github/copilot-instructions.md": "Copilot",
    "GEMINI.md": "Gemini candidate", ".windsurf/rules": "Windsurf candidate",
}
MAX_FILE = 2 * 1024 * 1024
MAX_NODES = 10000
MAX_SCAN_FILES = 500
MAX_SCAN_BYTES = 32 * 1024 * 1024
MAX_ROWS = 300
LOG_DATE = re.compile(r"^#{1,6}\s+(\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2})\b(.*)$", re.M)
TASK_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,99}\Z")
STATUSES = {
    "未开始": "待办", "待处理": "待办", "待办": "待办", "todo": "待办", "pending": "待办",
    "进行中": "进行中", "开发中": "进行中", "in progress": "进行中", "in_progress": "进行中",
    "待验证": "待验证", "待验收": "待验证", "review": "待验证", "testing": "待验证",
    "已完成": "已完成", "完成": "已完成", "done": "已完成", "completed": "已完成",
    "已关闭": "已完成", "关闭": "已完成", "closed": "已完成",
    "暂停": "暂停/阻塞", "已暂停": "暂停/阻塞", "阻塞": "暂停/阻塞", "paused": "暂停/阻塞", "blocked": "暂停/阻塞",
}
SECRET_RULES = (
    ("private-key-marker", re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----")),
    ("known-token-shape", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{20,}|AKIA[A-Z0-9]{16})\b")),
    ("credential-assignment", re.compile(r'(?i)(?:\b(?:api[_ -]?key|access[_ -]?token|password|secret(?:[_ -]?key)?)\b|密码|密钥)\s*["\x27]?\s*[:=：]\s*["\x27]?([^\s"\x27,;}]{8,})')),
)

class Problem(Exception):
    pass

def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def unsafe(st):
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, "st_file_attributes", 0) & 0x400)

def root_dir(value):
    p = Path(value).expanduser().absolute()
    st = p.lstat()
    if unsafe(st) or not stat.S_ISDIR(st.st_mode):
        raise Problem("请指定真实、现有的项目目录，而非链接。")
    p = p.resolve()
    if (p == Path(p.anchor) or p == Path.home().resolve() or p == SKILL or SKILL in p.parents
            or any(part.casefold() in {".ai-memory", TEMP.casefold(), BACKUP.casefold()} for part in p.parts)):
        raise Problem("拒绝系统根目录、用户主目录、Skill 安装目录、共享记忆或存储子目录作为项目。")
    return p

def parts_of(rel):
    if not isinstance(rel, str) or not rel or "\x00" in rel or "\\" in rel or ":" in rel:
        raise Problem("无效项目相对路径")
    parts = rel.split("/")
    if any(part in ("", ".", "..") or part.endswith((" ", ".")) for part in parts):
        raise Problem("无效项目相对路径")
    return parts

def checked(root, rel):
    """Return (path, kind); reject links, mounts, special files, hardlinked files."""
    parts = parts_of(rel)
    p = root
    device = root.stat().st_dev
    for i, part in enumerate(parts):
        p = p / part
        try:
            st = p.lstat()
        except FileNotFoundError:
            return root.joinpath(*parts), "missing"
        if unsafe(st) or st.st_dev != device or os.path.ismount(str(p)):
            raise Problem("链接、挂载点或跨设备路径")
        if stat.S_ISDIR(st.st_mode):
            kind = "directory"
        elif stat.S_ISREG(st.st_mode) and st.st_nlink == 1:
            kind = "file"
        else:
            raise Problem("非普通文件或硬链接")
        if i < len(parts) - 1 and kind != "directory":
            raise Problem("父路径不是目录")
    return p, kind

def read(root, rel, cap=MAX_FILE):
    p, kind = checked(root, rel)
    if kind != "file":
        raise Problem("缺少普通文件")
    with p.open("rb") as f:
        raw = f.read(cap + 1)
    if len(raw) > cap:
        raise Problem("文件超过读取上限")
    return raw.decode("utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig")

def create(root, rel, data=None):
    p, kind = checked(root, rel)
    if kind != "missing":
        raise Problem("目标在计划后出现；停止，不覆盖")
    if data is None:
        p.mkdir()
    else:
        with p.open("xb") as f:
            f.write(data)

def detect(root):
    found, blocked = [], []
    for rel, tool in TOOLS.items():
        try:
            _, kind = checked(root, rel)
            if kind != "missing":
                found.append({"path": rel, "candidate": tool, "kind": kind})
        except (OSError, Problem):
            blocked.append(rel)
    return {"found": found, "blocked": blocked, "note": "仅识别候选路径；不读取工具私有账户、不安装、不自动修改配置，加载能力需实测。"}

def init_plan(root, with_docs=False):
    dirs = [".ai-memory", ".ai-memory/CHANGELOG", ".ai-memory/policy", "docs", TEMP, BACKUP]
    if with_docs:
        dirs += ["docs/" + name for name in DOC_FOLDERS]
    copies = {".ai-memory/" + name: TEMPLATES / name for name in CORE}
    copies.update({
        ".ai-memory/STORAGE-POLICY.json": TEMPLATES / "STORAGE-POLICY.json",
        ".ai-memory/IMPORT-REPORT.md": TEMPLATES / "IMPORT-REPORT.md",
        ".ai-memory/MEMORY-DIGEST.md": TEMPLATES / "MEMORY-DIGEST.md",
        "docs/README.md": TEMPLATES / "DOCS-README.md",
        TEMP + "/README.md": TEMPLATES / "TEMP-README.md",
        BACKUP + "/README.md": TEMPLATES / "BACKUP-README.md",
        "AGENTS.md": TEMPLATES / "PROJECT-RULES.md",
    })
    for name in ("changelog.md", "lifecycle.md", "maintenance.md", "storage.md",
                 "project-docs.md", "workflow-v43.md", "workspace-v45.md", "context-v46.md", "coordination-v46.md"):
        copies[".ai-memory/policy/" + name] = SKILL / "references" / name
    plan, blocked = [], []
    for rel, want in [(p, "directory") for p in dirs] + [(p, "file") for p in copies]:
        try:
            _, kind = checked(root, rel)
            if kind not in ("missing", want):
                raise Problem("路径类型冲突")
            if kind == "missing":
                plan.append({"path": rel, "action": "create_directory" if want == "directory" else "create_file"})
            else:
                plan.append({"path": rel, "action": "preserve"})
        except (OSError, Problem) as exc:
            blocked.append({"path": rel, "reason": str(exc)})
    candidates = []
    for rel in ("CHANGELOG.md", "CHANGELOG", "README.md", "README.txt", "docs"):
        try:
            if checked(root, rel)[1] != "missing":
                candidates.append(rel)
        except (OSError, Problem):
            blocked.append({"path": rel, "reason": "已有资料路径不安全"})
    return plan, copies, blocked, candidates

def initialize(root, apply, with_docs):
    plan, copies, blocked, candidates = init_plan(root, with_docs)
    result = {"mode": "apply" if apply else "preview", "plan": plan, "blocked": blocked,
              "existing_candidates": candidates, "tools": detect(root), "created": [],
              "next": "仅搭建缺失骨架；实际项目基线、历史日志迁移、规则合并、docs 内容、接入报告及真实日志仍由 AI 核验填写。不会自动迁移、覆盖或清理。"}
    if blocked:
        return result, 1
    if apply:
        try:
            # Load bundled inputs before any write. All files are exclusively created.
            data = {rel: p.read_bytes() for rel, p in copies.items()}
            for item in plan:
                rel = item["path"]
                if item["action"] == "create_directory":
                    create(root, rel)
                elif item["action"] == "create_file":
                    create(root, rel, data[rel])
                else:
                    continue
                result["created"].append(rel)
        except (OSError, Problem) as exc:
            result["blocked"].append({"path": rel if "rel" in locals() else "skill templates", "reason": type(exc).__name__})
            result["next"] += " 创建可能已部分完成；核对已创建项后可再次预览，不回滚或删除。"
            return result, 1
    return result, 0

def inventory(root, rel):
    """Bounded metadata-only walk. Skip unsafe and credential-shaped paths."""
    summary = {"path": rel, "bytes": 0, "files": 0, "skipped": 0, "partial": False, "exists": False}
    found = []
    try:
        p, kind = checked(root, rel)
        if kind == "missing":
            return summary, found
        if kind != "directory":
            raise Problem("不是目录")
        summary["exists"] = True
        # Iterators avoid eagerly loading large directories.
        stack = [iter(p.iterdir())]
        seen, device = 0, root.stat().st_dev
        while stack:
            try:
                child = next(stack[-1])
            except StopIteration:
                stack.pop()
                continue
            except OSError:
                summary["skipped"] += 1
                stack.pop()
                continue
            seen += 1
            if seen > MAX_NODES:
                summary["partial"] = True
                break
            try:
                relchild = child.relative_to(root).as_posix()
                # Storage sizes remain useful: count regular files, no reading their content.
                if rel in (".ai-memory", "docs") and forbidden(child.name):
                    summary["skipped"] += 1
                    continue
                st = child.lstat()
                if unsafe(st) or st.st_dev != device or os.path.ismount(str(child)):
                    raise Problem("unsafe")
                if stat.S_ISDIR(st.st_mode):
                    stack.append(iter(child.iterdir()))
                elif stat.S_ISREG(st.st_mode) and st.st_nlink == 1:
                    summary["files"] += 1
                    summary["bytes"] += st.st_size
                    found.append((relchild, st.st_size))
                else:
                    raise Problem("unsafe")
            except (OSError, Problem):
                summary["skipped"] += 1
    except (OSError, Problem):
        summary["skipped"] += 1
    summary["partial"] = summary["partial"] or bool(summary["skipped"])
    return summary, found

def issues_add(issues, severity, path, message):
    if len(issues) < MAX_ROWS:
        issues.append({"severity": severity, "path": path, "message": message})
    elif len(issues) == MAX_ROWS:
        issues.append({"severity": "warning", "path": "", "message": "问题列表已截断；检查范围不完整。"})

def secret_kinds(line):
    kinds = []
    for name, rx in SECRET_RULES:
        for match in rx.finditer(line):
            if name == "credential-assignment":
                value = match.group(1).casefold()
                if value.startswith(("<", "${", "example", "placeholder", "your_", "redacted", "xxxx", "待填写", "待确认")):
                    continue
            kinds.append(name)
            break
    return kinds

def safe_title(value):
    if secret_kinds(value):
        return "[可能包含凭证，已隐藏]"
    return "".join(ch for ch in value.strip() if ch.isprintable())[:160]

def read_log(content):
    content = content.replace("\r\n", "\n").replace("\r", "\n")
    heads = list(HEADER.finditer(content))
    records, legacy = [], 0
    for i, h in enumerate(heads):
        block = content[h.start():heads[i+1].start() if i+1 < len(heads) else len(content)].strip()
        match = ID_LINE.search(block)
        if not match:
            legacy += 1
            continue
        block = re.sub(r"\n\s*---\s*$", "", block).strip()
        records.append((match.group(1), h.group(1)[:7], hashlib.sha256(block.encode()).hexdigest()))
    return records, legacy

def inspect_logs(root, files, issues, include_titles):
    paths = [".ai-memory/CHANGELOG.md"] + sorted(
        p for p, _ in files if re.fullmatch(r"\.ai-memory/CHANGELOG/\d{4}-\d{2}\.md", p))
    if len(paths) > 120:
        issues_add(issues, "warning", ".ai-memory/CHANGELOG", "日志超过 120 文件上限；只核对最近月份和主日志。")
        paths = paths[:1] + paths[-119:]
    indexes, recent = {}, []
    for path in paths:
        try:
            content = read(root, path)
        except (OSError, UnicodeError, Problem):
            issues_add(issues, "warning", path, "日志不可读取、缺失或超过范围；无法完成核对。")
            continue
        rows, legacy = read_log(content)
        if legacy:
            issues_add(issues, "warning", path, "存在未识别旧格式日志（%d 条），需人工核对。" % legacy)
        if path.endswith("/CHANGELOG.md"):
            for m in LOG_DATE.finditer(content):
                recent.append({"time": m.group(1), **({"title": safe_title(m.group(2))} if include_titles else {})})
        idx = {}
        for rid, month, digest in rows:
            if rid in idx:
                issues_add(issues, "error", path, "存在重复日志 ID。")
            if path != paths[0] and Path(path).stem != month:
                issues_add(issues, "error", path, "日志月份与归档文件不一致。")
            idx[rid] = (month, digest)
        indexes[path] = idx
    master = indexes.get(paths[0], {})
    archived = {}
    for path, idx in indexes.items():
        if path == paths[0]:
            continue
        for rid, item in idx.items():
            if rid in archived:
                issues_add(issues, "error", path, "跨月重复日志 ID。")
            archived[rid] = item
    missing, mismatch = 0, 0
    for rid, item in master.items():
        expected = ".ai-memory/CHANGELOG/" + item[0] + ".md"
        if rid not in indexes.get(expected, {}):
            missing += 1
        elif indexes[expected][rid] != item:
            mismatch += 1
    if missing:
        issues_add(issues, "error", paths[0], "%d 条主日志缺少已核验的月度副本（可能存在未读取范围）。" % missing)
    if mismatch:
        issues_add(issues, "error", paths[0], "%d 条主日志和月度正文不一致。" % mismatch)
    if not master and not archived:
        issues_add(issues, "warning", paths[0], "没有识别到新格式 ID；空项目或旧日志需人工确认。")
    return {"main_ids": len(master), "archive_ids": len(archived), "recent": sorted(recent, key=lambda x:x["time"], reverse=True)[:20],
            "files_checked": len(indexes), "missing_monthly": missing, "body_mismatch": mismatch}

def inspect_tasks(root, issues, include_titles):
    rows, counts = [], Counter()
    try:
        content = read(root, ".ai-memory/TASKS.md")
        header = False
        for line in content.splitlines():
            if not line.strip().startswith("|"):
                header = False
                continue
            cols = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
            if len(cols) >= 3 and cols[0].upper() == "ID" and cols[2] in ("状态", "Status", "status"):
                header = True
                continue
            if not header or len(cols) < 3 or not TASK_ID.fullmatch(cols[0]):
                continue
            label = STATUSES.get(cols[2].casefold(), "未知")
            counts[label] += 1
            if len(rows) < MAX_ROWS:
                rows.append({"id": cols[0], "status": label, **({"title": safe_title(cols[1])} if include_titles else {})})
        if not rows:
            issues_add(issues, "warning", ".ai-memory/TASKS.md", "未识别结构化任务表；不代表没有任务。")
        if sum(counts.values()) > len(rows):
            issues_add(issues, "warning", ".ai-memory/TASKS.md", "任务详情只展示前 300 行。")
    except (OSError, UnicodeError, Problem):
        issues_add(issues, "warning", ".ai-memory/TASKS.md", "任务表无法读取。")
    return {"rows": rows, "counts": dict(counts), "recognized": sum(counts.values())}

def scan_secrets(root, files):
    hits, checked_files, scanned_bytes, skipped, partial = [], 0, 0, 0, False
    for path, size in sorted(files):
        if Path(path).suffix.lower() not in (".md", ".txt", ".json", ".yaml", ".yml"):
            continue
        if checked_files >= MAX_SCAN_FILES or scanned_bytes + size > MAX_SCAN_BYTES or len(hits) >= MAX_ROWS:
            partial = True
            break
        try:
            content = read(root, path)
        except (OSError, UnicodeError, Problem):
            skipped += 1
            continue
        checked_files += 1
        scanned_bytes += size
        for number, line in enumerate(content.splitlines(), 1):
            for rule in secret_kinds(line):
                if len(hits) >= MAX_ROWS:
                    partial = True
                    break
                hits.append({"path": path, "line": number, "rule": rule})
            if partial:
                break
    return {"enabled": True, "checked_files": checked_files, "skipped_files": skipped, "partial": partial or bool(skipped),
            "findings": hits, "note": "仅启发式提示，输出路径、行号和规则，不输出匹配值；可能误报或漏报。"}

def health(root, scan=False, include_titles=False):
    issues = []
    core = [".ai-memory/" + n for n in CORE] + ["docs/README.md", ".ai-memory/STORAGE-POLICY.json"]
    present = 0
    for path in core:
        try:
            p, kind = checked(root, path)
            if kind != "file" or p.stat().st_size == 0:
                raise Problem("缺失、为空或非文件")
            present += 1
        except (OSError, Problem):
            issues_add(issues, "error", path, "核心文件缺失、为空或路径不安全。")
    for path in (".ai-memory/CHANGELOG", ".ai-memory/policy", TEMP, BACKUP):
        try:
            if checked(root, path)[1] != "directory":
                raise Problem("missing")
        except (OSError, Problem):
            issues_add(issues, "error", path, "必要目录缺失或路径不安全。")
    for path in ("CHANGELOG.md", "CHANGELOG"):
        try:
            if checked(root, path)[1] != "missing":
                issues_add(issues, "warning", path, "旧日志仍存在；确认引用、迁移或只读指引。")
        except (OSError, Problem):
            issues_add(issues, "warning", path, "旧日志路径不安全；未读取。")
    summaries, all_files = {}, {}
    for folder in (".ai-memory", "docs", TEMP, BACKUP):
        summaries[folder], all_files[folder] = inventory(root, folder)
        if summaries[folder]["partial"]:
            issues_add(issues, "warning", folder, "目录统计有跳过项或达到上限；大小为已统计部分。")
    policy = None
    try:
        read(root, ".ai-memory/STORAGE-POLICY.json", 65536)
        policy = load_policy(root)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, UnicodeError, Problem):
        issues_add(issues, "error", ".ai-memory/STORAGE-POLICY.json", "存储策略缺失、不安全或无效。")
    storage = {}
    for folder, group in ((TEMP, "temporary"), (BACKUP, "backup")):
        s = summaries[folder]
        limit = policy[group]["soft_limit_mib"] * 1024**2 if policy else None
        storage[folder] = {**s, "soft_limit_bytes": limit}
        if limit and s["bytes"] > limit:
            issues_add(issues, "warning", folder, "超过软容量上限；先预览清理候选，禁止自动删除。")
    free = shutil.disk_usage(root).free
    if policy and free < policy["minimum_free_mib"] * 1024**2:
        issues_add(issues, "warning", ".", "项目磁盘剩余容量低于策略提醒值。")
    tools = detect(root)
    if tools["blocked"]:
        issues_add(issues, "warning", ".", "部分工具候选路径不安全；未读取。")
    if not tools["found"]:
        issues_add(issues, "warning", "AGENTS.md", "未识别持续项目规则入口；不代表工具不支持。")
    logs = inspect_logs(root, all_files[".ai-memory"], issues, include_titles)
    tasks = inspect_tasks(root, issues, include_titles)
    secret = scan_secrets(root, all_files[".ai-memory"] + all_files["docs"]) if scan else {"enabled": False}
    if scan and (summaries[".ai-memory"]["partial"] or summaries["docs"]["partial"]):
        secret["partial"] = True
    if scan and secret["findings"]:
        issues_add(issues, "warning", ".ai-memory / docs", "发现疑似凭证模式；请私下检查，必要时撤销和替换。")
    from memory_context import digest_status
    from memory_coordination import claims, with_overdue, Problem as CoordinationProblem
    from memory_workflow import WorkflowError
    digest = digest_status(root)
    coord = {"active":None,"overdue":None,"registry":"unverified"}
    try:
        active = [with_overdue(c) for c in claims(root)]
        coord = {"active":len(active),"overdue":sum(c["overdue"] for c in active),"registry":"checked"}
        if coord["overdue"]:
            issues_add(issues,"warning",".ai-memory/coordination/active","存在超期认领；核对执行者与文件，不自动回收。")
        if checked(root,".ai-memory/coordination/.writer-lock")[1]!="missing":
            issues_add(issues,"warning",".ai-memory/coordination/.writer-lock","存在短时写入锁；核查活动写入，不擅自移除。")
    except (CoordinationProblem,WorkflowError,Problem,OSError,ValueError,TypeError,KeyError):
        issues_add(issues,"warning",".ai-memory/coordination","认领记录未能核验；停止并行写入并人工检查。")
    if digest["status"] in ("stale","invalid"):
        issues_add(issues,"warning",".ai-memory/context","摘要来源变化或无法核验；不使用旧摘要作为当前事实。")
    return {"generated_at": stamp(), "context":{"digest_status":digest["status"]},"coordination":coord, "core_present": present, "core_expected": len(core), "issues": issues,
            "issue_counts": dict(Counter(i["severity"] for i in issues)), "tasks": tasks, "logs": logs,
            "docs": summaries["docs"], "memory": summaries[".ai-memory"], "storage": storage, "disk_free_bytes": free,
            "tools": tools, "secret_scan": secret,
            "note": "本地有限范围检查，不证明功能、规则加载、文档内容、历史完整性或安全性。"}

def backup_review(root):
    result = []
    for cat in ("normal", "milestones", "protected"):
        rel = BACKUP + "/" + cat
        try:
            parent, kind = checked(root, rel)
            if kind != "directory":
                continue
            for i, child in enumerate(parent.iterdir()):
                if i >= MAX_ROWS or len(result) >= MAX_ROWS:
                    return {"sets": result, "partial": True}
                item = child.relative_to(root).as_posix()
                try:
                    _, kind = checked(root, item)
                    if kind != "directory":
                        raise Problem("not dir")
                    data = json.loads(read(root, item + "/manifest.json", 65536))
                    if data.get("managed_by") != "ai-project-memory" or data.get("schema_version") != 1 or data.get("category") != cat:
                        raise Problem("invalid")
                    inv = data.get("inventory")
                    if not isinstance(inv, list) or not all(isinstance(x, str) for x in inv):
                        raise Problem("invalid")
                    info, found = inventory(root, item)
                    actual = sorted(p[len(item)+1:] for p, _ in found if p != item + "/manifest.json")
                    valid = not info["partial"] and sorted(inv) == actual
                    rec = checked(root, item + "/recovery.md")[1] == "file"
                    result.append({"path": item, "category": cat, "inventory_matches": valid,
                                   "bytes": info["bytes"], "files": info["files"], "has_recovery_notes": rec,
                                   "pinned": data.get("pinned") is True,
                                   "status": data.get("status") if data.get("status") in ("active", "closed") else "unknown"})
                except (OSError, UnicodeError, ValueError, TypeError, AttributeError, Problem):
                    result.append({"path": item, "category": cat, "inventory_matches": False, "unknown": True})
        except (OSError, Problem):
            result.append({"path": rel, "category": cat, "unknown": True})
    return {"sets": result, "partial": False, "note": "仅存量/清单核对，不证明备份可恢复；不清理、不恢复。"}

def hash_file(root, rel):
    p, kind = checked(root, rel)
    if kind == "missing":
        return None
    if kind != "file":
        raise Problem("不是普通文件")
    if p.stat().st_size > 64 * 1024**2:
        raise Problem("文件超过 64 MiB 预览上限")
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            chunk = f.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()

def restore_plan(root, unit, mappings):
    parts = parts_of(unit)
    if len(parts) != 3 or parts[0] != BACKUP or parts[1] not in ("normal", "milestones", "protected"):
        raise Problem("必须选择备份目录下的单个备份单元（normal/milestones/protected）。")
    known = next((row for row in backup_review(root)["sets"] if row["path"] == unit), None)
    if not known or not known.get("inventory_matches"):
        raise Problem("无法核对备份单元清单；请人工检查，不生成恢复计划。")
    manifest = json.loads(read(root, unit + "/manifest.json", 65536))
    proposed, targets = [], set()
    for mapping in mappings:
        if "=" not in mapping:
            raise Problem("映射必须为 备份内相对路径=项目目标相对路径")
        origin, target = mapping.split("=", 1)
        if origin not in manifest["inventory"] or origin == "recovery.md":
            raise Problem("备份源不在有效清单中或属于恢复说明。")
        for path in (origin, target):
            if any(forbidden(p) for p in parts_of(path)):
                raise Problem("禁止凭证、依赖、Git、临时及备份路径。")
        target_parts = parts_of(target)
        if target_parts[0].casefold() in {".ai-memory", TEMP.casefold(), BACKUP.casefold()} or target.casefold() in targets:
            raise Problem("拒绝恢复到共享记忆、存储区或重复目标。")
        targets.add(target.casefold())
        source_hash = hash_file(root, unit + "/" + origin)
        if source_hash is None:
            raise Problem("备份源不存在")
        target_hash = hash_file(root, target)
        proposed.append({"source": origin, "target": target, "backup_sha256": source_hash,
                         "target_sha256": target_hash, "action": "create" if target_hash is None else "identical" if target_hash == source_hash else "replace_after_review"})
    return {"unit": unit, "preview_only": True, "files": proposed,
            "note": "映射由调用者明确选择，脚本不推断原路径、不验证历史来源、不执行恢复；实际覆盖前须另行授权、备份当前文件并核验业务影响。"}

def dashboard(root, include_titles):
    data = health(root, False, include_titles)
    data["backups"] = backup_review(root)
    from render_dashboard import render
    content = render(data, include_titles).encode("utf-8")
    for rel in (TEMP, TEMP + "/preview"):
        _, kind = checked(root, rel)
        if kind == "missing":
            create(root, rel)
        elif kind != "directory":
            raise Problem("仪表盘目的路径不是目录")
    ident = uuid.uuid4().hex[:12]
    unit = TEMP + "/preview/project-memory-dashboard-" + ident
    create(root, unit)
    path = unit + "/project-memory-dashboard.html"
    create(root, path, content)
    t = stamp()
    manifest = {"schema_version": 1, "managed_by": "ai-project-memory", "task_id": "DASHBOARD-" + ident,
                "category": "preview", "created_at": t, "closed_at": t, "status": "closed",
                "disposable": True, "pinned": False, "inventory": ["project-memory-dashboard.html"]}
    create(root, unit + "/manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8"))
    return {"path": path, "metadata_only": not include_titles,
            "note": "离线 HTML 快照，只读；每次刷新生成新预览单元。标题模式可能含项目机密，不要外传；预览可按正常保留策略清理。"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, help="显式指定现有项目根目录")
    subs = parser.add_subparsers(dest="command", required=True)
    init = subs.add_parser("init", help="预览缺失骨架；仅 --apply 创建")
    init.add_argument("--apply", action="store_true")
    init.add_argument("--with-doc-folders", action="store_true")
    doctor = subs.add_parser("doctor", help="只读健康检查")
    doctor.add_argument("--scan-secrets", action="store_true", help="获准后启用本地有限启发式扫描")
    subs.add_parser("detect", help="只读工具候选入口识别")
    dash = subs.add_parser("dashboard", help="生成本地离线 HTML 快照")
    dash.add_argument("--include-titles", action="store_true", help="加入任务与日志标题；可能含项目保密信息")
    subs.add_parser("backups", help="只读查看备份单元及清单")
    restore = subs.add_parser("restore-plan", help="只读恢复预览，无实际恢复操作")
    restore.add_argument("--set", required=True, dest="unit")
    restore.add_argument("--map", action="append", required=True, dest="mappings")
    args = parser.parse_args()
    code = 0
    try:
        root = root_dir(args.project)
        if args.command == "init":
            result, code = initialize(root, args.apply, args.with_doc_folders)
        elif args.command == "doctor":
            result = health(root, args.scan_secrets)
            code = 1 if result["issue_counts"].get("error") or result["secret_scan"].get("findings") else 0
        elif args.command == "detect":
            result = detect(root)
        elif args.command == "dashboard":
            result = dashboard(root, args.include_titles)
        elif args.command == "backups":
            result = backup_review(root)
        else:
            result = restore_plan(root, args.unit, args.mappings)
    except (OSError, UnicodeError, ValueError, Problem, KeyError) as exc:
        result, code = {"error": str(exc) if isinstance(exc, Problem) else type(exc).__name__}, 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return code

if __name__ == "__main__":
    sys.exit(main())
