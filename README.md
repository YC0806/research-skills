# research-skills

人机结合、证据驱动的研究协作 Skills 集合，源于 agent-trustworthy-execution（ATE）研究项目，2026-12 整体迁出为独立仓库并保留原提交历史。

## 组成与分工

| Skill | 职责 |
| --- | --- |
| [research-explore](research-explore/SKILL.md) | 梳理研究方向、检索与精读文献、比较近邻并构建可检验的研究主张 |
| [research-experiment](research-experiment/SKILL.md) | 设计、审查和执行研究实验：实验边界、方法设计、可执行协议、实施与结果分析 |
| [research-review](research-review/SKILL.md) | 综合文献和实验证据，复盘研究进展、处理论证冲突，提出继续、调整或停止 |
| [research-assets](research-assets/SKILL.md) | 共享底座：研究文档与证据资产的创建、整理、关联与检查，统一模板、索引、协议冻结与运行记录 |

`research-assets` 是共享底座：其余三个流程在持久化（写入任何资产）之前必须先读取它，再按需加载其对象契约、文档充分性标准与实验历史规范；模板统一取自 `research-assets/assets/`，不另行再造同类格式。Skill 之间使用相对链接，可整体迁移。

## 在研究项目中使用

Skills 不注册为可自动发现的 Claude Skills，由研究项目的根 AGENTS.md 按任务显式读取对应文件并遵循其流程：探索读 research-explore，实验读 research-experiment，复盘读 research-review，资产操作读 research-assets。

本仓库检出在 Skills 集合目录内（与研究项目同级时为 `../Skills/research-skills/`），检出位置不同则相应替换路径。检查工具依赖 Python 3 与 PyYAML（见 `research-assets/scripts/requirements.txt`），从研究项目根执行：

```bash
python3 ../Skills/research-skills/research-assets/scripts/manage_assets.py check docs   # 校验资产结构、路径与校验和
python3 ../Skills/research-skills/research-assets/scripts/manage_assets.py index docs   # 从 frontmatter 重建 Registry
```

系统设计全文见 ATE 项目 `docs/Spec-research-skills-system.md`。

## 边界

- Skills 只维护流程与格式契约，不承载领域事实；研究的领域事实留在研究项目的 `docs/` 与 `exp-*/` 实验工作区。
- 自动检查只覆盖结构、路径及校验和，不裁决证据真实性和学术新颖性；Skills 指导流程，不替代研究判断。
