# 对象与引用契约

## 共同字段和路径

Markdown 资产使用 YAML frontmatter，必填 asset_type、slug、title、status、version。version 使用字符串。文件名一般为 `<asset_type>-<slug>.md`；Experiment 使用项目根 `exp-<slug>/docs/Plan.md`，目录名必须与 slug 一致；Design.md、Implement.md、Result.md 是同目录支持文档。旧 `docs/experiments/<slug>/Plan-<slug>.md` 等布局继续兼容；Run 为 JSON。类型为 Overview、Claim、Paper、Experiment、Evidence、Decision、Run。

头部仅保留身份和必要状态字段：共同五字段，以及适用时的 assessment、mode、level、reproduction_status、frozen_manifest。其他对象字段移入正文的资产记录表；字段集合和语义保持不变，不重复维护。记录表中的资产路径相对研究根，可以带标题锚点；普通正文 Markdown 链接相对当前文件。旧来源以 source_refs 列表记录，每项有 path、locator、verification；导入再记 imported_on。未重新核对时用 imported-not-reverified。未知元数据使用 null/空列表并说明，不填造。

## 各类型内容

字段与章节只是最低结构，不是文档已充分的证明。撰写与实质修订时同时使用 [文档充分性标准](document-depth.md)。需在本对象中讲清它负责的论证，不能用字段或链接代替研究分析。论文全文解读由独立阅读报告承载；Paper 负责来源登记和引用入口，不要求重复报告正文。公共细节用精确章节引用避免重复维护。

| 对象 | 关键字段 | 正文 |
|---|---|---|
| Overview | active_claims、decisions | Vision、Motivation、Current Objective、Scope、Strategy、Current State、Open Questions |
| Claim | objective、assessment、related_claims、paper_links、plan_items、experiments、evidence、decisions | Claim、Question、Gap、Prior Art Assessment、Hypotheses、Research Plan、Evaluation、Evidence & Findings、Evolution |
| Paper | authors、publication、doi、url、paper_version、attachments、briefs、verification_scope、reproduction_status | 书目信息、独立阅读报告引用、研究关联入口、阅读与核验、修正备注 |
| Experiment | claims、hypotheses、mode、inputs；冻结后 frozen_manifest | 问题、假设、对照、数据、预算、指标、分析计划、异常规则、停止条件 |
| Evidence | claims、papers、runs、relation、reliability | 来源、观察、分析、替代解释、范围 |
| Decision | level、affected_assets、evidence、authorization | 触发、选项、依据、决定、前后变化、影响与历史 |

Paper 不设全局 reading_priority/coverage/relation，它们属于 Claim.paper_links：paper、relation、reading_priority（critical/important/relevant/background）、coverage、review_status。verified 只表示核对了明确范围，不等于独立复现。

Claim 的 Research Plan 章节中 plan_items 表是唯一结构化计划；每项为 slug、title、purpose、status、depends_on、hypotheses、experiments、decisions。slug 在 Claim 内唯一，依赖存在且无环。hypotheses 使用当前 Claim 假设标题锚点。同章节正文解释计划原因，不重复维护另一张状态表。

## 独立论文报告与研究资产的边界

paper-brief 的产物是独立引用文档：以论文本身的问题、方法、推导、实验、证据和局限为中心，不需要研究资产的 Schema、状态或目录才能使用。报告存入本项目 literature/briefs/ 后仍保持这一性质，不改写为 Claim 导向的解读，也不要求添加资产 frontmatter。

接收报告由研究流程负责：核对论文身份和版本，将独立报告保存在 literature/briefs/（已有文件可直接引用，不重复复制），在 Paper.briefs 登记研究根相对路径，并在正文使用可点击链接定位到报告具体章节。保留报告自己的阅读范围和原文定位；保存、引用或登记不等于重新核对 PDF，也不自动升级核验状态。不同论文版本的报告不覆盖合并。

Paper 维护书目、附件、报告引用及核验记录，提供必要的简短事实背景和研究关联入口，不再复制整篇方法与结果讲解。关联判断由对应 Claim 的 Prior Art Assessment 解释：引用报告及必要原文位置，展开已知覆盖、差异、可借鉴之处、适用条件和对研究的影响。跨主张的证据综合按需写入 Evidence；涉及研究调整时由 Decision 承接。关系状态只在 Claim.paper_links 维护，不能在报告或 Paper 中另建副本。

