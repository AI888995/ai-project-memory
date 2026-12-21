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

最新安装包：[ZIP](../releases/ai-project-memory.zip)。[GitHub Releases](https://github.com/AI888995/ai-project-memory/releases) 同步提供安装包与 SHA-256。发布前运行 `python tools/package_release.py`，再运行 `python tools/package_release.py --check`。

V5.0 发布工作流先验证源码与安装包，发布并校验最新附件后，清理历史版本的项目安装 ZIP 及其校验文件。保留历史标签、发布说明和变更记录。发布失败时在 Actions 检查并重新运行 Publish V5.0。已有同名发布附件内容不一致时工作流会停止，需人工核对。

## 项目官网

官网由 GitHub Pages 托管在 https://ai888995.github.io/ai-project-memory/。页面源码在 website/，安装提示词从中文 README.md 的工具安装章节生成。修改该章节后运行 python tools/build_website.py，再运行 python tools/build_website.py --check。

仓库 Settings → Pages 的发布来源选择 GitHub Actions。推送网站文件、README 或生成脚本后，Publish project website 工作流会校验提示词并部署。仓库 About 的 Website 字段可填写上述官网地址。

## 搜索与技能目录

[Skills CLI](https://github.com/vercel-labs/skills) 支持从公开仓库安装技能；[快速开始](QUICKSTART.md) 提供技能目录入口。skills.sh 等第三方目录的发现、收录与排名由各平台管理，本仓库无法保证。

建议发布一条真实的案例分享：在不使用 Git 的项目中，用两个实测 AI 工具交接同一个任务，展示保存、恢复及核验流程；使用 [公开示例](../examples/README.md) 与 [兼容性清单](COMPATIBILITY.md) 采集可复现反馈。

**中文介绍**：AI 额度用完、换账号或换工具，项目上下文不用重头说。AI Project Memory Manager 将任务、修改记录、正式文档与交接保存到项目本地，保留无 Git 模式，并分离临时文件和备份。

**English introduction**: Switching AI agents or accounts? Keep project context in the project: shared memory, changelogs, documentation, handoffs and safe backups. Works with a manual Markdown workflow; Git is optional.

分享链接： https://github.com/AI888995/ai-project-memory
