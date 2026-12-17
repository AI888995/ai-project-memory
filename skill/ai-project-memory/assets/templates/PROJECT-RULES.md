# AI 项目共享记忆规则

本项目使用 .ai-memory/ 作为跨 AI 工具、账号和会话的共享记忆。开始任务前读取 .ai-memory/README.md、STATUS.md、HANDOVER.md、相关 TASKS.md 和相关模块资料；核对实际文件后再工作。

所有开发日志集中在 .ai-memory/CHANGELOG.md 与 .ai-memory/CHANGELOG/YYYY-MM.md，按项目既有规范双写。用户需求、AI 建议、实际实现、测试和部署状态必须区分；未验证不得标记通过。

根目录 AI临时目录文件/ 只存可丢弃临时产物；AI更新备份/ 只存必要且受控的更新前备份。.ai-memory/ 不参与存储清理。普通小改动不默认备份，同一任务同一文件尽量只保存首次修改前基线。

Git 可选。没有 Git 时直接检查文件；不得擅自 git init、安装 Git、提交、推送或部署。清理默认只预览，执行需用户授权；未知文件、用户文件、正式成果、活动任务和受保护备份不得自动删除。

重要阶段及时保存 TASKS.md、HANDOVER.md 和 session；写共享文件前重读最新内容，发现并发冲突停止覆盖。不得保存密钥或敏感凭证。
