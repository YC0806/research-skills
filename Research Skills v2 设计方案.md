# Research Skills v2 设计方案

**评审稿 · 2026-12-06**　依据研究者提供的《架构分析与发展方向》（2026-12-05），对照 research-skills 工作区（基准提交 `3d2e09a`）。以下目录、接口和验收场景均为拟议设计。

## 1. 三个入口，三种写入动作

建议项目提供 `research-knowledge`（探索与综合）、`research-experiment`（实验）与 `research-assets`（研究资产整理）。按**请求需要交付什么**选入口，按**内容今后如何变化**决定写在哪里。研究者可以从任一入口开始，也可以只取一次答复或一份设计。

| 研究者的请求 | 负责入口 | 本次交付 | 何时持久化 |
| --- | --- | --- | --- |
| “这篇论文解决了什么？和我们的路线有何关系？” | research-knowledge | 原文定位、作者的主张、项目解读与适用边界 | 要求归档时，复用或新增 Source，有独立价值的解读写 Interpretation |
| “这一轮之后，哪些判断需要调整？” | research-knowledge | 支持与反例、证据独立性、选项及改变建议所需的证据 | 将阶段判断写 Synthesis。采纳后更新相关 Page，涉及目标调整时保留研究者实际决定 |
| “设计一个实验，区分这两种解释” | research-experiment | 待区分的解释、比较对象、数据、独立判据、停止条件与可执行协议 | Git 保存需要执行的协议；需要保存设计论证时追加 Design。只做设计即可交付 |
| “运行这个协议，诊断失败，再评估影响” | research-experiment 主办，跨课题综合由 research-knowledge 承接 | 每次实际尝试及原始输出、结果分析、能支持的判断 | 先保存实际资产，再写 Experiment。只有结论影响当前认识时才修订 Page |
| “把已审定的实验报告和旧笔记整理到 Wiki，核对引用” | research-assets | 材料与记录对照、已核实的链接和待核实项 | 复用已有记录，追加有独立价值的历史材料，局部修订受影响的 Page |

研究者仍可用自然语言要求“只讨论”“只做设计”“记录这次发现”或“把当前架构更新到专题页”。Skill 根据请求选择动作。一次任务可以产生零条、一条或多条 Record，拆分依据是内容是否值得独立引用。

## 2. 知识契约

### Record 保存当时知道了什么

一个研究项目使用一个 Notion **Records** 数据库。数据库中的每一行都有可独立阅读的正文。六种 Type 共用以下字段和生命周期。

| 属性 | 拟用类型 | 写入约定 |
| --- | --- | --- |
| Title | Title | 描述资料或发现的具体内容，允许同一论文有多次解读 |
| Record ID | Unique ID，前缀 R | 由目标库分配。显示时用短 ID，跨工具引用保存该条目的永久链接 |
| Type | Select | Source、Interpretation、Experiment、Design、Research Note、Synthesis，选一个主要用途 |
| Created | Created time | 自动记录入库时间。历史研究发生时间在正文保留 |
| Topics | Multi-select | 优先复用已有主题；研究主题可以跨 Wiki 分区 |
| References | 指向 Records 的自身 Relation | 新记录指向实际使用的旧记录；在相关段落写清补充、修正、反驳或综合的理由 |
| Sources | Rich text | 支持多项定位。论文写版本与章节，Git 写仓库、提交与路径，大型产物写存储版本或清单。纯假设可留空并交代待验证点 |

**正文按材料写。** Source 交代身份、版本、可获取位置和已核对范围；Interpretation 把原作者论断与本项目推断分开；Experiment 写问题、方法、观察、局限和运行依据；Design 写约束、选项和取舍；Research Note 写想法从哪里来、怎样才能验证；Synthesis 解释多个来源如何共同支持或限制一个判断。一篇实验分析可以同时写假设、证据和决定。

**发布边界。** 写入前可以编辑草稿。发布后可原位改错字、展示格式或等价定位。凡是改变实际证据、实验数值、适用范围或研究判断，都追加一条 Record，向前引用旧条目。较新的记录有冲突时，应说明证据与适用条件；生成 Page 的人负责判断采用哪项认识。

### Page 表达目前采纳的认识

