# AI Project Memory Manager

**简体中文** | [English](README.en.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE) [![Version](https://img.shields.io/badge/Version-4.6-brightgreen.svg)](CHANGELOG.md)

**AI 项目共享记忆管理助手**

跨 AI 工具、跨账号、跨模型的通用项目记忆、开发日志、正式项目文档、任务交接与备份管理 Skill。

> **让记忆跟着项目走，而不是跟着某个 AI 工具或账号走。**
>
> 当前版本：**V4.6** ｜ Git：可选 ｜ 默认本地文件存储 ｜ 支持开发、设计、办公等项目

[下载 V4.6 完整安装包](releases/ai-project-memory-v4.6.zip) · [快速开始](docs/QUICKSTART.md) · [查看 Skill 源码](skill/ai-project-memory/) · [版本更新记录](CHANGELOG.md)

---

## V4.6 新增：长期记忆治理与多 AI 协作

| 优化 | 实际功能 |
| --- | --- |
| 四层上下文 | L0 完整规则、L1 热记忆、L2 模块/正式文档、L3 历史；按任务取证，不默认读取全量历史 |
| 上下文预算 | 默认 16,384 UTF-8 字节，可调 4,096–65,536；路径、行号、跳过及省略提示；Token 仅粗估 |
| 摘要来源校验 | 记录已核对来源 SHA-256；摘要或声明来源变化即停用旧摘要，原始历史不删除 |
| 多 AI 认领 | 同一任务、父子路径/重叠范围互斥；互不重叠任务可并行 |
| 续约与释放 | 超期仅提醒，不自动抢占；释放保留历史；并发认领用项目短锁 |
| 公共记忆冲突保护 | 对 STATUS/TASKS/HANDOVER/DIGEST 使用原文件指纹及审核草稿比较发布，拒绝覆盖中途修改 |
| 可视化与兼容 | doctor/离线控制台显示摘要封签、活动/超期认领；保留 V4.5 全部能力、无 Git 和无 Python 工作流 |

```bash
python scripts/memory_context.py --project "D:/Project" context --task TASK-001 --query "订单 审批" --budget-bytes 16384
python scripts/memory_context.py --project "D:/Project" digest-status
python scripts/memory_coordination.py --project "D:/Project" list
python scripts/memory_coordination.py --project "D:/Project" claim --task TASK-001 --actor Codex-A --scope src/orders
```

认领默认预览，确认实际范围后加 --apply。使用同一真实项目目录和可靠文件系统，全部编辑者遵守合作式规则；不同本地副本、同步盘或未遵循约定的写入者不保证互斥。禁止把上下文预算当作跳过必要规则的理由；真实 Token 数由对应模型计算。正式日志依旧由单写者按原规则双写。
[分层上下文与摘要封签](skill/ai-project-memory/references/context-v46.md) · [多 AI 协作与指纹发布](skill/ai-project-memory/references/coordination-v46.md) · [本地可复现演示](examples/context_demo.py)

## V4.5 新增：项目记忆控制台与一键辅助

保留 V4.4 的全部工作流，新增可选 Python 3.8+ 标准库工具，核心 Skill 无 Python、无 Git 时仍可使用。

| 功能 | 实际作用 |
| --- | --- |
| 一键初始化 / 增量升级 | 默认预览；授权 --apply 后只创建缺失骨架，不覆盖旧日志、规则、任务、docs 或业务文件 |
| 项目健康检查 | 检查核心文件、日志一致性、存储策略、结构化任务及正式资料统计 |
| 私密信息审查 | 授权后启用有限启发式凭证扫描；只输出路径、行号、规则，不输出值 |
| 可视化管理面板 | 生成离线 HTML 快照：任务筛选、健康提示、日志、资料统计、空间占用、备份、工具入口 |
| 工具候选识别 | 识别项目内常见规则入口，不安装、不改配置，不把候选标成实机通过 |
| 备份恢复预览 | 核验单元清单及显式源/目标 SHA-256；不执行实际恢复，不自动删除 |

[下载打开演示面板（虚构项目）](https://github.com/AI888995/ai-project-memory/raw/refs/heads/main/examples/dashboard-preview.html) · [运行演示](examples/dashboard_demo.py) · [完整命令与执行边界](skill/ai-project-memory/references/workspace-v45.md)

在解压后的 Skill 安装目录运行：
```bash
python scripts/project_assistant.py --project "D:/Projects/MyProject" init
python scripts/project_assistant.py --project "D:/Projects/MyProject" init --apply
python scripts/project_assistant.py --project "D:/Projects/MyProject" doctor
python scripts/project_assistant.py --project "D:/Projects/MyProject" dashboard
```

首次初始化只用于安全创建缺失骨架。旧项目历史与文档仍须由 AI 阅读核验、按原规范迁移和填充；无自动覆盖或伪造历史。面板输出位于根目录 `AI临时目录文件/preview/` 下的独立受管单元；默认仅显示元数据，标题模式需明确选择，项目快照不要外传。它不是联网服务或实时监控。请以真实客户端验证及业务验收为准。

## V4.4 公开发布与使用体验（保留）

- MIT 开源许可证、英文首页、双语快速开始和公开贡献指南，方便更多用户阅读、安装与参与。
- ZIP 手动安装保留；新增第三方 Skills CLI 的精确技能目录入口。
- 新增真实 CLI 的无 Git 交接示例、可复现打包与内容校验；提供 Windows / Linux 自动测试及正式 Release 发布工作流。
- 不改变原有共享记忆结构、已有项目接入流程、任务生命周期与存储保护策略。旧版本完整保留。

![实际 CLI 测试的交接演示](examples/handoff-demo.gif)

本演示使用模拟执行者 A/B 在独立临时项目中真实运行脚本，并非两个真实 AI 客户端的实机录屏。
[亲自运行演示](examples/README.md) · [实际输出](examples/demo-output.txt) · [工具兼容性与实测清单](docs/COMPATIBILITY.md)

## V4.3 核心工作流（V4.5 延续）

参考跨工具长期记忆、自动触发与规格变更管理项目的公开思路（[ai-memory](https://github.com/akitaonrails/ai-memory)、[AgentMemory](https://github.com/rohitg00/agentmemory)、[OpenSpec](https://github.com/Fission-AI/OpenSpec)）。实现保持本项目独立的 Markdown 规则、可选标准库脚本和无 Git 工作模式。

| 能力 | V4.3 的实现 |
| --- | --- |
| 任务开始自动恢复 | 持续项目规则；可选 resume 读取入口与各任务最近检查点 |
| 关键节点自动保存 | 工作规则要求实际阶段立即落盘；checkpoint 记录摘要、下一步和显式文件 SHA-256 |
| 跨工具交接验证 | verify 核对文件变化；accept 只为最新且跟踪状态匹配的交接追加文件核验回执 |
| 文档一致性核验 | start 检查点建立源码/文档映射，docs-check 检测变化、缺失或漏同步待复核项 |
| 历史检索 | search 在共享记忆与正式文档 Markdown 中检索路径和行号 |
| 长期记忆整理 | review 提供重复摘要与已标记完成的任务候选，MEMORY-DIGEST.md 记录有来源的摘要；保留历史 |
| 工具适配 | Codex / Claude Code 可选 SessionStart、UserPromptSubmit Hook 提示样例；其他工具走同一规则 |
| 存储和权限 | 无 Git、数据库或 API 强制依赖；继续保护 docs、共享记忆和受管备份 |

脚本不自行采集聊天、执行数据库脚本、删除记忆或判定真实测试完成。Hook 不自动生成真实摘要，阶段记录由 AI 根据实际工作填写。开启原生 Hook 需产品实际支持、用户授权以及实机验证。完整流程见 [V4.3 工作流与本地工具](skill/ai-project-memory/references/workflow-v43.md)。

## 一、这个 Skill 解决什么问题？

在日常开发和办公过程中，我们可能会交替使用 Codex、Claude Code、Cursor、Google Antigravity、DeepSeek Harness、TRAE、WorkBuddy、千问办公、Qoder、豆包办公、ZCode 等多种 AI 工具。

当一个工具的额度用完、更换账号、切换模型、开启新对话，或者把项目交给另一位同事时，新的 AI 往往不知道：

- 项目是做什么的，目前已经开发到哪一步。
- 用户之前提出了哪些需求，有哪些明确的偏好和禁止事项。
- 之前修改了哪些文件、解决了哪些问题、为什么要这样修改。
- 哪些任务已经完成，哪些还没完成，哪些功能尚未验证。
- 下一步应该做什么，是否存在已知风险或需要回滚的修改。

重复描述这些信息不仅浪费时间，还可能导致重复开发、覆盖已有成果、遗漏需求，甚至把之前修好的问题重新引入。

本 Skill 将这些重要上下文整理成项目目录中的 Markdown 文件和规则，让不同 AI 在获得同一项目的文件访问权限后，可以读取、核对、更新同一份项目记忆。

| 常见问题 | 本 Skill 的处理方式 |
| --- | --- |
| 已有项目资料和日志分散、AI 对现状不熟悉 | 先盘点并核验，继承历史和活动任务，再建立记忆基线与正式文档索引 |
| 项目模块、API、数据库文档长期不更新 | 根目录 docs 作为正式资料入口，按实际变更同步受影响文档 |
| AI 工具或账号切换后丢失上下文 | 从项目目录恢复共享记忆和最新交接 |
| 长对话被截断、任务意外中止 | 在任务开始及关键节点提前保存进度 |
| 不知道之前改了什么 | 集中管理 CHANGELOG，并按月归档 |
| 不同 AI 对项目理解不一致 | 共用项目规则、需求、当前状态和决策 |
| 项目没有使用 Git | 通过实际文件、日志和必要备份管理 |
| 临时文件到处散落 | 根目录设独立的 AI 临时目录 |
| 每次修改都备份，磁盘越来越满 | 按风险备份，限制重复、数量、期限及容量 |

**本 Skill 不是聊天记录同步软件，也不是某一家 AI 的专属记忆插件。** 它维护的是项目级、可供其他 AI 阅读的工作上下文；未保存到项目中的聊天内容无法保证恢复。

## 二、它是怎么工作的？

```mermaid
flowchart TD
    A["打开同一个项目目录"] --> B["当前 AI 读取项目规则"]
    B --> C["恢复 .ai-memory 共享记忆"]
    C --> D["核对实际文件、任务与 docs 正式文档"]
    D --> E["按用户要求继续工作"]
    E --> F["关键节点保存进度与决策"]
    F --> G["更新状态、交接、CHANGELOG 和受影响 docs"]
    G --> H["切换工具、账号、模型或同事"]
    H --> A
    E -. "可丢弃中间产物" .-> T["AI临时目录文件"]
    E -. "有必要时备份" .-> R["AI更新备份"]
```

例如：

1. 使用 Codex 完成某个功能的一部分，保存任务编号、已修改文件、测试情况及待办。
2. Codex 额度用完，改用 Claude Code 或其他 AI 工具，并打开同一项目。
3. 新工具读取 `.ai-memory/`，核对实际代码和之前的交接记录。
4. 沿用原任务编号继续工作，而不是重新从零开发。
5. 完成后更新共享记忆，后续任何能访问该项目的 AI 都可以再次接手。

不必为不同品牌的 AI 分别维护一份项目记忆，也不需要把整个历史对话复制给新工具。

## 三、下载与快速开始

### 1. 获取完整 Skill

- **[下载 ai-project-memory-v4.6.zip](releases/ai-project-memory-v4.6.zip)**
- [查看 SKILL.md](skill/ai-project-memory/SKILL.md)
- [查看安装包内使用说明](skill/ai-project-memory/README.md)

安装包保存在仓库的 [`releases/` 目录](releases/)，也可以通过 [ZIP 文件页面](releases/ai-project-memory-v4.6.zip) 下载原始文件。

解压后保留完整的 `ai-project-memory/` 文件夹，不要只提取 `SKILL.md`：

```text
ai-project-memory/
├── SKILL.md       # 核心技能指令
├── README.md      # 技能使用说明
├── references/    # 初始化、生命周期、日志、维护等详细规范
├── assets/        # 项目规则、记忆、日志与存储管理模板
└── scripts/       # 可选的记忆检查和存储管理脚本
```

### 2. 安装到 AI 工具

**可选 Skills CLI 安装（需要 Node.js/npm 和网络）**

```bash
npx skills add https://github.com/AI888995/ai-project-memory/tree/main/skill/ai-project-memory --list
npx skills add https://github.com/AI888995/ai-project-memory/tree/main/skill/ai-project-memory --skill ai-project-memory
```

按第三方 [Skills CLI](https://github.com/vercel-labs/skills) 提示选择实际工具和安装范围；首次运行先核对来源和权限。当前未验证具体客户端的 CLI 安装结果或第三方目录收录。无需 Node.js 的用户使用 ZIP 即可。

**手动安装（通用备选）**

如果工具支持导入本地 Skill，选择完整技能文件夹或按照该工具要求导入 ZIP；如果工具支持项目级 Skills，也可将完整技能目录放入其支持的位置。

如果工具不支持原生 Skill，可直接让它读取完整包中的 `SKILL.md`、相关 `references/` 以及项目规则文件，按同一规范工作。

> Skill 安装目录与项目记忆目录是两个不同的位置。安装包只提供流程、规范、模板和脚本；每个项目的实际记忆仍然保存在该项目自己的根目录下。

### 2.1 按 AI 工具复制安装提示词

先在对应工具中打开需要管理的真实项目，再复制对应提示词发送给 AI。提示词使用固定的 V4.6 来源。也可以先下载 [V4.6 安装包](https://github.com/AI888995/ai-project-memory/raw/v4.6/releases/ai-project-memory-v4.6.zip)，解压后把完整目录的实际路径告诉 AI。

以下优先采用项目级安装。目录内须保留 `SKILL.md`、`references/`、`assets/`、`scripts/`，并保留包内其他文件。安装后还要确认当前工具能加载技能。无法访问网络或本地文件时，先按界面提示导入完整包。云端会话须能访问同一份项目文件。

#### Codex

[工具说明](https://learn.chatgpt.com/docs/build-skills) · 项目级目录 `.agents/skills/ai-project-memory/`

```text
请在当前项目为 Codex 安装 ai-project-memory V4.6。
从 https://github.com/AI888995/ai-project-memory/tree/v4.6/skill/ai-project-memory 获取完整技能目录，或使用我提供的完整 ZIP。
安装到 .agents/skills/ai-project-memory/，保留所有配套文件。
如已有同名技能，先比较版本与内容，保留现有内容并报告冲突。合并必要的项目规则，保留原有约束。
优先检查项目级技能是否可发现，并在技能列表中验证。
安装后报告实际路径、加载验证结果和使用方法。无法访问源文件或无法验证时说明原因，提供手动步骤。暂不修改业务文件。
```

#### Claude Code

[工具说明](https://code.claude.com/docs/en/skills) · 项目级目录 `.claude/skills/ai-project-memory/`

```text
请在当前项目为 Claude Code 安装 ai-project-memory V4.6。
从 https://github.com/AI888995/ai-project-memory/tree/v4.6/skill/ai-project-memory 获取完整技能目录，或使用我提供的完整 ZIP。
安装到 .claude/skills/ai-project-memory/，保留所有配套文件。
如已有同名技能，先比较版本与内容，保留现有内容并报告冲突。合并必要的项目规则，保留原有约束。
检查 CLAUDE.md，按需合并对 AGENTS.md 和共享记忆的简短引用。验证可用时可输入 /ai-project-memory。
安装后报告实际路径、加载验证结果和使用方法。无法访问源文件或无法验证时说明原因，提供手动步骤。暂不修改业务文件。
```

#### Cursor

[工具说明](https://cursor.com/blog/typescript-sdk) · 项目级目录 `.cursor/skills/ai-project-memory/`

```text
请在当前项目为 Cursor 安装 ai-project-memory V4.6。
从 https://github.com/AI888995/ai-project-memory/tree/v4.6/skill/ai-project-memory 获取完整技能目录，或使用我提供的完整 ZIP。
安装到 .cursor/skills/ai-project-memory/，保留所有配套文件。
如已有同名技能，先比较版本与内容，保留现有内容并报告冲突。合并必要的项目规则，保留原有约束。
检查项目现有 Rules，按需合并共享记忆规则。验证技能列表或输入技能名称调用。
安装后报告实际路径、加载验证结果和使用方法。无法访问源文件或无法验证时说明原因，提供手动步骤。暂不修改业务文件。
```

#### Google Antigravity

[工具说明](https://antigravity.google/docs/skills/) · 项目级目录 `.agents/skills/ai-project-memory/`

```text
请在当前项目为 Google Antigravity 安装 ai-project-memory V4.6。
从 https://github.com/AI888995/ai-project-memory/tree/v4.6/skill/ai-project-memory 获取完整技能目录，或使用我提供的完整 ZIP。
安装到 .agents/skills/ai-project-memory/，保留所有配套文件。
如已有同名技能，先比较版本与内容，保留现有内容并报告冲突。合并必要的项目规则，保留原有约束。
检查当前工作区技能是否可见，云端会话需确认该目录在实际运行的工作区内。
安装后报告实际路径、加载验证结果和使用方法。无法访问源文件或无法验证时说明原因，提供手动步骤。暂不修改业务文件。
```

#### DeepSeek Harness

[工具说明](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/skills.md) · 项目级目录 `.dsh/skills/ai-project-memory/`

```text
请在当前项目为 DeepSeek Harness 安装 ai-project-memory V4.6。
从 https://github.com/AI888995/ai-project-memory/tree/v4.6/skill/ai-project-memory 获取完整技能目录，或使用我提供的完整 ZIP。
安装到 .dsh/skills/ai-project-memory/，保留所有配套文件。
如已有同名技能，先比较版本与内容，保留现有内容并报告冲突。合并必要的项目规则，保留原有约束。
检查当前组合是否已启用技能注册与文件系统提供器。未启用时说明所需操作，不擅自修改全局配置。
安装后报告实际路径、加载验证结果和使用方法。无法访问源文件或无法验证时说明原因，提供手动步骤。暂不修改业务文件。
```

#### Qoder IDE / CLI

[工具说明](https://docs.qoder.com/cli/Skills) · 项目级目录 `.qoder/skills/ai-project-memory/`

```text
请在当前项目为 Qoder IDE / CLI 安装 ai-project-memory V4.6。
从 https://github.com/AI888995/ai-project-memory/tree/v4.6/skill/ai-project-memory 获取完整技能目录，或使用我提供的完整 ZIP。
安装到 .qoder/skills/ai-project-memory/，保留所有配套文件。
如已有同名技能，先比较版本与内容，保留现有内容并报告冲突。合并必要的项目规则，保留原有约束。
检查项目级技能列表，可在对话中输入 / 查找技能。
安装后报告实际路径、加载验证结果和使用方法。无法访问源文件或无法验证时说明原因，提供手动步骤。暂不修改业务文件。
```

#### ZCode

[工具说明](https://zcode.z.ai/cn/docs/skill) · 项目级目录 `.zcode/skills/ai-project-memory/`

```text
请在当前项目为 ZCode 安装 ai-project-memory V4.6。
从 https://github.com/AI888995/ai-project-memory/tree/v4.6/skill/ai-project-memory 获取完整技能目录，或使用我提供的完整 ZIP。
安装到 .zcode/skills/ai-project-memory/，保留所有配套文件。
如已有同名技能，先比较版本与内容，保留现有内容并报告冲突。合并必要的项目规则，保留原有约束。
检查设置中的技能列表，必要时刷新并启用。可用 $ 选择技能。
安装后报告实际路径、加载验证结果和使用方法。无法访问源文件或无法验证时说明原因，提供手动步骤。暂不修改业务文件。
```

#### TRAE

[工具说明](https://www.trae.ai/blog/trae_tutorial_0115)

```text
请帮我在 TRAE 安装并使用 ai-project-memory V4.6。
安装包 https://github.com/AI888995/ai-project-memory/raw/v4.6/releases/ai-project-memory-v4.6.zip
在设置中的 Rules & Skills / Skills 检查当前版本的导入入口。导入时核对完整目录和配套文件。若界面只能导入 SKILL.md，请保留完整包在可访问的位置并说明如何引用。
保留完整的 references、assets、scripts 和 SKILL.md。已有同名技能时先核对，不覆盖。
请报告是否实际导入、是否可用以及项目文件访问权限。需要我操作界面时给出具体步骤。暂不修改业务文件。
```

#### WorkBuddy

[工具说明](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)

```text
请帮我在 WorkBuddy 安装并使用 ai-project-memory V4.6。
安装包 https://github.com/AI888995/ai-project-memory/raw/v4.6/releases/ai-project-memory-v4.6.zip
请说明如何在「技能 → 添加技能 → 上传技能」导入此 ZIP，并在当前会话启用。若你有权限操作该界面，可按授权协助导入。对话搜索安装仅适用于市场技能。
保留完整的 references、assets、scripts 和 SKILL.md。已有同名技能时先核对，不覆盖。
请报告是否实际导入、是否可用以及项目文件访问权限。需要我操作界面时给出具体步骤。暂不修改业务文件。
```

#### 千问办公（QwenWork）

[工具说明](https://www.alibabacloud.com/help/zh/qwenwork/skills)

```text
请帮我在 千问办公（QwenWork） 安装并使用 ai-project-memory V4.6。
安装包 https://github.com/AI888995/ai-project-memory/raw/v4.6/releases/ai-project-memory-v4.6.zip
请检查当前版本的 Skills 安装入口，优先使用工作空间支持的方式。需要上传或全局安装时先说明范围，等我确认全局变更。核对完整配套文件和已启用状态。
保留完整的 references、assets、scripts 和 SKILL.md。已有同名技能时先核对，不覆盖。
请报告是否实际导入、是否可用以及项目文件访问权限。需要我操作界面时给出具体步骤。暂不修改业务文件。
```

#### 豆包办公 / 豆包工作

```text
请帮我在 豆包办公 / 豆包工作 安装并使用 ai-project-memory V4.6。
安装包 https://github.com/AI888995/ai-project-memory/raw/v4.6/releases/ai-project-memory-v4.6.zip
请先检查当前版本是否支持导入本地技能及访问项目目录。支持时按实际入口导入完整包并核验。不支持时告诉我如何解压并授权你读取 SKILL.md、references 和项目规则，按文档手动使用。
保留完整的 references、assets、scripts 和 SKILL.md。已有同名技能时先核对，不覆盖。
请报告是否实际导入、是否可用以及项目文件访问权限。需要我操作界面时给出具体步骤。暂不修改业务文件。
```

#### QoderWork

```text
请帮我在 QoderWork 安装并使用 ai-project-memory V4.6。
安装包 https://github.com/AI888995/ai-project-memory/raw/v4.6/releases/ai-project-memory-v4.6.zip
请检查当前版本是否支持本地技能导入和项目目录访问。支持时按实际入口导入完整包并核验。
无法原生导入时，请说明如何解压并让你读取 SKILL.md 和相关 references。
已有同名技能时先核对，不覆盖。请报告实际可用方式、文件路径和验证结果。
需要我操作界面时给出具体步骤。暂不修改业务文件。
```

#### 其他工具或无法原生安装时

```text
请检查当前工具能否使用本地 Agent Skills。
从 https://github.com/AI888995/ai-project-memory/tree/v4.6/skill/ai-project-memory 获取完整技能目录，或读取我提供的 V4.6 ZIP 解压目录。
支持项目级安装时，使用当前工具实际支持的目录并保留所有配套文件。
无法原生安装时，请读取 SKILL.md 和相关 references，并在现有项目规则中合并简短的读取指引。
报告实际可用方式和限制，不覆盖已有规则，不修改业务文件。
```

安装与使用分两步。安装完成后，可发送下方“第一次使用”提示词初始化新项目。已有项目请使用“已有项目首次接入 / 从旧版升级”的提示词。切换工具时打开同一项目，再发送恢复提示词。项目记忆保存在项目的 `.ai-memory/` 中，工具必须有相应的读写权限。

### 3. 第一次使用：初始化项目

打开你希望管理的真实项目目录，确保 AI 有相应的读写权限，然后发送以下指令：

```text
使用 ai-project-memory 技能，初始化当前项目的共享记忆。

先核对项目根目录、现有文件、需求文档、项目规则和历史修改记录，
再根据实际项目情况建立 .ai-memory 及根目录下的
“AI临时目录文件”、“AI更新备份”和 docs 正式文档目录。

如果已有 CHANGELOG.md 或 CHANGELOG 文件夹，请按技能规范
备份、核对并安全迁移到 .ai-memory 下，保留已有历史记录。

继承已有任务、项目规则及模块/API/数据库等文档，记录已核验范围和待补事项。
不强制使用 Git，不修改业务功能，不擅自安装依赖、提交、执行数据库脚本或部署。
完成后告诉我创建了哪些文件、保存了哪些记忆、哪些内容尚未核实，
以及其他 AI 如何接手这个项目。
```

对于已经维护过共享记忆的项目，再次初始化应保留原有内容、合并规则和补充缺失项，不应该重建或覆盖已有历史。

### 已有项目首次接入 / 从旧版升级（重要）

本 Skill 不仅适合新项目。已有项目可能已维护多年，包含历史修改日志、各工具项目规则、需求、架构、API、模块说明、数据库脚本、测试和部署文件，不能以空模板覆盖这些资产。V4.5 延续以下接管顺序：

| 阶段 | 实际处理 |
| --- | --- |
| 1. 项目盘点 | 识别已有文档、日志、规则、源码及成果入口、任务和交接；记录实际读取范围 |
| 2. 当前状态核验 | 根据需求、实际功能、源码/成果及验证证据区分已实现、开发中、待核验、未完成 |
| 3. 继承历史 | 备份并核对已有日志，迁移至 .ai-memory 下；保留原日期、正文、编码及历史任务，冲突不覆盖 |
| 4. 梳理正式文档 | 建立 docs 索引并按模块补全说明、API、数据库等资料；已有权威文档原位引用 |
| 5. 建立共享记忆 | 继承原任务编号、规则、决策和交接，保存已确认基线，不重置已有记忆 |
| 6. 验证接管 | 检查日志、路径、文档、持续规则入口及实际文件；列出待确认、未读和待补文档 |

每次已有项目接入或旧版升级，在 `.ai-memory/IMPORT-REPORT.md` 记录来源、范围、继承/迁移映射、核验结果、冲突及待补计划。大型项目可以先建立索引和关键模块基线，再分阶段完善，不要求一次读完所有历史。

已有 V4.1 或早期版本的项目，更新完整 Skill 包后使用下面的提示词即可。已有项目记忆、历史日志、任务和备份策略均保留：

```text
使用 ai-project-memory V4.6 接管或升级当前已有项目。

先盘点项目现有代码/成果、需求文档、各模块功能说明、API、
数据库脚本、CHANGELOG、项目规则、旧 AI 记忆及未完成任务。
根据真实文件核对项目现状，区分已实现、待确认和未完成。

继承已有历史和活动任务，安全迁移日志、合并规则，
在 .ai-memory/IMPORT-REPORT.md 保存实际来源、范围、冲突和待补清单。
建立或合并根目录 docs，补全实际已核验的项目概述、模块、API、
数据库和其他适用正式资料；已有权威文件优先引用，不重复制造空模板。
保留已有业务文件及实际执行脚本的位置，不执行任何数据库脚本，
不擅自删除历史或修改业务功能，也不强制使用 Git。
完成后告诉我哪些已接管、当前已知状态、文档覆盖范围及下一步。
```

详细规则：[已有项目接入与升级](skill/ai-project-memory/references/initialization.md)。

### 4. 日常开发：直接提出需求

例如：

```text
使用 ai-project-memory 技能，先恢复当前项目记忆，
再修改项目的用户管理模块。

修改前记录我的需求和验收条件；重要节点保存进度。
完成后核对实际修改、验证结果、同步受影响的 docs、更新 CHANGELOG 和交接记录。
临时文件及必要备份按照项目存储策略管理。
```

### 5. 切换 AI 或账号：继续上次任务

在新的 AI 工具中打开同一个项目目录，发送：

```text
恢复当前项目的共享记忆。

读取项目规则、.ai-memory 的索引、当前状态、任务列表、
最新交接和相关 CHANGELOG、docs 正式文档，核对实际项目文件。

先告诉我当前做到了哪一步、哪些任务尚未完成、下一步要做什么。
沿用原任务编号，不重复开发，不覆盖已有成果。
```

如果希望新工具直接继续执行，可在最后追加“核对完成后，继续上次未完成的任务”。如果只想了解项目，则追加“仅恢复记忆，不修改业务文件”。

## 四、支持哪些 AI 工具？

本 Skill 采用开放式 Agent Skills 目录结构，不维护固定的工具白名单，也不要求所有工具必须支持同一种插件机制。

下表为 本版本内置适配文档所列的**候选接入方式**，实际安装入口、自动加载、文件访问和脚本执行能力需按使用中的产品版本确认。

| AI 工具 | 推荐检查的接入方式 |
| --- | --- |
| Codex | Skills 导入、项目级 `.agents/skills/ai-project-memory/`、项目规则 |
| Claude Code | `.claude/skills/ai-project-memory/`、CLAUDE.md 与共享项目规则 |
| Cursor | Skills 或项目 Rules |
| Google Antigravity | Skills / Rules |
| DeepSeek Harness | `.dsh/skills/ai-project-memory/`，需启用相应能力 |
| Qoder IDE / CLI | `.qoder/skills/ai-project-memory/` |
| WorkBuddy | 技能管理、添加或上传技能 |
| TRAE、千问办公、豆包办公、ZCode、QoderWork | 按实际版本选择技能导入、项目规则或手动读取 |
| 其他 AI 工具 | 只要能访问项目目录并读取规则，即可按权限采用手动或原生方式接入 |

适配能力分为四种：

1. **原生 Skill + 持续项目规则**：优先采用；工具支持且用户授权时可进一步接入 Hooks。
2. **原生 Skill + 手动唤起**：在需要初始化、恢复、保存或交接时主动调用。
3. **项目规则 + 手动读取**：不支持原生 Skill 也能使用统一记忆规范。
4. **只读或附件方式**：读取记忆后生成更新建议，由用户保存回原项目。

并非所有工具已经逐一实机验证。仅安装 Skill 也不能保证每轮会话自动触发；需要验证项目规则是否实际加载。云端 AI 若无法访问本地项目，必须先通过获授权的方式提供相同文件。

详细说明：[开放式工具适配规范](skill/ai-project-memory/references/adapters.md)。

## 五、项目初始化后的目录结构

项目的长期记忆、正式文档、临时文件、备份采用四个独立的目录，方便查找、迁移及清理。

```text
我的项目/
├── AGENTS.md                       # 推荐的持续项目规则入口
├── .ai-memory/                     # 共享记忆：长期保留
│   ├── README.md                   # 记忆索引与读取说明
│   ├── PROJECT.md                  # 项目背景、目标及范围
│   ├── STATUS.md                   # 当前真实状态
│   ├── TASKS.md                    # 任务列表与完成情况
│   ├── HANDOVER.md                 # 最新任务交接
│   ├── CHANGELOG.md                # 近期主日志及月度索引
│   ├── CHANGELOG/                  # 完整历史日志
│   │   ├── 2026-11.md
│   │   └── 2026-12.md
│   ├── MEMORY-DIGEST.md     # 有来源的精简记忆（按需）
│   ├── checkpoints/         # 真实阶段检查点（按需）
│   ├── receipts/            # 交接核验回执（按需）
│   ├── IMPORT-REPORT.md            # 已有项目接入/升级记录（按需）
│   ├── REQUIREMENTS.md             # 用户确认的需求与验收
│   ├── ARCHITECTURE.md             # 项目架构、接口及技术栈
│   ├── DESIGN.md                   # UI、交互及设计规范
│   ├── PREFERENCES.md              # 长期偏好与禁止事项
│   ├── DECISIONS.md                # 重要决策及原因
│   ├── ISSUES.md                   # 已知问题、风险与避坑
│   ├── ENVIRONMENT.md              # 脱敏的环境与运行说明
│   ├── sessions/                   # 任务阶段记录
│   ├── modules/                    # 各个模块的独立记忆
│   ├── policy/                     # 长期有效的项目工作规范
│   ├── references/                 # 必要的参考资料及索引
│   ├── archive/                    # 已结束任务及失效记忆
│   └── STORAGE-POLICY.json         # 存储与清理策略
├── docs/                           # 正式项目文档（长期保留）
│   ├── README.md                   # 文档索引和模块清单
│   ├── 项目概述.md
│   ├── API/                        # 接口规范及实际契约索引
│   ├── 各模块功能说明/             # 每个模块业务、流程、功能及权限
│   ├── 数据库脚本/                 # 结构说明、脚本索引、独立 SQL 资料
│   ├── 系统架构/
│   ├── 需求与设计/
│   ├── 部署与运维/
│   ├── 测试与验收/
│   └── 用户操作手册/               # 按需
├── AI临时目录文件/                 # 可丢弃的临时产物
│   ├── README.md
│   ├── tasks/
│   ├── debug/
│   ├── test/
│   ├── preview/
│   ├── cache/
│   └── exports/
├── AI更新备份/                     # 必要的修改前备份
│   ├── README.md
│   ├── normal/
│   ├── milestones/
│   └── protected/
└── 项目原有代码、素材、文档及正式成果...
```

上面展示的是较完整的示例结构，实际文件和子目录按需要创建；简单项目不必机械生成所有空模板。月份文件按实际日志及既有规则创建。

| 目录或文件 | 用途 | 清理原则 |
| --- | --- | --- |
| `.ai-memory/` | 项目长期记忆、规则、任务、历史日志 | 不纳入临时文件或备份清理 |
| `docs/` | 正式项目功能、API、数据库、架构及操作说明 | 长期保留，不参与容量清理 |
| `AI临时目录文件/` | 调试、测试、预览、缓存、可重新生成的临时导出 | 仅清理已明确可丢弃的受管单元 |
| `AI更新备份/` | 更新前基线、关键节点、用户指定保留的备份 | 根据风险和保留策略管理 |
| `AGENTS.md` | 持续项目规则及共享记忆入口 | 合并已有规则，不随意覆盖 |
| 项目正式文件 | 源代码、正式素材、文档和最终交付物 | 不纳入上述清理机制 |

这样即使用户需要释放大量磁盘空间，也可以直接找到两个独立存储目录，不必进入共享记忆目录混合清理。手工删除前仍应核对活动任务、正式成果和所需恢复点，避免误删。

> 注意：`.ai-memory` 以点开头，部分文件管理器或 IDE 可能隐藏它。复制项目或迁移电脑时，要确认这个目录也被完整复制。

更多说明：[目录结构与文件职责](skill/ai-project-memory/references/structure.md)。

### 正式项目文档 docs（V4.2 新增）

`.ai-memory/` 回答“之前为什么这样做、现在做到哪里、下一步如何接手”，而 `docs/` 回答“这个项目有哪些功能、业务如何运行、接口和数据库怎样使用”。两者分开维护、通过相对路径关联。

| 文档目录 | 应记录的资料 |
| --- | --- |
| `docs/项目概述.md` | 项目定位、业务范围、角色、功能总览 |
| `docs/各模块功能说明/` | 模块目的、功能清单、页面操作、业务流程、权限、接口及验收 |
| `docs/API/` | API 路径、方法、参数、响应、错误码、鉴权及契约来源 |
| `docs/数据库脚本/` | 数据库结构、表关系、迁移/初始化/升级脚本索引、执行顺序和回滚说明 |
| `docs/系统架构/` | 技术栈、模块关系、项目目录、数据流与外部集成 |
| `docs/需求与设计/` | 业务需求、设计规范、交互和验收标准 |
| `docs/部署与运维/` | 运行方式、部署说明、运维与故障排查（脱敏） |
| `docs/测试与验收/` | 测试用例、实际核验及验收方法 |
| `docs/用户操作手册/` | 按角色说明系统使用方式（按需） |

简单项目只建立适用分类；已有项目若使用其他成熟的目录结构，保留并在 docs/README.md 映射。实际由框架执行的数据库迁移文件、OpenAPI 等保留在权威原路径，仅索引，未经授权不迁移或执行。没有数据库/接口的设计或办公项目不虚构对应内容。

**持续维护要求：** 新增、调整或删除功能、页面交互、权限、接口、数据结构或部署步骤时，同步修改受影响的正式文档，核验后更新索引、CHANGELOG 和交接记录；没有文档影响的内部调整无需重复更新全部文档。若未完成文档更新，应明确记录待同步事项。

详见 [正式项目文档管理规范](skill/ai-project-memory/references/project-docs.md)。

## 六、CHANGELOG 开发日志管理

所有项目修改日志都集中在 `.ai-memory/` 下，而不是分散在各个 AI 工具的私有目录。

- `.ai-memory/CHANGELOG.md`：近期完整的修改记录及归档索引。
- `.ai-memory/CHANGELOG/YYYY-MM.md`：按月保存完整的历史修改日志。

同一正式事件使用唯一日志 ID，主日志与当月归档保持相同正文，最新记录置顶。已有日志格式和历史内容尽量原样保留，迁移需要先备份、核对和校验，不能把旧记录直接覆盖。

### 日志记录示例

以下是一个虚构的开发记录示例，用于展示格式，不代表本仓库真实发生的业务变更。

```markdown
## 2026-12-21 10:30:00 【优化】用户管理列表筛选功能

**日志 ID：** LOG-20261221-103000-a01
**任务编号：** TASK-20261221-100000-b01
**AI 工具：** Codex
**任务状态：** 待验证
**模块及版本：** 用户管理

### 背景 / 用户需求
用户希望将状态筛选与关键词搜索放到列表右侧，
保留原有权限控制和数据接口。

### 改动文件
- src/pages/users/List.vue：调整筛选区布局和搜索交互。
- src/styles/users.css：统一输入框与按钮样式。

### 修改内容
1. 调整列表筛选区域，不改变现有业务接口。
2. 统一筛选与搜索的布局和间距。

### 正式文档同步
已更新 docs/各模块功能说明/用户管理.md，浏览器验收待执行。

### 重要决策
保留原有查询逻辑，本次仅修改界面与交互。

### 验证
尚未执行浏览器验收；不能标记为验证通过。

### 部署 / 同步
未部署。

### 遗留问题 / 风险 / 待确认
需验证不同屏幕宽度及组合筛选行为。

### 下一步 / 交接
打开用户管理页面，执行筛选和权限回归验证。

### 关联记录
关联上述任务编号及其阶段记录。
```

可以记录新增、改造、优化、修复、复查、配置、测试、部署、回滚、交接、备份等不同操作类型。复杂任务记录问题原因、实施方案、实际结果、验证和后续任务；简单任务可适当精简，无实际修改的普通问答不强制写日志。

发生中断或双写失败时记录待补齐的日志 ID，恢复后核对再补写，避免重复记录。历史错误以追加更正为主，不随意篡改原始历史。

详见 [CHANGELOG 规范](skill/ai-project-memory/references/changelog.md) 和 [日志模板](skill/ai-project-memory/assets/templates/LOG-ENTRY.md)。

## 七、AI 临时文件与更新备份管理

### 7.1 临时目录：让项目根目录保持整洁

`AI临时目录文件/` 用于 AI 工作过程中生成的可丢弃文件，例如：

- 调试日志、临时测试数据、中间处理文件。
- HTML 界面预览、临时截图、可重新生成的导出文件。
- 缓存、实验性脚本和任务中间产物。

**正式交付文件、唯一原始素材、项目需求、长期证据不能只放在此目录。** 任务完成后应先保存正式成果，再标记临时单元可清理。

### 7.2 更新备份：有恢复价值才备份

`AI更新备份/` 分为三类：

| 类型 | 子目录 | 保留原则 |
| --- | --- | --- |
| 普通备份 | `normal/` | 根据关闭时间、数量、容量和回滚需要管理 |
| 重要里程碑 | `milestones/` | 不自动删除 |
| 用户指定保留 | `protected/` | 不自动删除 |

不是每次修改都需要备份。普通小改、简单文案调整、可重新生成的文件默认不备份；涉及重构、批量修改、重要文件覆盖、删除及迁移时，才根据风险备份实际涉及的必要文件。

同一个任务对同一个文件原则上只保留首次修改前的基线，除非后续重要阶段另有恢复价值。不默认复制整个项目，不重复备份内容相同的文件，也不把依赖库、构建产物、缓存和凭证整体打包进备份。

### 7.3 V4.5 默认存储策略（继承旧版）

| 管理项 | 默认建议 |
| --- | --- |
| 临时文件保留期 | 关闭且确认可丢弃满 7 天后可列入清理计划 |
| 临时目录容量 | 512 MiB 软上限 |
| 普通备份保留期 | 关闭且确认无需回滚满 14 天后可列入清理计划 |
| 普通备份数量 | 建议不超过 10 组，至少保留最新 3 组可识别普通备份 |
| 备份目录总容量 | 2048 MiB（2 GiB）软上限，包含受保护及未知文件 |
| 磁盘剩余空间提醒 | 低于 5120 MiB（5 GiB）时提出警告 |
| 默认清理模式 | 仅预览（preview），不直接删除 |

这些数值可在项目的 `.ai-memory/STORAGE-POLICY.json` 中调整。容量和数量是管理目标，不是强制删除命令；超限时优先列出符合条件的旧受管单元，即使未达到保留期限，也不能因此突破保护规则。

活动任务、待验收、待回滚、里程碑、用户保留文件、未知文件以及缺少有效清单的单元不得自动清理。无法安全降至目标容量时，应报告原因并由用户决定。

### 7.4 安全清理流程

1. 检查两个目录的占用、剩余磁盘空间、任务状态和存储清单。
2. 生成清理预览：列出候选路径、原因、大小、预计释放空间以及保留或跳过项。
3. 由用户确认本次清理范围；若已明确授权自动清理策略，则仍须符合相同的保护规则。
4. 执行前确认没有其他 AI 或进程同时写入，核对清单及实际文件。
5. 只删除符合条件的受管单元，并记录实际清理结果及恢复影响。

本 Skill 不自行启动后台定时任务，不默认删除文件，不把 `.ai-memory/` 纳入清理范围。清理脚本不自动认领用户文件或无清单的历史备份。

更多说明：[临时文件、更新备份与磁盘空间治理](skill/ai-project-memory/references/storage.md)。

## 八、常用指令

可以直接将下表右侧的指令发送给已经接入 Skill 或项目规则的 AI。

| 场景 | 指令示例 |
| --- | --- |
| 已有项目接管或旧版升级 | 先盘点核验已有项目，继承日志、任务、规则与文档，建立 docs 索引并补齐已核验模块。 |
| 正式功能说明核对 | 根据真实代码和资料检查 docs 模块说明、API 与数据库脚本索引，列出差异和待补项。 |
| 首次接入项目 | 使用 ai-project-memory 初始化当前项目共享记忆。 |
| 继续旧项目 | 恢复项目共享记忆，核对实际文件，继续上次任务。 |
| 只查看项目现状 | 仅恢复记忆，汇总项目进度和遗留问题，不修改业务文件。 |
| 工作到一半准备切换工具 | 保存当前任务进度，更新状态、日志和交接记录。 |
| 额度即将用完 | 立即保存已完成的修改、原始需求、未完成事项和下一步。 |
| 查询历史 | 查询用户管理模块的历史修改，列出日期、原因及涉及文件。 |
| 检查记忆 | 核对共享记忆、当前代码、主日志和月度日志是否一致。 |
| 安全迁移旧日志 | 检查现有 CHANGELOG，按规范备份并核验迁移到共享记忆目录。 |
| 检查磁盘占用 | 检查临时目录和更新备份，列出清理建议，暂不删除。 |
| 必要时建立恢复点 | 为本次高风险修改创建必要备份，记录恢复方法。 |
| 整理长期项目 | 整理失效需求和已完成任务，保留历史与关联记录。 |
| 接入新工具 | 按实际能力完成接入，验证能否读取并更新同一份共享记忆。 |

## 九、没有 Git 能使用吗？

**可以。Git 不是必需条件。**

| 管理方式 | 已使用 Git 的项目 | 没有 Git 的项目 |
| --- | --- | --- |
| 项目共享记忆 | 统一写入项目目录 | 统一写入项目目录 |
| 实际修改核对 | 可按授权辅助查看 Git 状态和差异 | 直接核对实际文件、内容、路径及必要校验值 |
| 备份恢复 | 结合已有可信恢复点，考虑未提交修改 | 按风险保存修改前基线 |
| 任务交接与日志 | Markdown 持久化 | Markdown 持久化 |

本 Skill 不会要求用户安装 Git，不会擅自初始化仓库、创建分支、提交、推送或部署。即便项目已使用 Git，也仍由用户决定版本管理与提交方式。

本地项目中的更新备份不是异地灾备。若需要防止硬盘损坏或整台电脑丢失，应另行制定项目备份方案。

## 十、可选的 Python 辅助脚本

核心 Skill 以规则和本地文件为基础，不强制安装 Python、数据库、额外依赖或调用 API。

如果已经安装 Python 3.8+，可在完整 Skill 安装目录运行以下脚本。请将示例路径替换为实际项目根目录，并保留路径引号（路径可能包含中文或空格）。

### 检查记忆完整性

```bash
python scripts/check_memory.py --project "D:/Projects/MyProject" --require-docs
```

检查核心记忆文件、docs/README.md 入口、带新 ID 的日志重复及主日志与月度归档一致性。旧版项目可不加 --require-docs，缺少 docs 仅提示升级；此检查不判断正式文档内容是否完整。脚本只读，退出码 0 表示没有检测到错误，1 表示存在错误，2 表示参数或路径错误；旧格式无 ID 日志需要人工核对。这不代表业务测试或安全扫描通过。

### 预览存储清理

```bash
python scripts/manage_storage.py --project "D:/Projects/MyProject"
```

默认为预览模式，检查存储政策和符合要求的受管文件单元。

### 确认后执行清理

仅在审核清理范围并获得明确授权、确认无并发写入后执行：

```bash
python scripts/manage_storage.py --project "D:/Projects/MyProject" --apply
```

脚本使用 Python 标准库，无需额外依赖。只处理符合策略且具有有效 `manifest.json` 的受管单元，不创建备份、不自动调度、不代写项目业务日志。实际清理记录仍需由 AI 按规范保存。

没有 Python 时可由具备文件操作能力的 AI 按相同规则手工核对和管理。

### V4.3 检查点、交接、检索和文档核验

在 Skill 安装目录运行命令，将示例路径、编号、文件及摘要换成真实值。可以由 AI 在任务生命周期自行调用，不要求用户每次手工输入。

```bash
python scripts/memory_workflow.py --project "D:/Project" resume
python scripts/memory_workflow.py --project "D:/Project" checkpoint --task TASK-001 --phase start --actor Codex --summary "准备修改订单" --next "核对接口" --map "src/orders.py=docs/API/orders.md"
python scripts/memory_workflow.py --project "D:/Project" search --query "订单"
python scripts/memory_workflow.py --project "D:/Project" review
```

接手者使用实际返回的检查点 ID 运行 verify（核验文件）、accept（对最新 handoff/paused 检查点追加回执）；使用起始检查点运行 docs-check（检查显式文件映射）。具体命令、结果含义、限制与 Hook 示例见 [工作流说明](skill/ai-project-memory/references/workflow-v43.md)。

## 十一、适用场景

- **软件开发**：网站、后台系统、小程序、自动化工具、脚本和应用。
- **设计项目**：原型、UI 规范、页面设计、素材制作、HTML 演示。
- **办公项目**：报告、方案、数据分析、文档整理和流程优化。
- **长期迭代项目**：多次会话、多个 AI、多个账号不断接力。
- **团队协作**：在不同成员之间传递项目任务、决策及验证记录。
- **普通本地文件夹**：即使没有 Git、代码仓库或数据库也能管理。

每个项目维护自己的 `.ai-memory/`，不把不同项目的上下文混到一起。

## 十二、重要注意事项与常见问题

### 换账号后是否一定能恢复所有上下文？

不能保证恢复原账号的完整聊天记录。只能恢复已经成功写入项目记忆的内容，所以需要在关键节点及时保存，而不是等额度用完才保存。

### 可以在两台电脑上继续同一个项目吗？

可以，前提是用户通过获准的方式同步同一项目及隐藏目录 `.ai-memory/`，并核对版本。此 Skill 自身不提供跨设备自动同步服务。

### 可以让多个 AI 同时读写共享记忆吗？

可以协作，但建议分配独立模块和任务。共享记忆文件需要单写者或所有写入者遵守同一可靠锁；没有可靠协调机制时应安排顺序写入。检测到冲突应停止覆盖，保留各方内容并核对。

### 之前的 CHANGELOG 或项目规则会不会被覆盖？

规范要求先盘点、备份、合并和验证。发现目标冲突时保留各方内容，历史原文不随意改写，旧位置仅在验证成功并获准后移除。

### 如何防止敏感信息泄露？

不将密码、Token、API Key、私钥以及敏感个人或生产数据写入项目记忆，也不自动上传企业资料。将项目同步到其他服务或提供给某个 AI 时，仍须遵守相关授权和数据保护要求。

### 安装后是否会自动执行？

取决于工具的 Skill、项目 Rules、Hooks 和文件权限。建议先用非敏感测试项目验证两个工具能读取、保存并复核同一任务和日志，再用于正式项目。未实测的能力不能标记为已验证。

### 可以删除两个独立存储目录吗？

长期记忆与它们分隔存放，但仍需保留活动任务依赖、必要恢复点和用户指定内容。建议先执行清理预览，不直接删除整个目录；缺失的专用目录可在下一次初始化时建立，但已删除的文件不一定能恢复。

## 十三、详细文档

| 文档 | 内容 |
| --- | --- |
| [SKILL.md](skill/ai-project-memory/SKILL.md) | 核心技能指令与执行边界 |
| [初始化与迁移](skill/ai-project-memory/references/initialization.md) | 新项目、旧项目和历史日志处理 |
| [正式项目文档](skill/ai-project-memory/references/project-docs.md) | 模块、API、数据库脚本、架构等正式文档的继承及同步 |
| [目录与数据职责](skill/ai-project-memory/references/structure.md) | 共享记忆的组织结构 |
| [任务生命周期与交接](skill/ai-project-memory/references/lifecycle.md) | 开始、过程保存、完成及暂停 |
| [CHANGELOG 规范](skill/ai-project-memory/references/changelog.md) | 日志格式、唯一 ID 和月度归档 |
| [维护、安全与冲突](skill/ai-project-memory/references/maintenance.md) | 无 Git、并行写入、保密及一致性 |
| [临时文件与备份管理](skill/ai-project-memory/references/storage.md) | 容量、保留期限、清理与保护 |
| [开放式工具适配](skill/ai-project-memory/references/adapters.md) | 各类工具候选接入方式与验证 |
| [模板目录](skill/ai-project-memory/assets/templates/) | 规则、日志、存储策略等模板 |
| [脚本目录](skill/ai-project-memory/scripts/) | 可选辅助检查和存储管理脚本 |

新增 V4.3 文档：[完整工作流](skill/ai-project-memory/references/workflow-v43.md)、[Hook 配置示例](skill/ai-project-memory/assets/hooks/session-context.example.json)、[可选脚本](skill/ai-project-memory/scripts/memory_workflow.py)、[自测](skill/ai-project-memory/tests/test_workflow.py)。在 Skill 目录可用 `python -m unittest discover -s tests -v` 执行测试；脚本测试不能替代真实 AI 客户端集成验证。

## 十四、版本与反馈

当前版本 **V4.6** 新增分层上下文检索、摘要来源校验、任务/路径认领、公共记忆比较发布和协作状态提示。保留 V4.5 的项目管理工具、离线仪表盘、只读检查及安全恢复预览及 V4.4 的双语发布与可验证打包。继承 V4.3 检查点、交接验证、文档映射检查、历史检索与摘要整理，V4.2 已有项目接管、docs 正式文档及 V4.1 存储治理。

旧版安装包：[V4.5](releases/ai-project-memory-v4.5.zip) · [V4.4](releases/ai-project-memory-v4.4.zip) · [V4.3](releases/ai-project-memory-v4.3.zip) · [V4.2](releases/ai-project-memory-v4.2.zip) · [V4.1](releases/ai-project-memory-v4.1.zip)。

[GitHub Releases](https://github.com/AI888995/ai-project-memory/releases) · [参与贡献](CONTRIBUTING.md) · [项目发布与推广指引](docs/PUBLISHING.md) · [MIT 许可证](LICENSE)


完整变化见 [版本更新记录](CHANGELOG.md)。

本项目使用开放式 [Agent Skills 规范](https://agentskills.io/specification) 的目录结构。不同工具的实际接入方式仍需验证。

如果有新的工具接入方式、使用问题或功能建议，欢迎通过本仓库的 [Issues](https://github.com/AI888995/ai-project-memory/issues) 反馈；描述问题时请注意脱敏。

---

**核心原则：统一记忆、真实记录、及时保存、安全交接、按需备份。**
