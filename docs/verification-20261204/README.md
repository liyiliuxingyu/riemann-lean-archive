# 2026 年 12 月 4 日复核记录

## 原始工程和紧凑工程

| 对象 | 本次工作 | 可复核的结果 |
| --- | --- | --- |
| 原始 Lean 4.33.1 精简草稿 | 比较 19,897 对源码的字节，使用固定版 Lean 解析全部 39,794 个导入头，编译导入环境的小型探针、新增的 Gamma 因子真实模块及四份独立证明样本。 | 20,058 个删去的导入均为重复项，首次出现顺序保持。草稿分支完整的 `Main` 构建仍是独立任务。[范围、原始日志与命令](original-pr1/README.md) |
| 紧凑 Lean 4.35.0 | GitHub 工作流从本仓固定源码运行官方 `lake comparator --paranoid`，再比较独立重新导出的两个文件的长度和 SHA-256。 | [运行及阶段状态](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/47248481275) · [实际驱动](../compact-comparator/run.sh) · [此前对 MIT 导出的本地重放](../verification-20261203/README.md) |

原始基线的 175,187 个模块名与公开构建缓存清单逐一相符。已取得 `Main` 缓存文件并复算其 SHA-256。[源码与缓存核验方法](original-cache/README.md) · [本机实测日志](original-cache/run.log)

独立核对三份已发布的编译清单，MIT 两次构建有 175,186 个模块哈希相同，唯一不同的是 `LocModel.olean`。另一发布方的同名模块集合完全一致，对应哈希全部不同。各清单的构建输入和差异范围见[三方清单比较](original-manifests/README.md)。

原始精简草稿的 `ClaimStrip`、`DirichletLZeroSymmetry` 和 `ContinuousConstSMulQuotient` 均已在两个版本用真实项目依赖编译。三个模块中全部 101 个声明在名称、完整类型和宇宙参数上相同，98 个声明的证明项或定义项也相同，另三个恰为 PR 改写的证明。两端均另起 Lean 进程执行 `#print axioms`，结果与编译产物一致。[真实模块编译记录](original-pr1/integrated-modules.json) · [逐声明对照](original-pr1/module-interface-inventory.json)

## 手稿的局部数学审阅

固定英文修订稿和本仓 398 页中文译本的输入版本见[翻译来源表](../natural-language/sources.json)。以下核算使用同一组记号，并分别列明了采用的前提。

- [参数构造与输入的来源](paper/PARAMETER-CHECK.md)
- [§6.2 的迹估计与目标空间正维数](paper/TRACE-CHECK.md)
- [格指数、共轭嵌入与共同的行列式见证](paper/INTEGRALITY-CHECK.md)
- [§11.17 的补全损失及 §3.2 的主项消去](paper/COVOLUME-CHECK.md)
- [§3.3 和 §3.5 的固定模数素数定理、二次扭曲与零点排除](paper/ANALYTIC-CHECK.md)
- [紧凑工程的窗口与五个公开定理的量词](paper/LEAN-CROSSCHECK.md)
- [原始工程的幂次窗口与非消失定理的实际源码路径](paper/ORIGINAL-LEAN-CHECK.md)

在原始形式化的实际证明分支上，单侧估计覆盖任意远处的 $[Y,Y^{3/2}]$ 窗口。紧凑形式化在对数尺度区间内另选取一点，英文手稿则固定第二尺度后使用固定模数的素数定理。各自的量词和解析输入需分别检查。这里的核算验证了所列输入到相应输出的局部推导，全稿独立同行评议仍待完成。

译文 §11.16 两处用词已校正，完整中文 PDF 按最新引言重编为 398 页。[具体勘误](../natural-language/REVIEW-COMPLETE.md) · [PDF](../natural-language/GRH-natural-language-zh.pdf) · [数字和构建核验](../natural-language/build-evidence.json)

附录 E、F 已逐段校对并修订。附录 D 已逐段核对数学片段，另抽核局部跳跃窗口等条件。全书的标题引用已对照实际章节编号。[附录 D](translation/appendix-D-audit.md) · [附录 E](translation/appendix-E-audit.md) · [附录 F](translation/appendix-F-audit.md) · [章引用](translation/heading-references.md)

Lean 内核已分别接受原始和替换 Gamma 因子证明后的 8 个工程声明。两组中 `gammaFactor_ne_zero`、`critLine`、`rh_of_every` 的类型、宇宙参数及公理一致。[CritLine 局部重放](original-pr1/critline/README.md) · [复验脚本和工作流说明](original-pr1/reproduce/README.md)

本仓已触发[使用冻结导入、分别重新编译两端完整 CritLine 源码的工作流](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/47252512225)，该次提交的[交付完整性检查](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/47252512147)已通过。

已在压缩卷恢复原始基线的全部 175,187 个项目模块，逐个确认四类编译文件。固定版 Lake 对 Main 重新散列，返回 0，报告全部 183,893 项作业均为最新。[实测收据与原始日志](original-compressed/evidence/README.md) · [复验方法](original-compressed/README.md)

[完整 CritLine 源码的托管重编](original-pr1/critline/README.md)也已通过；除候选新编译的 GammaFactor 外，双方使用同一批冻结导入。三个出口定理的原始类型、宇宙参数和公理输出逐字一致。[成功运行](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/47254597567)

12 月 10 日已取回首次 Comparator 的[原始运行日志](../compact-comparator/run-47248481275/README.md)。原始基线及候选的[全树缓存对照](exact-trees/evidence/README.md)、候选批次 0000 的[源码重编与冷恢复收据](original-pr1/candidate-batch/evidence-0000/README.md)也已归档。

全书 43 个编号定理类陈述均已逐条对照两种文字的假设、量词和结论。推论 10.5 现明确源端秩，引理 B.8 现写出逐点上界，命题 B.9 已标注原文的绝对积分术语。[逐项表 1–22](translation/theorem-statements-1.md) · [逐项表 23–43](translation/theorem-statements-2.md)

原始候选的十模块 Lake 检查点已在第二台机器、全新的项目目录中恢复。十个模块的 30 个产物 SHA-256 均一致，另对照本机此前编译的十个模块，全部 304 个声明的类型及证明项或定义体一致。[可直接复用的检查点和复验收据](original-pr1/candidate-slice/README.md)
