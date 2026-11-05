# 实验与历史

## 按实验工作区组织

每个实验使用项目根 `exp-<slug>/`，其中 `docs/Plan.md` 登记 Experiment，保留 asset_type、slug、状态及关联记录表；`docs/Design.md`、`docs/Implement.md`、`docs/Result.md` 是支持文档，不新增资产类型。目录名与 Plan 的 slug 一致。旧 `docs/experiments/<slug>/Plan-<slug>.md` 等布局继续兼容，迁移时只保留一个当前入口。

建议布局：`README.md` 为入口；`docs/` 维护四份研究文档；`src/` 维护构建、适配和评价程序；`configs/` 维护模型、提示和参数；`data/` 维护数据说明、清单、划分与输入检查；`ontologies/` 保留版本化本体和其构建快照；`runs/` 保留运行记录及原始输出；`analysis/` 保留版本化统计；`tests/` 保存验证程序；`frozen/` 保存冻结协议。目录按需创建，不生成虚假 Run 或空结果。

跨实验 Overview、Claim、Paper、Evidence、Decision 及索引仍位于 docs/。记录表与 Registry 引用以 docs/ 为基准，例如 `../exp-example/docs/Plan.md`；普通 Markdown 链接相对当前文件。检查器同时发现 docs/ 与同级 exp-* 的协议和运行记录，不递归扫描其他相邻项目或数据依赖目录。

Design 解释研究问题、方法与独立判定；Plan 维护实施计划与协议；Implement 记录实际代码、环境、操作及偏离；Result 为统计与结果入口。实验代码与研究文档由同一项目 Git 追溯，通用外部组件可保留独立仓库。代码和配置只维护一个当前权威位置，产物内允许保留本次构建输入快照并标明身份。

## 协议冻结

区分 exploratory 与 confirmatory。冻结前确定对照、数据隔离、独立评价、指标、预算、异常和停止规则；模板中的 Pending 不算完成。freeze 要求非空 claims、hypotheses、inputs，以及不含 Pending/TODO/TBD 的协议正文。

inputs 为相对研究索引根 docs/ 的文件列表，可包含同级实验内的配置、Design、数据清单、环境和代码版本清单。原始大数据可留在外部，先将精确来源、位置、许可和 SHA-256 写成工作区内 manifest，再冻结该 manifest；不直接将外部任意路径作为输入。目录先转为逐文件清单。

新布局冻结到 `exp-<slug>/frozen/<version>/`，生成 SHA-256 manifest。来源引用仍相对 docs/，快照文件名使用不含父目录跳转的安全路径；同级实验输入按项目相对位置保存在快照 inputs/workspace/ 下。旧布局保持原有冻结位置，不覆盖既有快照。校验检测快照改动，也比较当前协议与冻结版本（仅允许 status、frozen_manifest 改变）。冻结后的实质修订应新建实验协议，通过 Decision 说明替代关系，不退回 draft 覆写。

本地快照用于可重复定位，不代替 Git、签名、备份或公开预注册。

## Run 与原始输出

实际启动后创建 `exp-<slug>/runs/Run-<运行名>.json`，status 为 running / completed / failed / aborted。原始输出放 `runs/<运行名>/`；终态不可覆盖，重试新建 Run，失败输出保留。普通构建与软件检查可记录在 Implement，不能伪装成正式实验。

Run 必填 experiment、protocol_version、protocol_manifest、git_commit、config_hash、dataset_snapshot、model_version、seed、timestamp、environment、raw_output_location、raw_output_sha256、exit_status。绑定协议须已冻结且版本一致。running 阶段 exit_status、raw_output_location、raw_output_sha256 可为 null，终态必须补齐。

experiment、protocol_manifest、raw_output_location 仍相对 docs/，可指向 ../exp-<slug>/ 下文件。远程大输出保存位置/哈希 manifest。非模型实验 model_version 记 not-applicable，seed 不支持则为 null 并说明。

git_commit 必须定位实际执行代码的真实提交；本仓库代码记录本仓库 commit 与相对路径，不能只因提交包含研究文档就称其为执行版本。environment 同时记录上游仓库和各自提交，未提交差异保存补丁及哈希。迁入代码保留旧仓库位置、提交和字节校验，不伪造合并历史。

## 结果与统计

`docs/Result.md` 是入口。逐任务评分、聚合表、区间、成本、图表放 `analysis/<分析版本>/`；本体与其原始构建快照放 `ontologies/<本体版本>/`。每份统计定位输入 Run、数据和原始输出哈希、分母与排除项、配置、分析代码路径及提交。重算创建新版本，冻结协议不追加结果，Evidence 只解释已有证据。

迁移时保留原始输出和负面结果字节；修复可变文档的当前链接；旧名称在 Registry-assets.yaml 的 aliases 留下真实路径映射。不可变清单中的历史位置仍是来源记录，另加迁移清单解释新位置，不静默重写原清单。旧独立代码仓库保留为历史出处，当前代码权威位置由 Implement 明确。

## 分析与修订

Evidence 指向真实 Run 或范围明确的文献核查，分别写观察、估计、解释和适用边界。计划变化记录 Decision；目标与核心 Claim 的改变需研究者确认。资产迁移本身不构成新增研究证据或运行。

2026-11-05：研究者确认按根目录 exp-<slug>/ 集中组织文档、代码、数据和产物；替代 2026-11-04 的 docs/experiments/ 布局、带 slug 支持文档命名及“代码必须外部 Git”约定。旧协议与冻结记录继续兼容，不覆写历史运行。
