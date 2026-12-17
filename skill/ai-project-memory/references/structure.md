# 目录与数据职责

推荐结构（简单项目可合并非核心文档，索引标明实际位置）：

```text
项目根目录/
├── AGENTS.md                  # 持续项目规则，按工具能力加载
├── 其他工具兼容入口（按需）
├── AI临时目录文件/          # 仅可丢弃的 AI 中间产物
│   ├── README.md
│   └── tasks/ debug/ test/ preview/ cache/ exports/（按需）
├── AI更新备份/              # 必要备份；受控保留
│   ├── README.md
│   └── normal/ milestones/ protected/（按需）
└── .ai-memory/
    ├── README.md              # 核心：读取索引及规范入口
    ├── PROJECT.md             # 核心：背景、目标、范围
    ├── STATUS.md              # 核心：当前实际状态
    ├── TASKS.md               # 核心：当前任务、优先级、状态
    ├── HANDOVER.md            # 核心：最新交接、未完成项
    ├── CHANGELOG.md           # 核心：近期主日志及归档索引
    ├── CHANGELOG/YYYY-MM.md   # 核心：完整月度日志
    ├── ARCHITECTURE.md        # 技术栈、结构、接口
    ├── REQUIREMENTS.md        # 用户确认的需求、验收
    ├── DESIGN.md              # UI、交互、设计规范
    ├── PREFERENCES.md         # 用户长期项目偏好、红线
    ├── DECISIONS.md           # 重要决策、原因及替代关系
    ├── ISSUES.md              # 问题、风险及避坑
    ├── ENVIRONMENT.md         # 构建、测试、环境、部署说明（脱敏）
    ├── policy/                # 项目实际采用的详细工作及日志规范
    ├── sessions/              # 每个任务的原始要求及阶段进度
    ├── modules/               # 模块独立记忆
    ├── references/            # 用户允许保存的参考资料或索引
    ├── archive/               # 失效记忆和已结束任务
    ├── STORAGE-POLICY.json    # 存储策略，不存临时或备份副本
    └── scripts/               # 可选，项目级维护工具
```

模板在 Skill 的 `assets/templates/`；复制或按实际项目填充，不覆盖已有文件。简单项目先建核心文件，复杂项目按需求启用其余文件。README 记录项目时区、规则来源、文件职责、日志策略、已分析历史范围、启用的工具适配方式及未验证能力。

长期记忆条目应注明来源（用户确认、日志时间/ID、文档或实际文件），状态（有效、待确认、被替代），适用范围和更新时间。不要把建议作为已确认需求。模块记忆记录业务定位、流程、代码/资料入口、权限、设计、当前状态、已知问题、相关日志。session 文件建议以任务 ID 命名，长期历史保留在月度日志，不重复全文。

两个根目录专用目录必须创建（可只建 README 和必要子目录），详细规则见 storage.md。正式交付、唯一原始素材、长期证据、项目记忆不得放入可清理目录。旧 `.ai-memory/snapshots/` 仅在核验和授权后迁移；不作为清理目标。
