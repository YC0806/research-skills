---
name: research-assets
description: 创建、整理、关联与检查研究文档和证据资产，统一模板、索引、协议冻结、运行记录及归档。其他研究 Skills 持久化时读取本 Skill；不替代研究判断。
---

# 研究资产

维护研究记录，使下一次会话可恢复问题、依据、版本与未决事项。项目 AGENTS.md 和 spec 是上层约束；资产是事实来源，索引由脚本生成。

## 按需读取

- 创建、关联、迁移或重命名资产：读 [对象契约](references/object-contracts.md)。
- 撰写、实质修订或评审研究文档：读 [文档充分性标准](references/document-depth.md)，按对象类型检查背景、依据、方法、边界与未决事项是否足以支持独立阅读和后续工作。
- 冻结协议、保存 Run 或证据：再读 [实验与历史](references/experiments-and-history.md)。
- 创建对象时从 `assets/Template-*.md` 或 `Template-Run.json` 选对应模板，仅加载需要的文件。允许 Pending 和空列表，不编造结果。

实验内容标准由同级 research-experiment 指导；资产格式与历史契约由本 Skill 维护。新建或实质重设计实验按需使用 [Design 模板](assets/Template-Experiment-Design.md)、[Plan 模板](assets/Template-Experiment.md)、[Implement 模板](assets/Template-Experiment-Implement.md)、[Result 模板](assets/Template-Experiment-Result.md)。Plan 登记 Experiment；其他三份为该实验的支持文档，不新增资产类型。

## 操作

1. 定位研究文档/索引根（本项目为 docs/）及同级 exp-* 实验工作区，检查已有对象。共享 Paper 只建一份，登记独立论文报告及核验信息；报告保持论文中心，不复制其全文到 Paper。Claim 侧展开研究关联分析并保留阅读优先级和覆盖关系。
2. 使用类型前缀与描述式 slug。frontmatter 只保留身份与必要状态，研究计划、关联及核验信息使用正文记录表（见对象契约）。记录表中的资产路径相对研究根，普通正文 Markdown 链接相对当前文件。不猜测不存在的关联。
3. 导入历史材料时保留原文件，记录来源定位、日期及核验范围。导入不等于重新核实；历史代号不自动成为新对象名称。
4. 按研究授权更新内容，保持事实、分析、假设和决定分离；资产整理本身不决定研究方向。研究文档充分展开论证与操作细节，不能只填章节名、结论和状态；Pending 要说明缺口、影响和核实路径。Skills 入口按需加载的方式不限制产出文档的详细程度。
5. 完成后先 check，再 index。重命名修复全部引用并在 Registry-assets.yaml 的 aliases 保留旧路径；索引中的资产状态不手工维护。

实验在项目根 exp-<slug>/ 内集中管理 docs/、src/、configs/、data/、ontologies/、runs/、analysis/ 和 tests/。只有 docs/Plan.md 作为 Experiment 登记，工作区说明文档仅检查链接；索引和记录表路径仍相对 docs/。Overview 位于 docs/ 根目录。archive/ 仅封存，不能作为当前引用或输入；退役材料中的必要设计应先转入当前对象。论文简报与 PDF 分别放在 literature/briefs/、literature/attachments/，不单独登记为结构化资产，但仍检查简报链接。

## 工具

依赖 Python 3 和 scripts/requirements.txt 中的 PyYAML。缺依赖时使用现有可用环境或明确报告，不静默跳过。

在研究项目根执行（本仓库检出在 Skills 集合目录内，与研究项目同级时为 ../Skills/research-skills/，检出位置不同则相应替换路径）：

```bash
python3 ../Skills/research-skills/research-assets/scripts/manage_assets.py check docs
python3 ../Skills/research-skills/research-assets/scripts/manage_assets.py index docs
python3 ../Skills/research-skills/research-assets/scripts/manage_assets.py freeze docs ../exp-example/docs/Plan.md
```

freeze 创建协议、输入和校验和快照并将原协议标为 protocol-frozen；已存在版本不覆盖。冻结不代表已运行，也不代替 Git、备份或可信归档。

交付说明变更对象、历史保留、未核实信息和检查结果。自动检查只覆盖结构、路径及校验和，无法裁决证据真实性和学术新颖性。
