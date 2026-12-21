# 开放式工具适配

不限制工具名单。每次接入先识别产品/版本及实际授权：能否访问同一项目目录、读写 Markdown、导入原生 Skill、持续加载项目规则、运行本地脚本、使用 Hooks；云端沙箱是否与本地项目同一份文件。不能访问同一文件时不声称共享成功。

优先级：原生 Skill + 持续规则（可选 Hooks） > 原生 Skill + 手动触发 > 项目规则/手动读取 > 只读附件交接。原生技能可能按需加载；日常任务始终通过项目规则或用户明确启动指令执行。不要为每个产品复制项目记忆，只复制通用 Skill 程序包。不得自动安装到全局位置。

## 参考入口（以当前安装版本及官方资料为准）

| 工具 | 候选入口 | 依据/限制 |
|---|---|---|
| Codex | `.agents/skills/ai-project-memory/` 或产品 Skills 导入 | https://developers.openai.com/codex/skills |
| Claude Code | `.claude/skills/ai-project-memory/`；CLAUDE.md 引用 AGENTS.md | https://code.claude.com/docs/en/skills |
| Cursor | Skills 或项目 Rules | 以当前版本设置为准 |
| Antigravity | Skills / Rules | 以当前版本设置为准 |
| DeepSeek Harness | `.dsh/skills/ai-project-memory/` | https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/skills.md ，需启用对应能力 |
| Qoder IDE/CLI | `.qoder/skills/ai-project-memory/` | https://docs.qoder.com/extensions/skills |
| WorkBuddy | 技能 > 添加技能 > 上传技能 | https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market |
| TRAE、千问办公、豆包办公、ZCode、QoderWork、其他 | 当前产品的技能导入/项目规则/手动读取 | 入口和文件权限待实机核验 |

不需要为未安装或未使用的工具创建空配置目录。项目规则模板见 `assets/templates/PROJECT-RULES.md`，已有文件必须合并。不能导入 Skill 时，直接授权 AI 读取 SKILL.md、对应 references 和项目 AGENTS.md；如果只上传附件，生成更新草案后由用户保存回原项目。

## 验证接入
用非敏感测试项目分别启动两个工具：读取同一项目索引；工具 A 在授权下创建一条测试任务、阶段记录与日志；工具 B 读取并复述任务 ID、已完成和下一步；由 B 更新并让 A 核对；检查双写一致。验证无 Git 项目、旧日志迁移、重复初始化、任务中断、只读、冲突处理。记录实测版本、入口、权限和结果；不能执行的测试标记未验证。

## V4.3 可选生命周期提示
在用户授权的项目范围内，采用 assets/hooks/session-context.example.json 作为合并示例（不要直接复制占位符）。Claude Code 的项目级设置通常为 .claude/settings.json；Codex 受信项目 Hook 文件为 .codex/hooks.json。官方文档：https://code.claude.com/docs/en/hooks 和 https://developers.openai.com/codex/hooks 。根据当前工具版本检查项目级支持、已有配置、信任与执行权限；替换 python 命令和绝对文件/项目路径（使用适合本机 shell 的引号），检查 JSON 及脚本，再合并 SessionStart；可另行启用 UserPromptSubmit 提示。进程从子目录启动时仍使用明确绝对路径，不调用 Git 查根。支持 Hooks 的工具实际可自动提示恢复及保存；未配置/不支持 Hooks 时使用 AGENTS.md 及 Skill 自身。hook-context 仅检验事件类型和 cwd 范围并注入固定提示，拒绝或忽略异常输入、不读对话历史、不自动触发写入或清理。脚本测试通过不等于客户端集成通过；安装后需要用两工具实测，按 workflow-v43.md 保存进度、生成交接、核对指纹并确认回执。
