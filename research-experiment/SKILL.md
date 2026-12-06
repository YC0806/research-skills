---
name: research-experiment
description: Research Skills v2 系列的实验入口。用于设计、审查、运行研究实验，复现方法，诊断失败或重算指标，可直接保存本次实验结果。跨来源研究判断归 research-knowledge，已有报告与证据链接的整理归 research-assets。
---

# 研究实验设计、执行与评价

从请求指定的阶段开始。先辨明本次要复现的方法、准备的基线、待区分的解释或待分析的既有运行。用项目 AGENTS.md 定位工程仓库及实验根；可直接接收研究者的协议、数据或运行清单。准备性工作写明它为哪个问题提供什么条件，无须建立 Claim 对象。

| 当前任务 | 按需读取 | 交付 |
| --- | --- | --- |
| 只做设计、审查协议 | [设计与协议](references/design-and-protocol.md) | 可区分的观测、方法、可执行步骤与关键缺口。仅设计到此交付 |
| 实施、运行、诊断或分析 | [实施与评价](references/implementation-and-evaluation.md) | 实际实施范围、核验结果、偏离及证据支持的判断；已有输出可直接分析 |
| 固定协议、保存或核对 Run | [运行证据](references/run-evidence.md) | 可定位的协议或探索配置、实际运行清单、原始输出与分析版本 |

保存资产或写入知识空间时，遵循[共享知识规范](references/knowledge-contract.md)。实际启动后才产生 Run。正式比较先固定协议与输入；探索试跑记录实际配置和探索性质。设计请求本身不授权运行。

归档结果时先核对 Git 或受管理存储中的证据，再追加 Experiment Record。交付实际执行范围、观察、估计、局限和可追溯位置。跨实验综合或路线选择可基于上述材料与记录链接继续；已安装 `research-knowledge` 时可由它接续。

本次实验的运行清单、结果及记录由本入口保存。若还需整理往期实验报告或修复 Wiki 引用，可将这项整理工作及已有记录链接交给 `research-assets`。
