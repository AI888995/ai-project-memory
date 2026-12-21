# 项目共享记忆索引
- 项目根目录：当前项目（不使用其他项目的绝对路径）
- 时区：待确认
- 规则入口：AGENTS.md 或已验证的兼容入口
- 日志策略：主日志和月度归档双写；月度创建权限按原项目规则
- 历史分析范围：待填实际已读和未读范围
- 工具接入及验证状态：待记录实际结果

## 必读
PROJECT.md、STATUS.md、HANDOVER.md、相关 TASKS.md、CHANGELOG.md。
## 按需读取
CHANGELOG/YYYY-MM.md、sessions/、modules/ 及实际存在的长期记忆文件。
## 持续维护
任务开始前恢复，修改前保存任务要求，关键阶段保存，结束时核对并更新；未验证不写通过；Git 可选；不得保存敏感凭证。发生冲突不覆盖。按项目规则及 ai-project-memory Skill 的实际流程执行。

## 存储位置
根目录 `AI临时目录文件/` 与 `AI更新备份/` 为独立可清理区域，均不属于本记忆目录。策略见 `STORAGE-POLICY.json` 与 `policy/storage.md`。禁止按容量清理本目录、历史日志和唯一成果。

## 正式项目文档与接入记录
- 正式文档入口：../docs/README.md（模块说明、API、数据库、架构等；按实际索引）
- 既有项目接入/升级：IMPORT-REPORT.md（如存在，含来源、范围、冲突与待补）
- 正式文档、长期记忆均不属于容量清理对象；任务结束前同步受影响的 docs，详见 policy/project-docs.md。

## V4.3 恢复与检索
- .ai-memory/policy/workflow-v43.md：可选检查点、交接验证、检索及摘要维护规则。
- MEMORY-DIGEST.md（按需）：有来源的事实、决策、待办及历史索引。
- checkpoints/ 和 receipts/（按需）：真实阶段记录与跟踪文件核验回执；不是自动清理目标。
- 未安装 Python 或未接入 Hooks 的工具继续通过 Markdown 履行相同生命周期。

- V4.5 可选项目辅助工具见 `.ai-memory/policy/workspace-v45.md`：初始化先预览并只补缺失，项目健康检查、工具候选识别、备份恢复预览默认只读；仪表盘生成于根临时目录，默认不嵌入项目正文。已有规则核对后增量合并，禁止把模板初始化当成真实历史继承或业务验收。

## V4.6 分层上下文与协作
按 policy/context-v46.md 只取任务相关证据（适用规则必须完整阅读）；MEMORY-DIGEST.md 源清单封签 context/DIGEST-SOURCES.json，源变化需复核。policy/coordination-v46.md 说明多 AI 任务/路径认领、发布和释放；coordination/ 为协作记录，非清理目标。
