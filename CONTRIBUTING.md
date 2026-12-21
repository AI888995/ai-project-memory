# Contributing / 参与贡献

Thank you for helping improve AI Project Memory Manager.

- Open an issue for bugs or integration ideas. Include the skill version, operating system, AI tool and reproducible steps using non-sensitive sample data. Do not upload private project files, credentials, customer data or chat histories.
- For changes to the Skill, edit the canonical source under `skill/ai-project-memory/`. Keep support for the manual Markdown workflow when Python, hooks, Git or a native skill installer are not available.
- Preserve existing projects' logs, rules and formal documentation. Never make silent destructive migration or cleanup a default.
- Run `python -m unittest discover -s skill/ai-project-memory/tests -v`, `python examples/handoff_demo.py`, `python examples/dashboard_demo.py`, and rebuild/check the release package when appropriate (`python tools/package_release.py`, then `python tools/package_release.py --check`). Keep only the latest install ZIP in releases; preserve historical changelog entries and tags.
- Explain changes and tests in a pull request. Do not claim actual client compatibility from CLI fixture tests alone.
- Contributions to this repository are offered under the project's MIT License.

欢迎提交 Issue 和 PR。请提供脱敏的最小复现、Skill 版本、操作系统及工具版本；禁止提交真实客户数据、密钥、完整聊天记录或私有项目源码。修改时保留无 Git、无 Python 的手动流程，不能默认破坏旧项目历史或正式文档。提交 PR 前运行上面的检查命令，明确实际测试与未验证范围。贡献使用本仓库 MIT 许可证。