研究资产的充分性体现在研究关联分析本身：读者应能理解为什么这篇论文支持、限制或改变某条主张，而技术讲解可沿独立报告的精确引用核查。报告不是新的独立实验来源，同一论文及其多份报告不能重复计为多份证据。

2026-11-03 研究者明确约定以上分工。本轮只更新规范与模板；已有 Paper 中的历史转录和旧报告保留，后续逐篇整理时再以明确来源核对后消除重复，不把本轮边界调整记作已重读论文。

## 状态

- Claim：proposed / investigating / testing / assessed / superseded；assessment 单列 pending / supported / refuted / inconclusive。无证据为 pending。
- Paper：discovered / screened / reviewed / verified；历史简报导入默认 screened。reproduction_status 为 not-attempted / partial / reproduced / failed。
- Experiment：draft / protocol-frozen / running / completed / aborted；mode 为 exploratory / confirmatory。
- Decision：proposed / accepted / rejected；level 为 local-change / plan-change / objective-change。重大调整 accepted 必须记录真实研究者授权。
- Overview：active / archived；Evidence：recorded / superseded。
- Plan Item：proposed / planned / active / completed / superseded。

## 历史和重命名

需要继续引用的简报与 PDF 保留来源，不将迁移提升为已核实结论。研究者明确要求退役的材料封存后不再作为当前文档依赖，先完整承接必要信息。修正写入当前记录并链接来源，不静默改写旧简报。缺少实验或决定时不凑空资产。

重命名先搜索全部引用。可变文档修复链接；不可变历史不直接改写，在生成索引的 aliases 中保留旧研究根相对路径到新路径的映射。别名只用于真实路径迁移，不能自行建立历史编号映射。

## 项目布局

Claim 可将共同研究设计放在 claims/support/，由相关 Claim 明确链接与维护责任；这些是 Claim 附属材料，不单独登记资产，仍检查本地引用。仅有比较设想的材料不能登记为 Experiment。每个实施实验的方法设计和执行计划统一放在项目根 exp-<slug>/docs/Design.md、Plan.md，不在顶层重复维护；Implement/Result 记录实际过程与结果。

实验按项目根 exp-<slug>/ 组织，docs/Plan.md 登记 Experiment，docs/Implement.md 记录实施，docs/Result.md 为结果与统计入口；支持文档不单独登记资产。代码、配置、数据清单、本体和运行产物在同一实验工作区管理并由本项目 Git 追溯；通用上游组件可保留独立仓库。具体布局和多仓库追溯见 [实验与历史](experiments-and-history.md#运行结果与统计产物)。Evidence 承接研究解释，不代替实验统计留存。Dataset 类型仍是待讨论设计，当前未纳入契约或检查器。

跨实验研究文档及索引根仍为 docs/，Overview 与 spec 位于其中。记录表及 Registry 的路径仍相对 docs/，实验引用形如 ../exp-<slug>/docs/Plan.md，不在 docs/ 复制第二份 Plan。literature/briefs/ 和 literature/attachments/ 是 Paper 的补充资料，不单独当作有 frontmatter 的资产扫描；仍需检查其本地文档链接。archive/ 只封存，不作为当前资产、引用或实验输入。

## 正文记录表格式

脚本合并头部和正文表后执行原有字段、引用、计划依赖、授权及冻结检查；Registry 仍只从头部身份和状态生成，不额外维护关系副本。旧版长头部可读，新建和写回均使用短头部。同一字段不能在头部和正文重复出现。

表格之前使用 `<!-- asset-table:字段名 -->` 标记。`plan_items`、`paper_links`、`source_refs` 为逐项记录表，列名对应对象字段；分别位于 Research Plan、Prior Art Assessment 和文末。`authorization` 是字段／值表；其他关联、书目和核验字段集中于文末 `fields` 字段／值表。空记录表仅保留表头，明确表示空列表；必需字段不能直接删除。

字符串单元格使用普通文字，竖线、换行、反引号等使用 HTML 实体；非字符串（null、列表、布尔值等）使用行内代码包围的 JSON 值。路径在记录表中相对研究根，检查器直接校验这些路径；普通可点击 Markdown 链接仍相对文档。维护表格时保留标记与列名，以便脚本读取。正文的论证、计划说明和来源边界仍须完整保留。

2026-11-02 格式调整由研究者在当前会话要求精简 frontmatter 后授权“修改”；只改变存储与展示位置，不改变研究立场、状态、证据评价或协议内容。历史简报、archive 和冻结快照不参与迁移。
