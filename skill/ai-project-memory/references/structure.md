# 目录与数据职责

推荐结构（简单项目可合并非核心文档，索引标明实际位置）：

```text
项目根目录/
├── AGENTS.md                  # 持续项目规则，按工具能力加载
├── 其他工具兼容入口（按需）
├── docs/                      # 正式项目文档（不纳入清理）
│   ├── README.md               # 文档索引及模块清单/来源
│   ├── 项目概述.md
│   ├── API/
│   ├── 各模块功能说明/
│   ├── 数据库脚本/             # 结构、脚本索引及独立资料；实际迁移原位
│   ├── 系统架构/
│   ├── 需求与设计/
│   ├── 部署与运维/
│   ├── 测试与验收/
│   └── 用户操作手册/            # 按需，已有结构可映射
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
    ├── MEMORY-DIGEST.md       # 有来源的紧凑摘要（按需）
    ├── checkpoints/           # V4.3 独立阶段检查点（按需）
    ├── receipts/              # V4.3 文件核验回执（按需）
    ├── IMPORT-REPORT.md       # 已有项目接入、继承、升级记录（按需）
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

根目录 docs/ 与索引必须建立或合并；子目录按项目类型及已有命名规则启用，正式资料以 docs 索引及权威原路径为准。记忆内的架构、需求、设计和模块文件保存决策、状态与链接，不重复正式文档全文。详见 project-docs.md；docs 及正式成果永不属于容量清理目标。

V4.3 检查点与回执只由实际阶段产生，保留原始历史；按 workflow-v43.md 检查点不替代任务、正式日志或备份，摘要不删除或重写原始资料。

V4.6 可选目录：.ai-memory/context/DIGEST-SOURCES.json（摘要来源指纹）、.ai-memory/coordination/active/（活动认领）、.ai-memory/coordination/history/（释放记录）、.ai-memory/coordination/.writer-lock/（短写锁，崩溃后人工核验）。不参与容量清理；旧项目仅增量补缺，现有记忆不移动或覆盖。
