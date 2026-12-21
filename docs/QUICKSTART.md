# Quick start / 快速开始

## 1. Install / 安装

[Download V4.6 ZIP](../releases/ai-project-memory-v4.6.zip) and extract the complete `ai-project-memory/` directory. Import/copy the folder using your AI tool's supported installation method. If native Skill loading is unavailable, ask the tool to read SKILL.md and its referenced files.

支持第三方 Skills CLI 的环境可先列出指定目录中的技能（需 Node.js、npm 与网络）：

```bash
npx skills add https://github.com/AI888995/ai-project-memory/tree/main/skill/ai-project-memory --list
npx skills add https://github.com/AI888995/ai-project-memory/tree/main/skill/ai-project-memory --skill ai-project-memory
```

CLI 由第三方维护，按提示选择实际支持的目标工具和范围；不要求安装到全部工具。首次运行 npm 会下载 CLI，请先确认来源与权限。命令依据 [Skills CLI documentation](https://github.com/vercel-labs/skills)，此仓库尚未核验真实安装或目录收录。ZIP/manual 是独立备选。

## 2. Initialize an existing or new project / 接管项目

Open the actual project, not the skill folder. Grant only necessary local access and ask:

> Use ai-project-memory to initialize project memory. Inventory existing logs, rules, tasks and docs first; preserve history, review and merge rather than overwrite. Build .ai-memory and docs indexes, plus the separate root temporary and backup folders. Do not initialize Git, modify business functionality, run SQL scripts or deploy.

中文指令：

> 使用 ai-project-memory 初始化当前项目。先盘点并核验已有日志、需求、项目规则、活动任务与正式文档，保留历史，安全迁移至共享记忆；建立 docs 索引和根目录独立临时及备份目录。无需 Git，不修改业务功能，不执行数据库脚本或部署。

## 3. Resume and save / 恢复与保存

> Read the project memory, verify current files, recover the latest task and tell me what remains. Do not change business files until requested.

> 恢复项目共享记忆，核对实际文件与最近交接，告诉我下一步；仅恢复，不修改业务功能。

Save at task start and meaningful milestones, especially before switching tools. A new tool can only recover saved project context, not unavailable chat history.

## 4. Upgrade / 升级

Replace the installed Skill with the V4.6 folder using the tool's own supported method; keep a copy of the previous Skill if needed. Preserve all project .ai-memory, docs and history. Ask the AI to perform an incremental review. Do not overwrite existing project files with blank templates.

CLI users can consult `npx skills check` / `npx skills update` in the official CLI docs; review the target and version before updating.

## 5. Try a non-sensitive demo / 体验

```bash
python examples/handoff_demo.py
```

See [demo](../examples/README.md), [compatibility](COMPATIBILITY.md) and the [full Chinese guide](../README.md).

## 6. Optional V4.5 helper / 可选项目管理工具

In the installed Skill folder run:

```bash
python scripts/project_assistant.py --project "D:/Projects/MyProject" init
python scripts/project_assistant.py --project "D:/Projects/MyProject" init --apply
python scripts/project_assistant.py --project "D:/Projects/MyProject" doctor
python scripts/project_assistant.py --project "D:/Projects/MyProject" dashboard
```

Review first; apply only after authorization. The initializer creates missing templates only, and never migrates history or overwrites project files. Agents must verify old docs/history and merge relevant rules. Open the dashboard's returned relative path locally; it is a disposable offline snapshot, not a live service. See [V4.5 commands](../skill/ai-project-memory/references/workspace-v45.md).

## 7. V4.6 Context & coordination / 上下文与协作

```bash
python scripts/memory_context.py --project "D:/Project" context --task TASK-001 --query "订单 审批" --budget-bytes 16384
python scripts/memory_coordination.py --project "D:/Project" list
python scripts/memory_coordination.py --project "D:/Project" claim --task TASK-001 --actor Codex-A --scope src/orders
```

Read applicable rules in full first; use the bounded context to open relevant source passages. After confirming scope, append --apply to the claim command. Use the same actual directory, coordinate all writers; no automatic expired-claim takeover. See [context](../skill/ai-project-memory/references/context-v46.md) and [coordination](../skill/ai-project-memory/references/coordination-v46.md). Upgrade existing AGENTS.md manually rather than overwriting.