项目首页建议沿用原案的五个入口。**研究基础**说明目标、边界和问题；**技术体系**按机制组织；**应用实践**描述具体系统与实验进展；**发展路线**写优先级及未决问题；**Records**提供同一个数据库的全部记录、按类型和按主题的视图。四个知识分区用普通 Page，随着实际内容扩展。Verified Agent Harness 和“独立语义验证”属于项目实例，通用 Skill 从项目配置读取对应位置。

每个专题页应使第一次打开它的人能够解释当前认识。建议先写本页回答的问题和适用范围，再写当前机制或判断，在关键句后放直接支持它的 Record 链接，最后交代分歧与开放问题。同一条 Experiment 可以同时支持技术页和应用页，两页可以采用不同的分析角度。

| 新材料带来的变化 | 对 Page 的处理 |
| --- | --- |
| 增加一次观察，已有判断和适用范围都成立 | 追加 Record 即可，检索视图自然包含它 |
| 改变已有判断、已知边界、当前架构或已采纳的优先级 | 找到受影响段落，改写具体句子并就近引用依据 |
| 来源冲突，现有证据不足以取舍 | 若影响读者对当前结论的理解，写明争点、双方依据和判定缺口 |
| 出现新方案，尚待决定 | 可在开放问题中列为候选。当前架构与路线仅在相应决定作出后修订 |

### Git 保存判断所依赖的工程事实

运行资产放在**研究项目**，Skill 仓库只保存可复用的方法和工具。新项目建议用 `experiments/<slug>/`，已有 `exp-<slug>/` 可继续使用。以下路径以单个实验目录为基准，按需建立。

| 位置 | 保存内容 | 触发时点 |
| --- | --- | --- |
| README.md、protocol.md、src/、configs/ | 环境、命令、可执行协议、实现、配置 | 设计进入实施时 |
| data/、ontologies/ | 实际版本或外部存储清单、输入哈希 | 执行前固定所用输入 |
| frozen/<version>/ | 固定版本的协议、输入快照与校验清单 | 确认性运行前。探索性试跑标明性质并记录实际配置 |
| runs/<run-id>/ | 运行清单、日志、原始输出或其版本化定位 | 真正启动才产生；每次重试有独立 ID，保留失败尝试 |
| analysis/<version>/ | 评分明细、分母、排除项、分析代码版本及派生表 | 生成统计时；重算生成新版本 |

一条可复查的证据链应能从 **Page 的结论句 → Experiment Record → 分析版本 → 输入 Run → 协议、代码、数据和原始输出**。Run 至少能识别实际执行的代码提交及本地差异、协议或探索配置、数据版本、执行环境与时间、终态及原始输出定位。适用时记模型版本和随机种子。异常终止产生的部分输出或错误日志也要可定位。Git 中的执行说明应足以重跑；Notion 中的分析应足以理解为何这次实验改变或限制了某项判断。

## 3. Skill 如何组织和交接

下列目录位于 **research-skills 仓库**。项目 AGENTS.md 可单独引用任一入口。三个 Skill 各自携带知识规范，仓库维护者统一更新原稿并同步副本。

```text
research-knowledge/SKILL.md
research-knowledge/references/knowledge-contract.md
research-knowledge/references/literature-and-interpretation.md
research-knowledge/references/synthesis-and-decisions.md
research-experiment/SKILL.md
research-experiment/references/knowledge-contract.md
research-experiment/references/design-and-protocol.md
research-experiment/references/implementation-and-evaluation.md
research-experiment/references/run-evidence.md
research-experiment/scripts/experiment_assets.py    # 后续拟实现
research-assets/SKILL.md
research-assets/references/knowledge-contract.md
shared/knowledge-contract.md
scripts/sync_knowledge_contract.py
```

