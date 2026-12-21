# 工具兼容性 / Compatibility

支持标准 Agent Skills 文件结构，但不代表所有产品都支持同样的安装、自动触发或 Hook。判断标准是实际产品版本能否访问同一项目、读取规则、保存和校验文件。

| Tool | Candidate integration | Native client test |
| --- | --- | --- |
| Codex | Skill / project AGENTS.md / optional documented hooks | Not yet verified |
| Claude Code | Skill / project rules / optional documented hooks | Not yet verified |
| Cursor | Skill if available / project rules / manual read | Not yet verified |
| Google Antigravity, DeepSeek Harness, TRAE, WorkBuddy, Qoder, ZCode | Native import or project rule if supported; otherwise manual read | Not yet verified |
| 千问办公、豆包办公及其他工具 / other tools | Manual read or native import where supported | Not yet verified |

## 实测清单 / Smoke test

使用脱敏测试项目，不含生产资料；记录工具、版本、OS、日期及模式。

- [ ] 安装或手动读取完整 Skill 目录。
- [ ] 确认项目根目录，保留已有日志和文档，初始化共享记忆。
- [ ] 不启用 Git，保存实际任务和修改日志。
- [ ] 第二个工具或账号打开相同目录，恢复任务、核对文件，继续更新。
- [ ] 修改文件后接手核验能发现变更（脚本可选）。
- [ ] 清理预览不会涉及 .ai-memory、docs、用户文件或未获授权内容。
- [ ] 如启用 Hook，确认授权、触发和输出；无 Hook 仍能使用手动模式。

请使用 [Issue](https://github.com/AI888995/ai-project-memory/issues) 提交脱敏实测信息。CLI fixture 测试不能代替客户端测试。详细适配见 [adapters.md](../skill/ai-project-memory/references/adapters.md)。
