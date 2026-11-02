# 对象与引用契约

## 共同字段和路径

Markdown 资产使用 YAML frontmatter，必填 asset_type、slug、title、status、version。version 使用字符串。文件名为 `<asset_type>-<slug>.md`；Run 为 JSON。类型为 Overview、Claim、Paper、Experiment、Evidence、Decision、Run。

frontmatter 资产引用相对研究根，可以带标题锚点；正文 Markdown 链接相对当前文件。旧来源以 source_refs 列表记录，每项有 path、locator、verification；导入再记 imported_on。未重新核对时用 imported-not-reverified。未知元数据使用 null/空列表并说明，不填造。

## 各类型内容

字段与章节只是最低结构，不是文档已充分的证明。撰写与实质修订时同时使用 [文档充分性标准](document-depth.md)。不能把正文压缩成字段解释、提纲或指向别处的链接；需在本对象中讲清相关论证，公共细节用精确章节引用避免重复维护。

| 对象 | 关键字段 | 正文 |
|---|---|---|
| Overview | active_claims、decisions | Vision、Motivation、Current Objective、Scope、Strategy、Current State、Open Questions |
| Claim | objective、assessment、related_claims、paper_links、plan_items、experiments、evidence、decisions | Claim、Question、Gap、Prior Art Assessment、Hypotheses、Research Plan、Evaluation、Evidence & Findings、Evolution |
| Paper | authors、publication、doi、url、paper_version、attachments、briefs、verification_scope、reproduction_status | 书目信息、问题与方法、作者主张及证据、局限、阅读与核验、修正备注 |
| Experiment | claims、hypotheses、mode、inputs；冻结后 frozen_manifest | 问题、假设、对照、数据、预算、指标、分析计划、异常规则、停止条件 |
| Evidence | claims、papers、runs、relation、reliability | 来源、观察、分析、替代解释、范围 |
| Decision | level、affected_assets、evidence、authorization | 触发、选项、依据、决定、前后变化、影响与历史 |

Paper 不设全局 reading_priority/coverage/relation，它们属于 Claim.paper_links：paper、relation、reading_priority（critical/important/relevant/background）、coverage、review_status。verified 只表示核对了明确范围，不等于独立复现。

Claim.plan_items 是唯一结构化计划；每项为 slug、title、purpose、status、depends_on、hypotheses、experiments、decisions。slug 在 Claim 内唯一，依赖存在且无环。hypotheses 使用当前 Claim 假设标题锚点。正文解释计划原因，不重复维护另一张状态表。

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

当前文档根为 docs/，Overview 与 spec 位于根目录。literature/briefs/ 和 literature/attachments/ 是 Paper 的补充资料，不单独当作有 frontmatter 的资产扫描；仍需检查其本地文档链接。archive/ 只封存，不作为当前资产、引用或实验输入。