- **research-knowledge** 接收研究问题、论文、已有认识或一组冲突结果。先读相关 Page，再按主题、来源和 References 取必要记录，核对需要用到的原文或运行依据。保留旧 explore 的原文定位与可反驳条件，以及旧 review 的证据独立性、替代解释、停止或调整的判断。单篇精读可复用 paper-brief，项目关联分析写在 Interpretation。
- **research-experiment** 接收待消除的不确定性，或直接接收已有协议和指定运行。保留实验边界判定、独立评价、数据隔离、协议偏离和失败留存。用户只要设计时交付设计与未决条件；复现、基线准备、探索、正式比较分别选择适用的判据。既有 Design/Plan/Implement/Result 的方法内容可按需使用。
- **research-assets** 按已有内容归档、迁移和修复引用。研究与实验入口可自行保存本次成果。涉及跨来源的新判断或指标重算时，分别由研究或实验入口处理相应部分。
- **shared/knowledge-contract.md** 是维护者编辑的原稿。三个入口只读取各自目录内的普通 Markdown 副本。它定义 Record、Page 和证据引用，包含下表的读写约定。Notion 连接、目标解析和回读可复用同级集合已有的 [notion-workspace](../notion-workspace/SKILL.md)；知识模型由本项目定义。连接器不可用时仍可完成独立分析并交付待写入草稿。
- **项目 AGENTS.md** 记录 Wiki 根页、Records 数据源、工程仓库与实验根目录的真实定位，以及何种路线调整需要研究者决定。安装到不同项目时替换这些值；通用 Skill 不内置项目页面 ID、主题清单或领域判断。

**交接只传任务所需材料。** research-knowledge 给 research-experiment 的最小输入是研究问题、竞争解释、能区分两者的观察、已有 Record 和可取得的输入。research-experiment 返回实际执行范围、运行及分析定位、成立的观察、局限与新 Record 链接。两步可以发生在同一会话，无须为交接再建数据库条目。

| 动作 | 输入 | 完成条件与失败处理 |
| --- | --- | --- |
| Append Record | 目标库、标题、类型、自足正文，及适用的主题、引用、来源 | 写入后回读条目 ID、正文与关系。Source 按文献身份和版本复用；解读按本次内容区分。写入超时先用目标库、来源和本次正文核对。找到部分写入时补全该草稿；结果仍不明确则保留草稿和待核对信息 |
| Update Page | 指定 Page、发生变化的具体判断、支持或冲突的 Record 链接 | 重读相关段落后做局部修订，保留研究者其他编辑，回读核对句子与引用。若期间有人修改同一判断，基于最新正文重算修改；有实质分歧则交付待决段落 |
| Save Assets | 实验根、协议或配置、实际输入及运行产物 | 返回可解析的版本、路径和清单。检查器核对文件与摘要；缺少原始输出时标注证据缺口。Git 证据已保存、Notion 写入失败时，恢复从追加记录继续，沿用原 Run |

日常读取从相关 Page 开始，需要细节时查询 Records，再沿引用读原文或 Git。首版采用 Notion 视图、主题和引用查询。未来若出现可复现的漏检，再评估检索索引；分片中需保留所属 Record ID 与原文位置。

## 4. 用原案的例子走通一次

以下 R 编号与情境仅示意业务行为。

1. **首次阅读 UniDataAgent。** R-001（Source）定位论文版本及原文段落，R-002（Interpretation）引用 R-001，说明研究者如何理解本体辅助机制，并标出论文未披露的细节。
2. **做一次重实现比较。** research-experiment 先界定比较能回答什么。运行结束后，Git 保存协议版本、运行清单、逐题评分和分母。R-003（Experiment）引用 R-001、R-002 和对应 Git 证据，解释观察与替代解释。
3. **根据结果重新阅读。** R-004（Interpretation）引用前三条，具体指出哪句话需要收窄、哪些问题这次比较仍然无法回答。R-002 继续呈现首次阅读时的理解。
4. **决定是否改专题页。** 假设旧页写有“本体检查通过即可判断回答正确”，而新材料只支持规则覆盖范围内的检查，可将该句改为“通过表示本轮已编码的规则得到满足；业务答案正确性仍需独立评价”，并在句后引用 R-003、R-004。若旧页已经准确表达这一边界，此次交付到 R-004 即可。

## 5. 从四个旧 Skill 迁移

