# AI Project Memory Manager V5.0 — 使用说明

本目录是可安装的通用 Agent Skill，不是某个项目的记忆目录。项目实际记忆始终写入用户授权的项目根目录 `.ai-memory/`，所有工具共用。不要把本目录当作项目根目录。

## 安装

V5.0 延续 V4.5、V4.4 和 V4.3 的核心工作流，新增开源许可与更便捷的发布和安装指南。完整项目介绍、英文说明和示例见 [GitHub 仓库](https://github.com/AI888995/ai-project-memory)。采用 [MIT 许可证](LICENSE)。

如使用第三方 Skills CLI（需 Node.js/npm、网络），可使用：

```bash
npx skills add https://github.com/AI888995/ai-project-memory/tree/main/skill/ai-project-memory --skill ai-project-memory
```

真实客户端安装需按产品版本验证；无 CLI 时按以下手动方式使用。升级请替换已安装的 Skill 文件夹，不覆盖项目中已存在的记忆、日志及 docs。
1. 解压，保留完整 `ai-project-memory/` 文件夹（包含 SKILL.md、references、assets、scripts）。
2. 在支持本地技能导入的产品中选择此目录或按产品要求选择 ZIP；在支持技能目录的工具中复制完整目录到其实际支持的技能位置。各工具版本差异见 references/adapters.md。
3. 打开需要管理的实际项目，授予必要的本地读写权限。
4. 输入：`使用 ai-project-memory 技能，初始化当前项目共享记忆。先盘点已有项目，核验并继承历史、活动任务、规则及文档，安全迁移现有 CHANGELOG 到 .ai-memory/，建立 docs 正式文档索引并补全已核验模块资料，不强制使用 Git，不修改业务功能。`
5. 新工具接手时打开同一个项目，输入：`恢复项目共享记忆，核对实际文件，继续上次未完成的任务。` 若只想了解情况，输入“仅恢复记忆，不修改业务文件”。

不支持原生技能的工具：让它读取 SKILL.md、相关 references 和项目 AGENTS.md。只读工具由用户将生成的记忆更新保存回项目。Skill 按需激活，不能保证每次自动运行；初始化会按能力建立持续项目规则入口。

## 常用指令
初始化项目记忆 / 恢复项目记忆 / 保存项目记忆 / 继续上次任务 / 交接当前任务 / 查询历史修改 / 检查项目记忆 / 整理项目记忆 / 创建项目快照 / 接入新 AI 工具。

## 可选检查脚本
Python 3.8+ 标准库，无外部依赖，执行 `python scripts/check_memory.py --project "实际项目路径"`。只读检查核心文件、带新 ID 的日志重复及主日志/月度归档一致；旧格式无 ID 日志提示人工检查。退出码 0 无检测到错误，1 存在错误，2 参数或路径错误。不代表业务测试或安全扫描通过。没有 Python 不影响核心 Skill。

## 兼容与限制
支持无 Git 项目；不自动安装 Git、依赖，不上传、不部署、不提交。跨设备需要用户同步同一项目及隐藏目录。不同工具的实际加载、文件权限、Hooks、并发及云端沙箱均需实机验证；尚未落盘的聊天无法保证恢复。安装本 Skill 不会自动迁移或读取旧账号聊天。

开放规范：https://agentskills.io/specification

## V4.2 存储与安全清理
初始化时建立根目录 `AI临时目录文件/` 和 `AI更新备份/`，长期记忆和日志仍放 `.ai-memory/`。详见 references/storage.md。默认只预览：`python scripts/manage_storage.py --project "实际项目路径"`；用户确认本次范围后增加 `--apply` 执行（不调用外部程序、不自动定时、不依赖 Git）。自动触发需工具支持及用户事先授权。旧 snapshots 不直接清理。

## V4.2 已有项目接管与正式文档
已有项目首次接入或旧版升级不得重建历史。依 references/initialization.md 完成盘点、核验、历史及任务继承、资料索引；在 .ai-memory/IMPORT-REPORT.md 记录实际范围、来源、冲突与待补。建立/合并根目录 docs/README.md，按实际项目启用 API、各模块功能说明、数据库脚本、架构、需求设计、部署、测试等分类。已有权威文件原位引用，实际迁移脚本不擅自移动或执行。业务修改后同步受影响文档，未同步列为待办；docs 不纳入清理。详见 references/project-docs.md。可在检查脚本加 --require-docs 检查正式文档入口。

## V4.3 恢复、保存及交接验证
详见 references/workflow-v43.md。可选 scripts/memory_workflow.py（Python 3.8+ 标准库），提供 resume、checkpoint、verify、accept、docs-check、search、review 和 hook-context；使用 --project 明确真实项目根路径。阶段记录不覆盖旧 Markdown，不采集聊天原文。assets/hooks/session-context.example.json 是需授权、替换路径及实测的 Codex/Claude Code Hook 合并样例；无 Hook 时按项目规则执行，其他工具走相同路径。

## V4.5 本地项目管理辅助

安装目录中运行（Python 3.8+ 可选）：

```bash
python scripts/project_assistant.py --project "D:/Projects/MyProject" init
python scripts/project_assistant.py --project "D:/Projects/MyProject" init --apply
python scripts/project_assistant.py --project "D:/Projects/MyProject" doctor
python scripts/project_assistant.py --project "D:/Projects/MyProject" dashboard
python scripts/project_assistant.py --project "D:/Projects/MyProject" detect
python scripts/project_assistant.py --project "D:/Projects/MyProject" backups
```

详细边界和恢复预览见 [workspace-v45.md](references/workspace-v45.md)。初始化默认只预览，明确授权后只创建缺失文件；真实历史与业务状态仍需 AI 核验填充。仪表盘为本地离线快照，不会向外传输。疑似凭证扫描 `doctor --scan-secrets` 需获授权，只输出位置和规则，不输出值，无安全保证。原有手工工作流继续可用。


## V5.0 长期记忆与多 AI 协作

```bash
python scripts/memory_context.py --project "D:/Project" context --task TASK-001 --query "订单 审批" --budget-bytes 16384
python scripts/memory_context.py --project "D:/Project" digest-status
python scripts/memory_coordination.py --project "D:/Project" list
python scripts/memory_coordination.py --project "D:/Project" claim --task TASK-001 --actor Codex-A --scope "src/orders"
```

按 references/context-v46.md 管理分层记忆、关联原文与摘要来源封签；按 references/coordination-v46.md 认领任务/路径、核验文件、比较后发布公共状态、释放。默认预览的写命令获准后 --apply。输出预算为字节，Token 仅粗估；适用规则需完整读取。协作认领不是强制权限、分布式锁或自动接管；历史日志仍指定单写者双写。适配不同实际客户端仍须实机测试。
