# V4.3 增量工作流与可选本地工具

## 恢复和持续保存

1. 打开真实项目，按已验证的规则入口（AGENTS.md 等）进入。每个真实任务先恢复索引、状态、活动任务、交接及相关 docs；用最近的检查点定位工作，再核对文件与当前用户指令。不能把旧聊天建议视为新授权。普通问答不强制保存。
2. 编号沿用现有活动任务 ID；保存本次用户要求、范围、验收条件、预计受影响文件与文档。可选调用 `checkpoint --phase start` 建立明确文件指纹基线，在相应文件修改前用 --map SOURCE=DOC 记录实际影响关系。尚未知文件时后续核实并明确补充基线，不能伪造修改前证据。
3. 需求确认、重要文件变更、测试结束、长任务阶段完成、上下文压缩/切换前写入 session/HANDOVER、实际状态和阶段检查点；不等最终回复或额度耗尽。重要事件才双写日志；普通阶段保存不制造虚假开发日志。脚本只追加结构化检查点，不能替代更新 Markdown。
4. 交接或暂停时保存实际完成/未完成、文件、验证状态、风险、下一动作，把检查点 ID 写入 HANDOVER。接手者先读真实任务，按 ID 核验上一检查点文件；有差异先识别新增修改，不自动恢复/覆盖；确认业务上下文后可写入接收回执。回执只证明列出的文件指纹一致，不代表验证通过或独占任务。
5. 收尾核对验收、测试实际结果和文档变更。用 start 检查点做 docs-check；没有映射、变更无文件证据、文档缺失或业务语义不明时人工核验并记录。变化提醒不判定业务文档正确；源文件修改但说明无需更新时记录原因。完成或暂停后保存状态和正式日志。
6. 大项目按模块优先级分批扫描、继承已有资料及旧账号已保存在项目内的文件；记录范围和遗漏，不采集其他账号聊天、不扫描个人目录。

## 可选 Python 3.8+ 脚本

所有命令中的 PROJECT 是真实项目根路径；SCRIPT 是 Skill 安装目录 scripts/memory_workflow.py 的实际路径，使用引号。可选复制此脚本到项目 .ai-memory/scripts/（合并旧脚本前先核验）；无需 Git、网络、数据库或 API。

| 命令（python SCRIPT --project PROJECT 后） | 行为 |
|---|---|
| resume [--task ID] | 列出核心入口和最近每任务的检查点；只读，仍需读 Markdown |
| checkpoint --task ID --phase start/progress/handoff/paused/completed --actor TOOL --summary TEXT --next TEXT [--file PATH] [--map SOURCE=DOC] | 写入独立 JSON；路径和映射可多次提供。已存在的 Markdown 与检查点不覆盖 |
| verify --checkpoint CP-ID | 对比保存时显式跟踪文件的 SHA-256、存在/缺失；变化、未跟踪或不可读返回 1 |
| accept --checkpoint CP-ID --actor TOOL | 仅在最新有效 handoff/paused 检查点、至少一个实际存在的跟踪文件、全部状态匹配且历史记录无读取异常时追加回执；接手人事先核验业务语义 |
| docs-check --checkpoint CP-ID | 比对开始时显式映射的源文件和文档；缺失、变更或无法核验返回 1，无映射也返回 1 |
| search --query TEXT [--limit N] | 只搜索 .ai-memory/ 和 docs/ 内 Markdown，输出路径及行号；字面搜索，按范围/文件大小限制，报告跳过项 |
| review [--limit N] | 列出最近阶段为 completed 的任务检查点及同任务重复摘要候选，供人工核验整理；不删除、不合并 |
| hook-context --event SessionStart/UserPromptSubmit | 接受工具的事件 JSON，返回有限的恢复/保存流程提示；只读，不采集对话数据 |

示例（在 Skill 目录执行，路径、ID 及内容均为示意，必须替换成真实任务）：

