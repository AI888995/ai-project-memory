# V5.0 多 AI 工具协作控制

## 协作约定
同一项目目录、同一 .ai-memory；每个执行者使用独立的真实任务 ID 与 actor（例如 Codex-A、Claude-B）。先确认需求与预计修改范围、查看活动认领，然后在开始实际修改前认领；只读分析不必认领。不同任务可以认领不重叠的文件和目录。同一任务不能被重复认领；父目录与其子文件冲突，路径按 Unicode 规范化/大小写保守比较。避免将整个项目目录或共享记忆作为长时独占范围；认领最小真实业务/文档范围。任务范围扩大先续约并补充 scope，再修改；不要抢占其他工具的工作。

```bash
python scripts/memory_coordination.py --project "D:/Project" list
python scripts/memory_coordination.py --project "D:/Project" claim --task TASK-001 --actor Codex-A --scope "src/orders" --scope "docs/API/orders.md"
python scripts/memory_coordination.py --project "D:/Project" claim --task TASK-001 --actor Codex-A --scope "src/orders" --scope "docs/API/orders.md" --apply
```

--apply 后记录返回的 CLAIM-ID 到本任务 session/检查点（不替代任务 ID）。系统使用同一短时目录锁，检查重叠并创建独立认领记录。另一工具的重叠认领将拒绝，不覆盖。默认 120 分钟提醒；可选 5–1440 分钟 --minutes。到期只提醒，**不自动抢占、删除、释放、授权接手**；停下并核实任务/进程和文件状态，经原执行者及用户确认后释放，再认领。无法证明旧执行者停止时不得接管。

```bash
python scripts/memory_coordination.py --project "D:/Project" renew --claim CLAIM-实际值 --actor Codex-A --scope "src/tax.py" --apply
python scripts/memory_coordination.py --project "D:/Project" list --task TASK-001
python scripts/memory_coordination.py --project "D:/Project" list --scope "src/orders"
```

续约只适用于未过期的原 actor，检查新增范围，无冲突方可修改；失败保留原认领。任务中断/过期先人工核对。认领目录在 .ai-memory/coordination/active/，结束转入 history/，不属于容量清理目标；短锁为 .writer-lock，只保护 CLI 的认领/续约/释放/发布/摘要封签等短操作。崩溃残留锁或未知损坏记录先核验无写入者、保留证据，再经用户确认手动处理；不提供强行解锁。目录数据不跨设备自动同步。

## 修改前核验和公共记忆发布
认领时保存明确范围的文件 SHA-256、missing 或 directory。目录仅保护范围，不递归快照。实际读取具体文件时保存其指纹；编辑前核对认领、范围、原指纹；文件变化停止，区分自己已验证的更新与他人变化，禁止简单重取 SHA 绕过冲突：

```bash
python scripts/memory_coordination.py --project "D:/Project" fingerprint --path "src/orders/index.py"
python scripts/memory_coordination.py --project "D:/Project" guard --claim CLAIM-实际值 --actor Codex-A --path "src/orders/index.py" --expected "编辑前指纹"
```

guard 只是事前核验，并不替代实际编辑工具、备份或文件系统强制权限。并行 AI 不要长期锁定公共 TASKS、STATUS、HANDOVER、MEMORY-DIGEST。先读取当前内容及其 SHA-256；将合并后的候选 Markdown 写在受管临时目录内，保留其他任务与未完成事项。在确认内容和实际任务状态后通过短锁+比较原 SHA 发布。只支持已存在的 UTF-8 当前状态投影，保持 BOM；不允许发布历史日志、规则、备份、源码或其他文档，避免用整份旧内容覆盖历史。

```bash
python scripts/memory_coordination.py --project "D:/Project" fingerprint --path ".ai-memory/HANDOVER.md"
python scripts/memory_coordination.py --project "D:/Project" publish --claim CLAIM-实际值 --actor Codex-A --target ".ai-memory/HANDOVER.md" --expected "读到的原文件SHA256" --draft "AI临时目录文件/tasks/TASK-001/handover.md"
python scripts/memory_coordination.py --project "D:/Project" publish --claim CLAIM-实际值 --actor Codex-A --target ".ai-memory/HANDOVER.md" --expected "读到的原文件SHA256" --draft "AI临时目录文件/tasks/TASK-001/handover.md" --draft-sha "预览返回的draft_sha256" --apply
```

如果原目标或草稿改变，拒绝发布，原文件不覆盖，草稿保留；重新读取双方内容与任务索引，仅合并实际新增/更正，保留用户要求、其他任务和来源后重新预览。摘要发布后重新核对封签。STATUS/TASKS/HANDOVER 等须实际语义核验，不自动把发布成功当作完成任务。正式 CHANGELOG 双写仍遵循 changelog.md：所有写者约定在同一时刻只由一个指定日志写入者操作，重读原文件、按同一 ID 双写并核对；本版本 publish 不自动处理日志。没有共享锁的客户端使用单写者安排/独立工作目录；否则仅只读。

## 停止、交接、回收
先保存真实阶段检查点、任务状态、交接及必要正式日志；按原批准范围做测试，标明实际结果。完成或暂停且已确认执行者不再修改后释放：
```bash
python scripts/memory_coordination.py --project "D:/Project" release --claim CLAIM-实际值 --actor Codex-A --apply
```
释放记录存历史；下一执行者先核验原检查点/交接、真实文件和最新活动认领，再认领同一任务与范围。释放不等于任务完成。保留到期/释放历史，不自动删除；多个设备只有共享同一可靠文件系统、所有写入者遵守同一规则时才适用。不同本地副本/网盘异步同步不提供分布式锁、原子比较写或强制互斥，需指定单写者。没有可靠的锁、实际工具权限或 Python 时人工认领清单、顺序写入和冲突复核，不能宣称自动防并发。
