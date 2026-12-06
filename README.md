# research-skills

人机结合、证据驱动的研究协作 Skills 集合，源于 agent-trustworthy-execution（ATE）研究项目，2026-12 整体迁出为独立仓库并保留原提交历史。

## v2 入口

研究项目可在根 AGENTS.md 中按交付目标显式引用下列入口。每个 Skill 目录都可以单独复制到项目使用的 Skills 目录，保留其中的 `references/` 即可。

| 请求 | 入口 |
| --- | --- |
| 文献解读、研究探索、证据综合、方向复盘 | [research-knowledge](research-knowledge/SKILL.md) |
| 实验设计、协议评审、实施运行、结果与失败分析 | [research-experiment](research-experiment/SKILL.md) |
| 已有材料归档、历史迁移、专题页整理、核查和修复引用 | [research-assets](research-assets/SKILL.md) |

按请求的主要交付选择一个入口。例如，“重算表中指标”用 `research-experiment`，“这些结果是否改变研究方向”用 `research-knowledge`，“把已审定结果归档并补上引用”用 `research-assets`。前两者可直接保存本次成果；只有请求还包含独立的整理工作时才需要组合。

项目接入 v2 时，在其 AGENTS.md 中给出实际 Wiki 根页、Records 数据源、工程仓库与实验根。只讨论、审查或设计时可直接交付答复。

### 维护共享规范

维护者只编辑[规范原稿](shared/knowledge-contract.md)，在仓库根运行 `python3 scripts/sync_knowledge_contract.py`，并将生成的三份普通 Markdown 文件随各自的 Skill 分发。运行 `python3 scripts/sync_knowledge_contract.py --check` 可检查遗漏同步。单独安装的 Skill 使用随包版本，更新该 Skill 时一并取得新版规范。

### 从旧入口迁移

| 项目 AGENTS.md 中原先使用的入口 | 当前入口 |
| --- | --- |
| `research-explore`、`research-review`、`research-inquiry` 或 `research-inquiry-and-synthesis` | `research-knowledge` |
| `research-lab` 或 `research-experiment-workflow` | `research-experiment` |
| `research-curation` | `research-assets` |

v1 的 `research-experiment` 和 `research-assets` 沿用目录名，内容已更新为 v2。使用旧版模板、Registry 或 `manage_assets.py check/index/freeze` 的项目，可从本仓库提交 `3d2e09a` 单独检出完整 v1；该提交也保留了旧协议和运行记录的格式说明。
