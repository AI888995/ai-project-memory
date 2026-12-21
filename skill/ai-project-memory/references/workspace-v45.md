# V4.5 项目管理辅助工具

## 适用范围

可选 Python 3.8+ 标准库，运行路径相对 Skill 安装目录。核心 Markdown 工作流不变，无 Python 时人工执行。所有命令必须显式指定真实项目根目录；不要在个人主目录、系统根目录或 Skill 本身运行。执行前确认单写者，不把脚本当成并发锁或安全沙箱。脚本拒绝项目内链接、Windows reparse point、挂载点、硬链接及特殊文件；文件系统存在对抗性并发时仍应暂停。

## 初始化与升级

```bash
python scripts/project_assistant.py --project "D:/Projects/MyProject" init
python scripts/project_assistant.py --project "D:/Projects/MyProject" init --apply
# 只有适合开发型项目时，额外建立正式文档分类目录
python scripts/project_assistant.py --project "D:/Projects/MyProject" init --with-doc-folders --apply
```

- 默认只读，先列创建/保留、冲突、已存在的根日志和工具规则候选。确认项目路径、计划和单写者后才 --apply。出现冲突不执行整批写入；I/O 中断可能部分创建，核对后再次预览、只补缺失，不自动回滚。
- 仅排他创建缺失的核心模板、根 docs 索引、独立存储目录、项目规则和政策文件，存在的文件（即使为空）均不覆盖。不会生成 Git、执行构建或数据库、安装工具、创建月度虚假历史或迁移业务文件。
- 旧项目接手仍遵循 initialization.md：阅读历史和当前业务，核对旧日志、备份及迁移，合并规则和 docs 索引、填充项目基线与 IMPORT-REPORT，记录真实变更、实际验证和待办。骨架创建不等于项目已完成接管。已有 V4.4 规则内容不自动改写，AI 需核对后合并 V4.5 入口。
- 新项目也要用真实需求填充，不把模板占位符标为完成。

## 只读健康检查

```bash
python scripts/project_assistant.py --project "D:/Projects/MyProject" doctor
python scripts/project_assistant.py --project "D:/Projects/MyProject" detect
# 在取得用户同意后扫描共享记忆及正式文档中的常见凭证模式
python scripts/project_assistant.py --project "D:/Projects/MyProject" doctor --scan-secrets
```

doctor 检查核心文件存在非空、必要目录、存储策略、合法新格式日志 ID 的主日志/月度一致性、结构化任务表、正式资料和存储的普通文件数量与逻辑大小。检测旧根日志和候选工具规则。未识别任务/日志不代表没有历史；目录部分统计或不可读、多格式复杂文档、缺少源码语义核对时须人工复核，不给虚假健康分数。结果 JSON：退出 0 未检测结构错误或疑似凭证（仍可能有警告），1 有结构错误/凭证提示，2 命令或路径问题。

--scan-secrets 是用户授权的本地有限启发式扫描，仅匹配 .ai-memory/ 和 docs/ 下部分 Markdown、文本、JSON、YAML 中常见凭证模式；不扫描业务源码、账号聊天、环境私钥文件或上传内容。报告只含路径、行号、匹配类别，不打印匹配值。有误报和漏报；安全事件应私下核验、撤销和轮换凭证并按授权修复，不把秘密复制到交接。每个目录最多 10,000 个条目，文本单文件 2 MiB，日志最多 120 份；凭证扫描最多 500 个文件、32 MiB 和 300 个匹配提示。超出、链接和跳过项标识为部分统计，不证明安全或业务验收。

detect 只检查少量已知项目级规则候选路径，不读取实际配置、安装工具或宣称原生加载。未列出的 AI 工具仍可手动读取共享规则和记忆；实际客户端接入按 adapters.md 验证。

## 本地可视化快照

```bash
python scripts/project_assistant.py --project "D:/Projects/MyProject" dashboard
# 经用户允许，额外包含任务与日志标题
python scripts/project_assistant.py --project "D:/Projects/MyProject" dashboard --include-titles
```

返回生成 HTML 的项目相对路径，浏览器本地打开。面板包含已识别任务、状态筛选、健康检查、日志时间、docs/记忆文件统计、存储软上限、备份清单和工具入口候选。默认不嵌入任务标题、日志正文或项目名称；路径和任务 ID 等元数据本身也可能敏感。标题模式仅去除常见凭证模式的标题，不保证保密；不要对外分享真实项目快照。HTML 自包含、无外部脚本、字体或网络请求，数据转义；不是在线管理系统。无需开放端口，不执行清理、修复或恢复。每次生成新的 `AI临时目录文件/preview/project-memory-dashboard-.../` 受管预览，含有效 manifest，可按旧规则清理，不在共享记忆中累计 HTML。重新运行生成最新数据。

## 备份清单与恢复计划

```bash
python scripts/project_assistant.py --project "D:/Projects/MyProject" backups
python scripts/project_assistant.py --project "D:/Projects/MyProject" restore-plan --set "AI更新备份/normal/TASK-001" --map "src/orders.py=src/orders.py"
```

backups 核对受管单元的库存列表是否和实际文件一致，未知单元标待核对；显示恢复说明存在性，不表示历史备份真实或可恢复。restore-plan 仅在清单符合时对明确指定的源到目标映射（可重复 --map）计算 SHA-256，并列出目标需新建、内容相同或覆盖待审核。源是备份单元内相对路径；目标是项目相对路径，拒绝凭证、链接、Git、存储区或共享记忆；每个指纹文件上限 64 MiB。映射必须人工核验，禁止猜测原文件路径；无实际恢复命令，也不自动执行数据库或回滚。实际覆盖需用户单独明确授权，先核对任务依赖并保留当前恢复点，按 storage.md 手动进行，保存真实恢复日志。备份清理仍使用 manage_storage.py 先预览。

V4.6 兼容：初始化增加缺失的摘要模板、context-v46.md 和 coordination-v46.md；旧规则保留并人工合并。doctor 和 dashboard 额外展示摘要封签是否匹配、活动/超期认领数量（不展示执行者、范围或正文）。这不是实时协作管理服务或强制并发锁。