| 旧构件 | v2 落点 | 迁移时要保留的信息 |
| --- | --- | --- |
| research-explore、research-review | research-knowledge 下的阅读与综合两种工作方式 | 原文定位、反例、来源独立性、路线调整的依据和授权 |
| research-experiment | 同名 v2 实验入口 | 方法设计和实施评价；将“关联 Claim”改为“说明实际检验的问题或准备作用” |
| research-assets | 同名 v2 资产整理入口，写入约定由共享知识规范承接 | v1 模板与检查器保存在提交 `3d2e09a`；新记录使用 Records |
| Overview、Claim、Decision | 现行内容综合为 Page；有独立历史价值的假设、决策或阶段分析成为 Research Note、Design 或 Synthesis | 发生日期、原文位置、当时证据与实际决定；待决方案仍是待决 |
| Paper、独立简报 | 同版本论文复用 Source；独立解读按需形成 Interpretation | DOI 或原始 URL、版本、简报定位、当时已核对的范围 |
| Experiment、Evidence、Run | 可读分析进入 Experiment 或 Synthesis，Run、原始输出、冻结清单保留在 Git | 失败、负面结果、统计分母及证据位置；已有分析可以合并承接 |
| Registry、aliases、不可变快照 | 旧索引作为迁移查找材料；固定历史路径继续可解析 | 保存旧路径与新链接对照。快照内的历史路径按原提交解释 |

**先验证一条链，再切换项目入口。**

1. **规范与试点。** 写三个新入口和共享规范，在一个课题建立 Records 与一个真实专题页。挑选一篇有多次解读的论文、一项有既存 Run 的实验和一条旧决定。以旧提交、路径、章节为迁移键，在一次性对照表记录去向、原始日期、核实范围和未迁原因。历史导入标明是否复核。
2. **实验工具解耦。** v1 的 `freeze` 同时检查整个旧资产库、要求非空 claims/hypotheses/inputs，并生成 SHA-256 快照。给 v2 设计项目相对的 `freeze <experiment-dir> <version>` 和 `check <experiment-dir>`，复用快照、校验和、禁止覆盖的逻辑。新冻结检查实施对象、输入清单及当前协议的适用判据。仍需 v1 命令的项目可使用独立检出的旧版本。历史实现与运行契约分别位于提交 `3d2e09a` 的 `research-assets/scripts/manage_assets.py` 和 `research-assets/references/experiments-and-history.md`。
3. **端到端演练。** 用试点材料按下表验收。迁移前后抽查旧位置能否定位同一文件、关键引文能否回到同一原文、统计能否回到相同 Run。试点至少包含一次失败或未决材料，防止迁移只保留正向结果。
4. **逐项目切换。** 验收通过后更新目标项目 AGENTS.md 和本仓库 README 的路由。以课题为批次迁移，重跑时先查对照表及目标条目。只有得到完整承接的材料才进入历史归档；试点有缺口时该课题继续走旧入口。首版不要求搬动已有实验目录。

## 6. 首版验收

| 给定场景 | 可观察的通过条件 |
| --- | --- |
| 同一版本论文被读两次，第二次修正第一次的解释 | 一个 Source、两条可分别打开的 Interpretation；后者引用前者，首次解读原文保留 |
| 用户只要求实验设计 | 交付协议或设计，说明输入与判据；运行目录里没有因这次请求产生的 Run |
| 一次运行失败，重试成功 | 两次尝试分别可定位；Record 说明哪次进入统计及原因，能回查错误日志 |
| 同一观察已被专题页覆盖 | 可独立读取新增 Record；比较更新前后的专题正文，未产生重复结论 |
| 两份解读来自同一份证据且存在争议 | 综合说明共同来源、冲突位置与待判条件；重要判断旁可直接打开相应记录 |
| Notion 写入响应丢失，随后恢复 | 按本次内容核实已写到哪一步；恢复后只有一条完整目标记录，Git 中原 Run 只执行一次 |
| 从旧资产导入后重跑同一批次 | 旧路径能查到新链接，导入时间与研究发生时间可区分，未核实材料保留原核实范围 |
| 读者从专题页追问“这句话凭什么成立” | 可逐级定位具体 Record、统计输入、Run、原始输出与执行版本；缺失的环节明确标出，页面结论与证据范围相称 |

**建议首批交付**是三个入口、一份共享知识契约、一个 Records 库、一个专题页，以及一条可复查的既有实验证据链。达到上述条件后，再把同一套设计推广到其他研究主题。