```bash
python scripts/memory_workflow.py --project "D:/Project" resume
python scripts/memory_workflow.py --project "D:/Project" checkpoint --task TASK-20261221-001 --phase start --actor Codex --summary "修订订单列表，尚未开始" --next "核对查询接口" --map "src/orders.py=docs/API/orders.md"
python scripts/memory_workflow.py --project "D:/Project" checkpoint --task TASK-20261221-001 --phase handoff --actor Codex --summary "已调整查询，待核验" --next "运行获准的测试" --file "src/orders.py" --file ".ai-memory/HANDOVER.md"
python scripts/memory_workflow.py --project "D:/Project" verify --checkpoint "CP-实际返回ID"
python scripts/memory_workflow.py --project "D:/Project" accept --checkpoint "CP-实际返回ID" --actor "Claude Code"
python scripts/memory_workflow.py --project "D:/Project" docs-check --checkpoint "CP-实际start检查点ID"
python scripts/memory_workflow.py --project "D:/Project" search --query "订单"
python scripts/memory_workflow.py --project "D:/Project" review
```

结果 0 指本次命令正常或跟踪检查匹配；1 指需人工复查、检查不通过或缺少证据；2 指输入、路径或运行错误。输出 JSON；hook-context 为非阻塞提示，非法输入返回空 JSON 和 0。检查点不属于备份，不能用于恢复文件原文。文件大小上限 16 MiB，Markdown 搜索每文件 2 MiB，最多 5,000 文件条目，恢复最多读 10,000 个检查点；检查点单文件 128 KiB、跟踪路径/映射最多 100 项，搜索结果上限 200。超过范围时分批并如实记录。无 Python 时人工记录相同证据，文件校验用可用工具；不可用则标明未核验。仅在单写者或协调可靠时修改共享 Markdown；不同检查点是独立记录，不提供跨进程任务锁，检查过程中其他程序仍可能改文件。拒绝显式链接/reparse point、跨目录及常见凭证路径；不保证识别全部敏感数据，不记录秘密或完整原始对话，不用于不可信并发文件系统。

## 记忆去重与压缩

每次长任务结束或交接前可按需运行 review 和 check_memory。按 task/log ID、实际内容、来源和状态核验重复候选，摘要重复并不等同于事件重复。可在 MEMORY-DIGEST.md 更新紧凑的当前事实、有效决策、待办、被替代规则与来源链接；模板见 assets/templates/MEMORY-DIGEST.md。只保留摘要索引，不覆盖主日志、月度历史、session 或旧检查点。任务关闭需实际验收证据，历史结论不能冒充当前状态。对冲突标注双方来源并等待核实，不静默选择。digest 默认人工/AI 按任务节点维护，脚本仅报告候选。长期记忆及独立检查点/回执不属于两个根目录的自动清理目标；不对每次工具调用生成记录。

## 自动触发的适配与限制

持续项目规则是通用方案；可在实际支持 Hooks 的工具中选择预置接口。参照 references/adapters.md 和 assets/hooks/session-context.example.json。在授权的项目信任设置内启用，替换绝对项目及脚本路径，合并而非覆盖既有 Hooks；不要安装为用户级/全局钩子。SessionStart 提示恢复，UserPromptSubmit 提示实际任务的保存流程；仅返回固定说明，不读取或归档 prompt、transcript、tool 输入或输出。关键阶段的真实摘要仍由 AI 在任务进行中主动填写（或用户调用 checkpoint）。不自动阻断会话，不使用 Stop 事件制造循环，不保证崩溃时触发。实际验证两个不同工具读取同一项目、写入检查点及复核回执后方可标记相应集成已验证。

V5.0 按 context-v46.md 优先使用有预算的任务相关检索，不默认展开全部最近日志及检查点；重要约束、当前任务原文及具体证据仍须阅读。并行修改前按 coordination-v46.md 认领及核对范围，公共投影使用指纹比较发布，正式日志由指定单写者双写；独立检查点/接收回执仍继续使用。
