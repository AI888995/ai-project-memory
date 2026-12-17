#!/usr/bin/env python3
"""Preview or explicitly apply storage retention to managed AI directories only."""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import stat
import sys

MIB = 1024 ** 2
TEMP = 'AI临时目录文件'
BACKUP = 'AI更新备份'
CATEGORIES = {TEMP: ('tasks','debug','test','preview','cache','exports'), BACKUP: ('normal','milestones','protected')}


def unsafe(p):
    s = p.lstat()
    return (stat.S_ISLNK(s.st_mode) or bool(getattr(s, 'st_file_attributes', 0) & 0x400)
            or os.path.ismount(str(p)))


def scan(p):
    """Size of regular files, relative inventory, and whether safe to remove whole tree."""
    total, files, valid = 0, [], True
    try:
        if unsafe(p) or not p.is_dir():
            return 0, [], False
        device = p.stat().st_dev
        stack = [p]
        while stack:
            for child in stack.pop().iterdir():
                try:
                    s = child.lstat()
                    if unsafe(child) or s.st_dev != device:
                        valid = False
                    elif stat.S_ISDIR(s.st_mode):
                        stack.append(child)
                    elif stat.S_ISREG(s.st_mode):
                        total += s.st_size
                        files.append(child.relative_to(p).as_posix())
                    else:
                        valid = False
                except OSError:
                    valid = False
    except OSError:
        valid = False
    return total, sorted(files), valid


def timestamp(value):
    if not isinstance(value, str):
        raise ValueError('missing timestamp')
    d = dt.datetime.fromisoformat(value.replace('Z', '+00:00'))
    if d.tzinfo is None:
        raise ValueError('timestamp must have timezone')
    return d.astimezone(dt.timezone.utc)


def unit(p, category, now):
    size, files, safe = scan(p)
    manifest = p / 'manifest.json'
    try:
        if not safe or 'manifest.json' not in files or unsafe(manifest):
            raise ValueError('unsafe tree or missing manifest')
        m = json.loads(manifest.read_text(encoding='utf-8-sig'))
        if (m['schema_version'] != 1 or m['managed_by'] != 'ai-project-memory'
                or m['category'] != category or not isinstance(m['task_id'], str) or not m['task_id'].strip()):
            raise ValueError('invalid ownership/category')
        inventory = m['inventory']
        if not isinstance(inventory, list) or not all(isinstance(x, str) for x in inventory) or sorted(inventory) != [x for x in files if x != 'manifest.json']:
            raise ValueError('inventory mismatch')
        created = timestamp(m['created_at'])
        if created > now:
            raise ValueError('future creation time')
        closed = timestamp(m['closed_at']) if m.get('closed_at') is not None else None
        if closed is not None and not created <= closed <= now:
            raise ValueError('invalid close time')
        eligible = (category not in ('milestones','protected') and m['status'] == 'closed'
                    and m['disposable'] is True and m['pinned'] is False and closed is not None)
        return {'path':p,'size':size,'created':created,'closed':closed,'eligible':eligible,'manifest':m,'files':files}
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return None


def load_policy(root):
    mem = root / '.ai-memory'
    f = mem / 'STORAGE-POLICY.json'
    if unsafe(mem) or not mem.is_dir() or unsafe(f) or not f.is_file():
        raise ValueError('missing or unsafe storage policy')
    policy = json.loads(f.read_text(encoding='utf-8-sig'))
    if policy['schema_version'] != 1 or policy['cleanup_mode'] not in ('preview','authorized_auto'):
        raise ValueError('invalid policy version or mode')
    for group, fields in [(policy['temporary'], ['retention_days','soft_limit_mib']), (policy['backup'], ['retention_days','soft_limit_mib','keep_latest_normal','max_normal_sets']), (policy,['minimum_free_mib'])]:
        for k in fields:
            if type(group[k]) is not int or group[k] < 1:
                raise ValueError('invalid positive integer: '+k)
    if policy['backup']['max_normal_sets'] < policy['backup']['keep_latest_normal']:
        raise ValueError('max_normal_sets is smaller than keep_latest_normal')
    return policy


