#!/usr/bin/env python3
"""Read-only project memory check. No external dependencies or Git."""
import argparse
import re
import sys
from pathlib import Path

HEADER = re.compile(r'^#{1,6}\s+(\d{4}-\d{2}-\d{2})[ T]\d{2}:\d{2}:\d{2}\b', re.M)
ID = re.compile(r'LOG-\d{8}-\d{6}-[A-Za-z0-9_-]+')
ID_LINE = re.compile(r'(?m)^\s*(?:[-*]\s+)?(?:\*\*)?日志\s*ID\s*[:：](?:\*\*)?\s*`?(LOG-\d{8}-\d{6}-[A-Za-z0-9_-]+)')
CORE = ('README.md','PROJECT.md','STATUS.md','TASKS.md','HANDOVER.md','CHANGELOG.md')

def read(p):
    raw = p.read_bytes()
    if raw.startswith((b'\xff\xfe', b'\xfe\xff')):
        return raw.decode('utf-16')
    return raw.decode('utf-8-sig')

def records(p):
    content = read(p).replace('\r\n','\n').replace('\r','\n')
    headings = list(HEADER.finditer(content))
    result, old = [], 0
    for i, h in enumerate(headings):
        block = content[h.start():headings[i+1].start() if i+1 < len(headings) else len(content)].strip()
        match = ID_LINE.search(block)
        if not match:
            old += 1
            continue
        # Remove an optional Markdown separator at the end of an entry.
        block = re.sub(r'\n\s*---\s*$', '', block).strip()
        result.append((match.group(1),h.group(1)[:7],block))
    return result, old

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project',required=True,type=Path)
    parser.add_argument('--require-docs', action='store_true', help='Fail if V4.2 docs/README.md is missing, empty or unsafe')
    args = parser.parse_args()
    root = args.project.expanduser().resolve()
    if not root.is_dir():
        print('ERROR: project directory does not exist'); return 2
    mem = root / '.ai-memory'
    if not mem.is_dir() or mem.is_symlink():
        print('ERROR: missing or symlinked .ai-memory directory'); return 1
    errors, warnings = [], []
    for filename in CORE:
        p = mem / filename
        if not p.is_file() or p.is_symlink(): errors.append('Missing or symlinked core: '+filename)
        elif p.stat().st_size == 0: errors.append('Empty core: '+filename)
    docs = root / 'docs'
    index = docs / 'README.md'
    doc_problem = None
    try:
        if docs.is_symlink() or not docs.is_dir():
            doc_problem = 'Missing, non-directory or symlinked docs directory'
        elif index.is_symlink() or not index.is_file() or index.stat().st_size == 0:
            doc_problem = 'Missing, empty or symlinked docs/README.md'
    except OSError:
        doc_problem = 'Cannot inspect docs/README.md'
    if doc_problem:
        (errors if args.require_docs else warnings).append(doc_problem + '; check V4.2 documentation setup')
    monthly = mem / 'CHANGELOG'
    if not monthly.is_dir() or monthly.is_symlink(): errors.append('Missing or symlinked CHANGELOG directory')
    sources = []
    mainlog = mem / 'CHANGELOG.md'
    if mainlog.is_file() and not mainlog.is_symlink(): sources.append(mainlog)
    if monthly.is_dir() and not monthly.is_symlink():
        sources.extend(sorted(p for p in monthly.glob('*.md') if re.fullmatch(r'\d{4}-\d{2}\.md',p.name) and not p.is_symlink()))
    indexes = {}
    for p in sources:
        label = p.relative_to(mem).as_posix()
        try: recs, old = records(p)
        except (OSError, UnicodeError):
            errors.append('Cannot read UTF-8/UTF-16 log: '+label); continue
        if old: warnings.append(f'{label}: {old} old or unrecognized entries; manual review required')
        idx = {}
        for rid, month, body in recs:
            if rid in idx: errors.append(f'{label}: duplicate {rid}')
            idx[rid]=(month,body)
            if p != mainlog and p.stem != month: errors.append(f'{label}: wrong month for {rid}')
        indexes[label]=idx
    master=indexes.get('CHANGELOG.md',{})
    archived={}
    for label, idx in indexes.items():
        if label=='CHANGELOG.md': continue
        for rid,(month,body) in idx.items():
            if rid in archived: errors.append('Duplicate across monthly files: '+rid)
            archived[rid]=(month,body)
    for rid,(month,body) in master.items():
        expected=indexes.get('CHANGELOG/'+month+'.md',{})
        if rid not in expected: errors.append('Missing monthly copy: '+rid)
        elif expected[rid]!=(month,body): errors.append('Body mismatch: '+rid)
    for rid in archived.keys()-master.keys():
        warnings.append('Archive-only entry (may be normal retention): '+rid)
    if not master and not archived: warnings.append('No recognized new-format log IDs; manually check history and retention')
    for p in (root/'CHANGELOG.md',root/'CHANGELOG'):
        if p.exists(): warnings.append('Old root log path exists; confirm read-only pointer or migration: '+p.name)
    for w in warnings: print('WARN:',w)
    for e in errors: print('ERROR:',e)
    print(f'Checked {len(sources)} logs; {len(master)} main IDs; {len(archived)} archive IDs; {len(errors)} errors; {len(warnings)} warnings.')
    print('Scope: core structure, docs index presence and recognized log IDs only; not a business, documentation-content, security or historical completeness test.')
    return 1 if errors else 0

if __name__=='__main__': sys.exit(main())
