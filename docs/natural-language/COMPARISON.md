# 英文手稿、中文稿与 Lean 对照

以英文提交 **6aef966fdad559c5bc53141cf3820cbfb8985e44** 和 Lean 上游提交 **72fead102f663d5c7a407964a13dc0cf9d977207** 为准。此表按 Yui 自然语言审阅的思路记录输入与结论。这里的依赖对照来自本轮直接读稿及查看代码，未执行 Yui Audit A 或 Audit B。

| 节点 | 纸面输入与产出 | Lean 对照及边界 |
| --- | --- | --- |
| P1 选尺度、层级 | §4 选择 $x_1,b,m,r,B,g_0,g_1,N$，给出 $H_N$ 估计。命题 3.1 的整套自守数据和正维数还要看后文。 | [exists_data](../../project/lean/compact/src/New/Data/DataExist.lean) 是数据存在的工程入口，参数实现与纸面叙述不保证逐行一致。 |
| P2 分布恒等式 | §2 引理 2.1 利用 $[-n]A$ 的剩余类及正部截断，得到 $\mathcal R=a[\,{\lvert B\rvert}(R_{q_0}(x)-R_{q_0}(x_1))+{\lvert A\rvert}R_1(x_1)\,]$。 | [Data.remainder_eq](../../project/lean/compact/src/New/Endgame/ShortAndEnough.lean)。对照的是关系和用途。 |
| P3 同一族的两个界 | 命题 3.2 选一族 $y$ 并同时控制独立性、维数、整指数和上界。命题 3.3 应用于这一族，给出下界。原文 §6–11 提供证据。 | [Data.exists_family_covolumeSq_le、Data.integral_forms_long](../../project/lean/compact/src/New/Endgame/LongForms.lean)。 |
| P4 消去共同主项 | §3.2 先补上 $D-n$ 的误差，处理 $h<0$，再消去 $H$，得到 $m\mathcal R\le fa(\log b)^5$。 | [star_inequality](../../project/lean/compact/src/New/Main.lean) 保留维数正性、同一族和指数损失 $2\delta$。 |
| P5 控制第二尺度 | §3.3 固定 $q_0,d$，以算术级数素数定理把 $R_q$ 写成尾积分，在固定 $\log x_1=x^{\varepsilon/6}$ 上得两项小余量。 | 紧凑版的 [eventually_primeError_le_rpow](../../project/lean/compact/src/New/Main.lean) 调用同一文件中所见的窗口引理，另选窗口点。英文稿的固定模数步骤对应可读版 [PrimeNumberTheorem.lean](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/Zeros/PrimeNumberTheorem.lean)。纸面指数 $-1/2+6\varepsilon$ 与紧凑版输出 $-1/2+8\varepsilon$ 不同。 |
| P6 单侧零点判据 | 命题 3.4 和 §3.5 先选一个避开给定零点的二次扭曲，再借最终非负函数和 Landau 引理排除 Mellin 极点。 | [entireL_ne_zero_of_primeError_le](../../project/lean/compact/src/New/Endgame/OneSidedCriterion.lean) 是对应判据接口。 |
| P7 推广与反射 | §3.4 诱导到 $18480q$，额外 Euler 因子在 $\Re s>0$ 无零。函数方程用 $1-\rho$ 反射临界带左侧的零点。 | [New.grh、New.zeros_on_line、New.zeta_zeros_on_line](../../project/lean/compact/src/New/Main.lean) 与 [Statements.lean](../../project/lean/compact/src/Statements.lean)。保留主特征极点例外和非本原特征。 |

## 这批重点核对的地方

- **量词顺序。** 给定模数与候选零点后，先选 $\beta$。扭曲 $d$ 可依赖该候选零点，余项界只要求对每个选定的 $d$ 最终成立，不需要一条对全部 $d$ 统一的阈值。
- **共同主项的符号。** 从 $n\le D$ 不能直接推出 $nh\le Dh$。中文稿保留 $(D-n)(-h)$ 和 $4Dx^{99}$，其中 $D-n\ge0$ 与 $-h\le b^2x^{99}$ 同时使用。
- **常数项与留数。** 部分求和给出 $\int_1^\infty R_q(x)x^{-s}dx=(G_q(s)/s-c_q)/(s-1)$。$c_q=G_q(1)$ 使右边在 $1$ 正则。对实点 $z$ 有 $\beta<z<1$ 时，$z(1-z)>0$。若有真正极点，$R_q$ 变换的留数为正，减进最终非负函数的变换后变为负，这才产生矛盾。复零点处只需留数非零。
- **后续的原格检查。** 英文修订日志列出 §7.4、§7.6、§8.1、§11.11、§11.16、附录 B、D 等具体修正。全译稿采用这份 337 页修订本。共同向量族、格的搬运、稳定子权及层级归一化的定位见[阅读对照](READING_CROSSWALK.md)。

## 各层检验的适用范围

本仓库先前的 [CI](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/45758680116) 成功完成紧凑 Lean 工程全量构建、五出口类型及公理检查。另据 [Andrew Sutherland 的独立复核](https://math.mit.edu/~drew/shortgrh/)，固定上游提交的紧凑版在两台机器均通过 Comparator 的 paranoid 模式，并有多套外部检查器核验。这是外部的 Lean 核验记录。本批未在本仓库再次执行 Comparator，也没有据此把英文稿或中文稿标为全文数学核验完成。
