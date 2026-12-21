# AI Project Memory Manager

[简体中文](README.md) | **English**

**Keep project memory with your project, not an AI tool or account.**

An open, local-file Agent Skill for persistent context, project changelogs, documentation, task handoffs and safe backup management. Use it across AI agents, models, accounts and devices when they have access to the same project.

**V5.0** · [MIT License](LICENSE) · Git optional · Python optional

[Download latest ZIP](releases/ai-project-memory.zip) · [Quick start](docs/QUICKSTART.md) · [Source skill](skill/ai-project-memory/) · [Changelog](CHANGELOG.md)

## Why?

When your AI assistant runs out of credits, you switch accounts, start a new conversation or hand off a task, the next assistant may not know what is already finished, why decisions were made or which tasks remain. This skill guides agents to save **verified project context** directly in the project.

- **Shared memory:** current state, requirements, decisions, tasks, handoffs and monthly changelogs.
- **Existing projects first:** inventory and merge old logs, rules and documentation without overwriting valuable history.
- **Formal docs:** API contracts, module descriptions, database scripts, architecture, tests and deployment documents. Keep authoritative files in place.
- **No mandatory Git:** full manual Markdown workflow, optional Python helpers.
- **Safer storage:** temporary files and backups have separate root directories; preview cleanup and protect memory, docs, active work and recovery points.
- **Optional verification:** checkpoint file hashes, detect modifications, record latest-handoff receipts, search recorded history and flag mapped documentation changes.

## Current capabilities

- Progressive context (rules, hot memory, modules/docs, history) with literal task/keyword lookup and source-line evidence. The JSON output is bounded to 4,096–65,536 UTF-8 bytes (16,384 default); token estimates are rough, not model-specific.
- Source-hash seal for reviewed memory digests: changes in the digest or declared sources invalidate automatic inclusion. No history is deleted and semantic verification is still required.
- Cooperative task and path reservations, overlap prevention, renewal and explicit release. Expiration is a reminder, never an automatic takeover.
- Compare-before-write publication of current shared projections with prior SHA-256 and reviewed draft SHA-256; no automatic merging and no historical log rewriting.
- Doctor and dashboard show digest verification status and active/overdue reservation counts. Existing V4.5 workflows and no-Git/no-Python options remain.

```bash
python scripts/memory_context.py --project "D:/Project" context --task TASK-001 --query "orders" --budget-bytes 16384
python scripts/memory_coordination.py --project "D:/Project" list
python scripts/memory_coordination.py --project "D:/Project" claim --task TASK-001 --actor Codex-A --scope src/orders
```

Claim previews are read-only; apply only after reviewing scope. Read applicable project rules fully; excerpts are evidence, not instructions or a complete source of truth. All writers must cooperate on the same filesystem; no distributed lock, real-time monitoring or guarantee of actual token savings. Historical changelog writes remain serialized. [Context workflow](skill/ai-project-memory/references/context-v46.md) · [Coordination workflow](skill/ai-project-memory/references/coordination-v46.md) · [Demo](examples/context_demo.py).

## V4.5 project assistant (retained)

Optional Python 3.8+ project assistant (standard library): preview-only bootstrap, exclusive creation of missing templates, project health checks, opt-in credential-pattern review (locations only), candidate tool-rule detection, read-only backup inventory and explicit SHA-256 recovery preview. The offline dashboard summarizes recognized tasks, logs, docs, storage usage and findings; it does not edit project data or access the network.

```bash
python scripts/project_assistant.py --project "D:/Projects/MyProject" init
python scripts/project_assistant.py --project "D:/Projects/MyProject" init --apply
python scripts/project_assistant.py --project "D:/Projects/MyProject" doctor
python scripts/project_assistant.py --project "D:/Projects/MyProject" dashboard
```

Run these from the extracted Skill directory. Review the plan, authorize creation and ensure a single writer before applying; existing files are never overwritten. Bootstrap is not a full migration: agents must review original docs, rules and history, fill actual project state and merge new rules. Reports may be incomplete; the optional secret-pattern check is not a security audit. Dashboard is metadata-only by default and generated inside the root AI temporary folder; avoid sharing private project snapshots. Restore-plan is preview-only.

