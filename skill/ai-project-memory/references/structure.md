# 目录与数据职责

推荐结构（简单项目可合并非核心文档，索引标明实际位置）：

```text
项目根目录/
├── AGENTS.md
├── 其他工具兼容入口（按需）
├── AI临时目录文件/
│   ├── README.md
│   └── tasks/ debug/ test/ preview/ cache/ exports/（按需）
├── AI更新备份/
│   ├── README.md
│   └── normal/ milestones/ protected/（按需）
└── .ai-memory/
    ├── README.md
    ├── PROJECT.md
    ├── STATUS.md
    ├── TASKS.md
    ├── HANDOVER.md
    ├── CHANGELOG.md
    ├── CHANGELOG/YYYY-MM.md
    ├── ARCHITECTURE.md
    ├── REQUIREMENTS.md
    ├── DESIGN.md
    ├── PREFERENCES.md
    ├── DECISIONS.md
    ├── ISSUES.md
    ├── ENVIRONMENT.md
    ├── policy/
    ├── sessions/
    ├── modules/
    ├── references/
    ├── archive/
    └── STORAGE-POLICY.json
```

长期记忆条目应注明来源（用户确认、日志时间/ID、文档或实际文件），状态（有效、待确认、被替代），适用范围和更新时间。不要把建议作为已确认需求。模块记忆记录业务定位、流程、代码/资料入口、权限、设计、当前状态、已知问题、相关日志。session 文件建议以任务 ID 命名，长期历史保留在月度日志，不重复全文。

两个根目录专用目录必须创建（可只建 README 和必要子目录），详细规则见 storage.md。正式交付、唯一原始素材、长期证据、项目记忆不得放入可清理目录。旧 `.ai-memory/snapshots/` 仅在核验和授权后迁移；不作为清理目标。
