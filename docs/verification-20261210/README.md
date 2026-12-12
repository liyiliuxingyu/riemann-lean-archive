# 2026 年 12 月 10 日核验记录

从主分支 `52de32c5` 的交接点续作。归档材料沿用原候选和基线的固定提交。新工作流提交为 `a8065bb75e8aa3830094518a1783f4e9fb394ab5`，该提交的[交付完整性检查](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48546471819)已通过。

## Lean 验收

| 对象 | 已取得的证据 | 接续位置 |
| --- | --- | --- |
| 紧凑版 Lean 4.35.0 | 拆分运行由本仓固定源码生成 Challenge（354,827,875 字节）与 Main（5,172,274,528 字节），传输后长度和 SHA-256 均一致。nanoda 两种模式、Lean paranoid、lean4lean、con-leche、con-ron、Lean default 全部接受，Comparator 最终输出 `Your solution is okay!`。[真实日志与固定收据](../compact-comparator/run-48546471916/README.md) | 验收完成。[成功运行](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48546471916) |
| 原始基线和 PR #1 的整棵源码树 | 用同一批已有编译产物重新散列。基线全部 183,893 项作业均为最新，候选有 4,436 个明确报告过期的目标。新编上游后，实际受影响的下游范围还可能变化。[两份日志和原始收据](../verification-20261204/exact-trees/evidence/README.md) | 基线有 175,187 个项目模块，候选有 175,188 个。基线从空项目缓存重编、候选完整 `Main` 集成验收仍待完成。 |
| 原始两版仅导入 Lean 自带库的模块 | 按固定导入清单选出同一组 7 个项目模块。在基线和候选的独立空项目缓存中实际编译，各有 7 个 Built 事件。两端的 7 份 .olean、7 份 .ilean 和 7 份 C 输出逐一相同。[六份原始日志与逐文件收据](original-core/README.md) | 该组源文件在两端相同。涉及改动的核验另见候选批次及全树复验。 |
| 原始候选第 0000 批 | 128 个改动目标及 128 个前置均由源码编译，随后在新路径冷恢复。源码编译和恢复日志涉及同一组 256 个项目模块。八组原生检查点已归档，另行解包的 768 个编译产物实测长度与 SHA-256 均匹配原编译收据。256 份 trace 的依赖键及产物映射匹配，整份 trace 摘要均与原编译时不同。[实物复核](../verification-20261204/original-pr1/candidate-batch/unpacked-0000.md)。[检查点、摘要和收据](../verification-20261204/original-pr1/candidate-batch/evidence-0000/README.md) | 第 0001 批已验收。两批共覆盖 512 个不同项目模块。[运行](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48546471903) · [固定输入](../verification-20261204/original-pr1/candidate-batch/batch-0001.json) |

第 0001 批的 128 个新修改目标与 128 个前置模块均实际编译并在独立目录冷恢复。从上传附件独立解包所得的 768 个编译产物，长度及 SHA-256 全部匹配原编译收据。256 个恢复 trace 的依赖键与产物映射全部一致，整份 trace 字节摘要全部不同。[真实日志、原生检查点与独立复核](../verification-20261204/original-pr1/candidate-batch/evidence-0001/README.md)

**12 月 12 日续验。** [第 0002 批](../verification-20261204/original-pr1/candidate-batch/evidence-0002/README.md)已完成，新增 128 个改动目标和 128 个未改前置，均由源码编译后冷恢复。独立解包的 768 份产物与原编译收据逐一匹配。三批合计 768 个不同项目模块，下一处零基偏移为 384。同日核对了[紧凑版跨作业传输证据](../compact-comparator/run-48546471916/transfer.log)以及两个公开副本的解压摘要。

## 自然语言证明的局部审阅

| 原稿位置 | 本次核算 | 尚需独立核查的前提 |
| --- | --- | --- |
| 31 页导读，算术章第 234 行 | 从上同调长度预算到几何尺寸界还需同族的 `LinkN`。给出了逐项估计、统一常数、实际 Lean 传参及最终误差括号。[导读补正](paper/GUIDE-LINKN.md) | `ConclF` 中给出局部见证的数学构造。 |
| 手稿 §6.2–6.3、§8 | 复算分歧列的秩损失，并证明如何选同一组平移，同时满足秩下界与有限处指数预算。[平移选择与计费](paper/RAMIFIED-COLUMNS.md) | 总能量估计、实处测试函数转移和有限处局部格的存在性。 |
| 手稿 §11.11、§11.16–11.17 | 区分两种满射的域与量词，展开固定实点的四个插值恒等式、加权迹和最后的两区收缩常数。[共同向量族](paper/JOINT-FAMILY.md) | 实周期下界、Poincaré 级数与尖点位移估计。 |
| 手稿附录 A.1 | 复核判别式、特征二的倍点计算、两点求值恢复整系数及分裂处混合导数。[复乘 theta 函数的局部整性](paper/CM-THETA.md) | 潜在好约化、自同态延拓与 theta 乘子公式。下一引理进入非分裂处。 |

固定英文底本为 `6aef966fdad559c5bc53141cf3820cbfb8985e44`。各项均列出源码或原文定位，完整手稿的逐条独立审阅和同行评议尚待完成。