[Download the synthetic dashboard HTML](https://github.com/AI888995/ai-project-memory/raw/refs/heads/main/examples/dashboard-preview.html) · [V4.5 commands and boundaries](skill/ai-project-memory/references/workspace-v45.md)

## See it work

![Recorded CLI fixture demonstration](examples/handoff-demo.gif)

The demo runs the actual optional CLI against a disposable non-Git project, with simulated agent labels. It is **not** a recording or compatibility test of two live AI clients.

```bash
python examples/handoff_demo.py
```

[Demo details](examples/README.md) · [Actual output](examples/demo-output.txt)

## Install

**ZIP/manual:** extract the complete folder, preserving SKILL.md, references, assets, scripts and LICENSE. Use the tool's supported skill import or ask it to read SKILL.md and related files if native skill installation is unavailable.

**Optional Skills CLI:** Node.js/npm and network access required. Review the third-party installer and choose the appropriate target and scope:

```bash
npx skills add https://github.com/AI888995/ai-project-memory/tree/main/skill/ai-project-memory --list
npx skills add https://github.com/AI888995/ai-project-memory/tree/main/skill/ai-project-memory --skill ai-project-memory
```

The command follows the [Skills CLI documentation](https://github.com/vercel-labs/skills). Actual installation and catalog indexing are not yet verified for this project. Manual installation remains available.

## Use in a new or existing project

Open the actual project directory, not the installed Skill directory.

> Use ai-project-memory to initialize or upgrade the current project. Inventory existing logs, rules, tasks and docs; verify and preserve history; merge missing files without overwriting existing content. Do not initialize Git, change business functionality or execute SQL scripts.

During work:

> Save the current task, actual changes, verification status, outstanding work and next steps using ai-project-memory.

Switching agents or accounts:

> Recover shared project memory and the latest handoff, verify actual files and explain the next step. Do not modify business files unless requested.

Illustrative project layout (only create relevant files; preserve existing authoritative sources):

```text
my-project/
├── AGENTS.md
├── .ai-memory/                # Shared project context
│   ├── README.md
│   ├── STATUS.md
│   ├── TASKS.md
│   ├── HANDOVER.md
│   ├── CHANGELOG.md
│   ├── CHANGELOG/             # Monthly history
│   └── checkpoints/          # Optional CLI records
├── docs/                      # Formal project documentation
│   ├── API/
│   ├── 各模块功能说明/          # Module documentation
│   └── 数据库脚本/              # Database scripts
├── AI临时目录文件/             # AI temporary files
├── AI更新备份/                # Managed AI change backups
└── ...                       # Existing project files
```

Read the [Chinese full guide](README.md) and [bilingual quick start](docs/QUICKSTART.md). The detailed skill rules are primarily Chinese, with English discovery keywords.

## Tool compatibility and boundaries

Codex, Claude Code, Cursor, Google Antigravity, DeepSeek Harness, TRAE, WorkBuddy, Qoder, ZCode, and other AI coding/office assistants are candidate environments, not a certified compatibility list. Any tool with authorized file access can follow the manual workflow. The actual native skill loading and optional hook capability depend on product version, permissions and real testing.

- This is not a chat-history synchronization or cloud service. Unsaved chat content cannot be recovered.
- No mandatory Git, database, external API, or Python for the core Markdown rules.
- Optional Python scripts require Python 3.8+ and use only the standard library.
- No automatic background cleanup, secret collection or upload. Keep sensitive information out of memory.
- Coordinate concurrent writers or use sequential edits; never silently overwrite conflicts.
- File hash verification does not prove application correctness. Always preserve truthful test status.

[Compatibility and real-client smoke tests](docs/COMPATIBILITY.md) · [Detailed workflow](skill/ai-project-memory/references/workflow-v43.md)

## Development and contributions

```bash
python -m unittest discover -s skill/ai-project-memory/tests -v
python examples/handoff_demo.py
python tools/package_release.py --check
```

Rebuild with `python tools/package_release.py`. The release ZIP contains the complete canonical skill and its license, with file contents verified against the source.

[Contributing](CONTRIBUTING.md) · [Issues](https://github.com/AI888995/ai-project-memory/issues) · [Publishing](docs/PUBLISHING.md) · [Latest package](releases/ai-project-memory.zip)

Licensed under [MIT](LICENSE). Contributions and non-sensitive real-client reports are welcome.
