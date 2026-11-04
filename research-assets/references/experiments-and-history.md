# 实验与历史

## 按实验项组织

每个实验使用 experiments/<实验slug>/，内含 Plan-<实验slug>.md、Implement-<实验slug>.md、Result-<实验slug>.md；新建或实质重设计实验另提供 Design-<实验slug>.md，必要时精确引用共享方法设计但仍须展开本实验的判别逻辑。Plan-<实验slug>.md 是 Experiment 结构化资产，保留 asset_type、slug、状态及关联表；Design-<实验slug>.md、Implement-<实验slug>.md 和 Result-<实验slug>.md 是该实验的设计、实施与结果文档，不新增资产类型，不单独进入 Registry，但检查本地链接。

Design 维护研究问题、机制、对照识别、独立真值及结论边界；方法充分性与阶段验收按 research-experiment 的引用规范执行。Plan 维护问题、假设、数据、对照、评价及冻结协议。Implement 维护外部 Git 仓库、提交、环境、配置、实现映射、偏离及复现步骤，源码仍在外部仓库。Result 保留运行结果、统计、表图引用与结果局限；未运行时明确无结果，不预填数字。所有运行和产物从属于该实验，不再按全局 runs/outputs/results 组织。

实验目录可按需增加 runs/、outputs/、statistics/<分析版本>/ 和 frozen/<协议版本>/。Plan 冻结后不追加实施历史和结果，分别写 Implement 与 Result。Result 是入口，底层原始输出和版本化统计独立保存且不能覆盖。

## 协议冻结

区分 exploratory 与 confirmatory。冻结前确定对照、数据隔离、独立评价、指标、预算、异常和停止规则；模板中的 Pending 不算完成。freeze 要求非空 claims、hypotheses、inputs，以及不含 Pending/TODO/TBD 的协议正文。

inputs 为研究根相对文件列表，包括配置、环境锁文件、数据 manifest 等。远程数据和模型先用本地 manifest 记录精确版本、位置与校验和，再加入 inputs。目录输入先变成逐文件清单。Run 另记 Git commit，不填造版本。

freeze 将协议和输入复制到 experiments/<slug>/frozen/<version>/，生成 SHA-256 manifest。校验检测快照变化，也比较当前协议与冻结版本（仅允许 status、frozen_manifest 字段变化）。已冻结协议实质修订应新建 Experiment，通过 Decision 说明替代关系，不退回 draft 后覆写。

该本地快照用于可重复定位，不代替 Git、签名或只写归档，也不等于公开预注册。

## Run 与原始输出

实际启动后创建 experiments/<slug>/runs/Run-<描述式运行名>.json，status 为 running / completed / failed / aborted。终态不可覆盖；重试新建 Run。失败也要保留原始日志。

必填 experiment、protocol_version、protocol_manifest、git_commit、config_hash、dataset_snapshot、model_version、seed、timestamp、environment、raw_output_location、exit_status。本版额外要求 raw_output_sha256。绑定的协议必须已冻结且版本一致。

running 阶段 exit_status、raw_output_location、raw_output_sha256 可以为 null；终态必须补齐。raw_output_location 为研究根相对的文件，SHA-256 与实际文件一致；远程大输出保存本地 manifest（包含远程位置和校验和），引用该文件。model_version 对非模型实验明确记 not-applicable；seed 不支持时为 null 并在 environment 解释。

代码在外部 Git 仓库维护，包括执行系统、适配器、评价器和分析程序。研究资产记录来源与精确版本，不要求复制源码。git_commit 要使用真实执行代码的提交，在 environment 中同时记录仓库 URL 或可获取位置；多仓库执行逐个记录角色、仓库和提交，不能仅用研究文档仓库的提交代替。未提交差异须提交或保存可定位的补丁及校验和。冻结工具本身可用于设计草案，但不能由此声称代码已版本化。

## 运行结果与统计产物

运行结果和统计保留在对应实验的 Result-<实验slug>.md 及其引用产物中：原始输出位于 experiments/<slug>/outputs/<运行名>/，逐任务评分、聚合表、效果量、区间、成本统计及图表位于 experiments/<slug>/statistics/<分析版本>/，Run 位于同实验 runs/。目录按需创建，不生成虚假运行。Result-<实验slug>.md 是普通支持文档，由检查器核对链接，不新增 Result 资产类型。

每份统计定位纳入 Run、原始输出及哈希、数据快照、分母和排除项、分析配置、外部分析代码仓库与 commit。分析重算创建新版本目录，保留旧输出；冻结协议不追加结果。大体积远程产物在 experiments 内保留位置及哈希清单，Run 的输出引用继续遵循既有路径和哈希契约。

Evidence 解释 experiments 中保留的结果和统计，可以引用关键数值，不另维护独立统计真值。外部 Git 管理程序历史，experiments 管理具体运行及分析产物，两者通过精确版本关联。

2026-11-04：研究者明确要求每个实验目录包含 Plan、Implement、Result；据此纠正此前全局按产物类型分目录的解释。代码继续由外部 Git 维护，无新增运行或统计。旧格式资产与冻结记录仍可检查，不覆盖历史。

## 分析与修订

Evidence 指向实际 Run 或核验范围明确的 Paper，分别写观察、统计、解释、替代解释和适用范围。多份简报不是独立来源，单次提升不是充分证明。

计划变化记录 Decision 的前后差异和依据；目标和核心立场变更保持 proposed，直到取得研究者确认。授权记录真实会话或文档来源。探索数据产生的假设，应通过后续独立数据验证。


2026-11-04 命名更新：每项实验的四份文档统一为 Design-<实验slug>.md、Plan-<实验slug>.md、Implement-<实验slug>.md、Result-<实验slug>.md，仍保留在该实验目录。Plan 的 asset_type 仍为 Experiment，不新增类型；检查器兼容旧名并将新名协议冻结到该实验 frozen/。Plan 维护预定工作、候选选型、依赖和验收；Implement 接收已核查能力、已作技术决策、外部代码和真实执行事实，未做的事项不得写成完成。
