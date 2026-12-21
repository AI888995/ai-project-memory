# 项目发布与发现 / Publishing and discovery

本项目以真实有用的案例和公开文档吸引用户，不购买 Star、伪造安装、发送群体广告或承诺平台搜索排名。

## GitHub 仓库设置（所有者）

在仓库主页 About 右侧设置中填写：
- Description: Cross-agent project memory skill: persistent context, changelogs, handoffs, docs and safe backups. No Git required.
- Topics: `agent-skills`, `ai-agents`, `ai-memory`, `project-memory`, `context-management`, `codex`, `claude-code`, `cursor`, `changelog`, `developer-tools`, `project-management`, `vibe-coding`, `local-first`

也可使用已登录且有仓库管理权限的 GitHub CLI：

```bash
gh repo edit AI888995/ai-project-memory --description "Cross-agent project memory skill: persistent context, changelogs, handoffs, docs and safe backups. No Git required." --add-topic agent-skills,ai-agents,ai-memory,project-memory,context-management,codex,claude-code,cursor,changelog,developer-tools,project-management,vibe-coding,local-first
```

## Release

V4.5 安装包：[ZIP](../releases/ai-project-memory-v4.5.zip)。Release 页面：[Releases](https://github.com/AI888995/ai-project-memory/releases)。仓库提供发布工作流；如自动发布未运行，请在 Actions 手动运行 Publish V4.5，或由所有者在 Releases 创建 v4.5 tag 并上传已校验 ZIP。不得覆盖旧包或移动已有 tag。

## 搜索与技能目录

[Skills CLI](https://github.com/vercel-labs/skills) 支持从公开仓库安装技能；[快速开始](QUICKSTART.md) 提供技能目录入口。skills.sh 等第三方目录的发现、收录与排名由各平台管理，本仓库无法保证。

建议发布一条真实的案例分享：在不使用 Git 的项目中，用两个实测 AI 工具交接同一个任务，展示保存、恢复及核验流程；使用 [公开示例](../examples/README.md) 与 [兼容性清单](COMPATIBILITY.md) 采集可复现反馈。

**中文介绍**：AI 额度用完、换账号或换工具，项目上下文不用重头说。AI Project Memory Manager 将任务、修改记录、正式文档与交接保存到项目本地，保留无 Git 模式，并分离临时文件和备份。

**English introduction**: Switching AI agents or accounts? Keep project context in the project: shared memory, changelogs, documentation, handoffs and safe backups. Works with a manual Markdown workflow; Git is optional.

分享链接： https://github.com/AI888995/ai-project-memory
