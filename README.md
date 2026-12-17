# AI Project Memory Manager

跨 AI 工具、跨账号、跨模型的项目共享记忆与开发日志管理 Skill。

> 当前版本：**V4.1**  
> 目标：让项目记忆跟随项目目录，而不是跟随某个 AI 工具或账号。

## 下载与使用

- 完整安装包：[releases/ai-project-memory-v4.1.zip](releases/ai-project-memory-v4.1.zip)
- Skill 主说明：[skill/ai-project-memory/SKILL.md](skill/ai-project-memory/SKILL.md)
- Skill 使用说明：[skill/ai-project-memory/README.md](skill/ai-project-memory/README.md)

下载 ZIP 后解压，保留完整 `ai-project-memory/` 文件夹（包括 `SKILL.md`、`references/`、`assets/` 和 `scripts/`），再按所用 AI 工具支持的方式安装。

## 核心设计

- 开放式适配：不绑定固定 AI 工具名单；根据工具实际支持的 Skills、Rules、Hooks 和文件读写能力接入。
- 项目级共享记忆：统一存放在项目根目录的 `.ai-memory/`。
- 开发日志集中管理：`.ai-memory/CHANGELOG.md` 与 `.ai-memory/CHANGELOG/YYYY-MM.md`。
- 根目录独立存储区：`AI临时目录文件/` 与 `AI更新备份/`，不放进共享记忆目录。
- 无 Git 也可工作：Git 是可选增强能力，不会擅自初始化仓库。
- 安全清理：临时文件与备份先检查、先预览；保护长期记忆、正式成果、活动任务和用户保留文件。

## 项目初始化后建议结构

```text
your-project/
├── AGENTS.md
├── AI临时目录文件/
├── AI更新备份/
├── .ai-memory/
│   ├── README.md
│   ├── STATUS.md
│   ├── TASKS.md
│   ├── HANDOVER.md
│   ├── CHANGELOG.md
│   └── CHANGELOG/
└── your-source-files...
```

Skill 会根据项目实际情况按需创建文件，不要求所有项目机械生成空模板。

## 重要安全原则

1. 不自动删除未知文件、用户文件、正式成果或共享记忆。
2. 存储清理默认只预览；执行清理需用户明确授权或事先配置的授权策略。
3. 不自动安装依赖、不初始化 Git、不提交推送、不部署。
4. 不把未验证的测试、部署或历史信息记录为事实。
5. 不保证恢复尚未写入磁盘的聊天上下文。

## 版本记录

详见 [CHANGELOG.md](CHANGELOG.md)。

## 标准

本 Skill 采用开放式 Agent Skills 目录结构。不同 AI 产品的安装路径、自动触发、Hooks 和文件权限可能不同，需按产品版本验证。