def plan(root, policy, now):
    result, summaries = [], []
    for base, cats in CATEGORIES.items():
        directory = root / base
        if not directory.exists() and not directory.is_symlink():
            print('MISSING:',base,'(initialize or recreate when needed)'); continue
        total, _, safe = scan(directory)
        if not safe:
            print('SKIP:',base,'unsafe link, mount, unreadable or special file; no deletion in this directory'); continue
        units, unknown = [], []
        for cat in cats:
            parent = directory / cat
            if not parent.is_dir() or unsafe(parent):
                continue
            for child in sorted(parent.iterdir()):
                if child.is_dir() and not unsafe(child):
                    u = unit(child, cat, now)
                    if u: units.append(u)
                    else: unknown.append(child)
                else: unknown.append(child)
        for child in directory.iterdir():
            if child.name not in cats and child.name != 'README.md': unknown.append(child)
        normal = sorted([u for u in units if u['path'].parent.name=='normal'], key=lambda u:(u['created'],str(u['path'])), reverse=True)
        cfg = policy['backup'] if base==BACKUP else policy['temporary']
        keep = {u['path'] for u in normal[:cfg['keep_latest_normal']]} if base==BACKUP else set()
        candidates = sorted([u for u in units if u['eligible'] and u['path'] not in keep], key=lambda u:(u['closed'],u['created'],str(u['path'])))
        remaining, count = total, len(normal)
        chosen = set()
        for u in candidates:
            if (now-u['closed']).total_seconds() >= cfg['retention_days']*86400:
                result.append((u,'retention')); chosen.add(u['path']); remaining-=u['size']; count-=int(base==BACKUP)
        for u in candidates:
            if u['path'] in chosen: continue
            if remaining>cfg['soft_limit_mib']*MIB or (base==BACKUP and count>cfg['max_normal_sets']):
                result.append((u,'soft capacity/count')); chosen.add(u['path']); remaining-=u['size']; count-=int(base==BACKUP)
        print(f'{base}: {total/MIB:.2f} MiB -> projected {remaining/MIB:.2f} MiB; protected/not eligible {len(units)-len(chosen)}; unknown {len(unknown)}')
        for child in unknown: print('  KEEP unknown:',child.relative_to(root))
        if remaining>cfg['soft_limit_mib']*MIB or (base==BACKUP and count>cfg['max_normal_sets']):
            print('  WARN: soft limit cannot be met without deleting protected or unknown files; user review needed')
        summaries.append((base,total,remaining))
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project',required=True,type=Path)
    parser.add_argument('--apply',action='store_true',help='Delete current eligible plan only after user authorization; require single writer')
    args=parser.parse_args()
    try:
        root=args.project.expanduser().resolve(strict=True)
        if not root.is_dir(): raise ValueError('not a project directory')
        policy=load_policy(root)
        now=dt.datetime.now(dt.timezone.utc)
        free=shutil.disk_usage(root).free
        print('Mode:', 'APPLY (explicitly authorized single-writer operation)' if args.apply else 'PREVIEW (no changes)', '| free:',round(free/MIB),'MiB')
        if free<policy['minimum_free_mib']*MIB: print('WARN: low disk space; avoid large new backups')
        result=plan(root,policy,now)
        for u, reason in result: print('CANDIDATE:',u['path'].relative_to(root),reason,f'{u["size"]/MIB:.2f} MiB')
        if not args.apply:
            print('Preview only. Candidate logical bytes:',sum(u['size'] for u,_ in result)); return 0
        # A fresh plan catches changed ownership, keep set and limits. No concurrent writers permitted.
        fresh=plan(root,load_policy(root),dt.datetime.now(dt.timezone.utc))
        current={u['path']:u for u,_ in fresh}
        removed=0; failed=0
        for u,_ in result:
            p=u['path']; v=current.get(p)
            try:
                if not v or v['manifest']!=u['manifest'] or v['files']!=u['files'] or v['size']!=u['size']:
                    raise ValueError('plan changed; skip')
                if any(unsafe(x) for x in (p.parent.parent,p.parent,p)) or p.parent.parent.parent!=root:
                    raise ValueError('unsafe path')
                again=unit(p,p.parent.name,dt.datetime.now(dt.timezone.utc))
                if not again or not again['eligible'] or again['manifest']!=u['manifest'] or again['files']!=u['files'] or again['size']!=u['size']:
                    raise ValueError('unit changed; skip')
                shutil.rmtree(p)
                removed+=u['size']; print('REMOVED:',p.relative_to(root),u['size'],'logical bytes')
            except (OSError,ValueError) as ex:
                failed+=1; print('SKIPPED/FAILED:',p.relative_to(root),str(ex))
        print('Removed logical bytes:',removed,'Failures:',failed,'; record actual results in CHANGELOG.')
        return 1 if failed else 0
    except (OSError,ValueError,KeyError,TypeError,AttributeError) as ex:
        print('ERROR:',str(ex)); return 2

if __name__=='__main__': sys.exit(main())
