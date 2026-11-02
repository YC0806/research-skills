# 实验与历史

## 协议冻结

区分 exploratory 与 confirmatory。冻结前确定对照、数据隔离、独立评价、指标、预算、异常和停止规则；模板中的 Pending 不算完成。freeze 要求非空 claims、hypotheses、inputs，以及不含 Pending/TODO/TBD 的协议正文。

inputs 为研究根相对文件列表，包括配置、环境锁文件、数据 manifest 等。远程数据和模型先用本地 manifest 记录精确版本、位置与校验和，再加入 inputs。目录输入先变成逐文件清单。Run 另记 Git commit，不填造版本。

freeze 将协议和输入复制到 experiments/frozen/<slug>/<version>/，生成 SHA-256 manifest。校验检测快照变化，也比较当前协议与冻结版本（仅允许 status、frozen_manifest 字段变化）。已冻结协议实质修订应新建 Experiment，通过 Decision 说明替代关系，不退回 draft 后覆写。

该本地快照用于可重复定位，不代替 Git、签名或只写归档，也不等于公开预注册。

## Run 与原始输出

实际启动后创建 experiments/runs/Run-<描述式运行名>.json，status 为 running / completed / failed / aborted。终态不可覆盖；重试新建 Run。失败也要保留原始日志。

必填 experiment、protocol_version、protocol_manifest、git_commit、config_hash、dataset_snapshot、model_version、seed、timestamp、environment、raw_output_location、exit_status。本版额外要求 raw_output_sha256。绑定的协议必须已冻结且版本一致。

running 阶段 exit_status、raw_output_location、raw_output_sha256 可以为 null；终态必须补齐。raw_output_location 为研究根相对的文件，SHA-256 与实际文件一致；远程大输出保存本地 manifest（包含远程位置和校验和），引用该文件。model_version 对非模型实验明确记 not-applicable；seed 不支持时为 null 并在 environment 解释。

git_commit 要使用真实提交。尚无 Git 时先建立版本管理，不用虚构值绕过复现。冻结工具本身可用于设计草案，但不能由此声称代码已版本化。

## 分析与修订

Evidence 指向实际 Run 或核验范围明确的 Paper，分别写观察、统计、解释、替代解释和适用范围。多份简报不是独立来源，单次提升不是充分证明。

计划变化记录 Decision 的前后差异和依据；目标和核心立场变更保持 proposed，直到取得研究者确认。授权记录真实会话或文档来源。探索数据产生的假设，应通过后续独立数据验证。
