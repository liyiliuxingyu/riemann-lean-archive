# 素数幂余项如何通向五个 Lean 结论

英文底本取 337 页修订稿（`6aef966f`）。紧凑 Lean 源码取仓库修订 `c6e162c8`，下列证明链的 11 个模块与构建记录所指修订 `c01eb3d7` 中的同名文件逐字一致。本对照的范围是余项的定义、余体积不等式给出的单侧界、排除零点的判据及五个公开声明。自守形式部分以已经证明的余体积上界和下界为输入。[英文底本][E] · [紧凑版证明正文][N] · [公开接口][T]

**关键差异发生在第二尺度。** 英文稿固定 $x_1$，对两个余项分别给出绝对值上界。紧凑版在每个充分大的 $x$ 处重新选 $x_1$，只控制二者的一个带符号线性组合。两条路线分别给出指数 $-1/2+6\varepsilon$（带有系数和余项）与 $-1/2+8\varepsilon$（系数一），均足以满足严格位于 $1/2$ 右侧的零点判据。[英文 §3.3][E3] · [紧凑版窗口及单侧界][N1]

## 1　共同的余项、主项和变量

取 $M=q_0$ 或 $1$。纸面固定 $q_0$ 为 $18480$ 的正倍数，再固定素数 $d\equiv q_0/2-1\bmod q_0$。$d\equiv7\bmod8$，且 $(M,d)=1$。英文用 $R_M(y)$，紧凑版用 `primeError d M y`。逐项对照如下。[英文 §2][E2] · [Lean 定义][P]

| 数学量 | 两侧对应关系 |
| --- | --- |
| 素数幂权 | $\lambda_M(n)=\mathbf1_{n\equiv1\bmod M}\Lambda(n)(1-(n/d))$。`lambdaClass` 包含 von Mangoldt 权与剩余类限制。勒让德符号在 $d\mid n$ 时取零，故 $d$ 的幂仍可能贡献。 |
| 平滑与端点 | 对实数 $y\ge1$，`lambdaSum d M 0 y - lambdaSum d M 1 y` 是 $\sum_{1\le n\le y}\lambda_M(n)(1/n-1/y)$。Lean 枚举至 $\lfloor y\rfloor$，$y$ 为整数时末项权重为零。 |
| 中心化 | 两边都减去 $\log y/\varphi(M)+c_M$，$c_M=\Re G_M(1)$。`logDerivMean` 的分子为全部模 $M$ 特征的「扭曲对数导数减原对数导数」之和再减 $1$。`entireL` 对非主特征取通常的 $L$ 函数，对主特征取消去 $s=1$ 的极点后按解析延拓取值的函数。 |
| 分布恒等式 | 纸面 $A,B$ 对应 `D.tops`、`D.thick`。`Data.remainder_eq` 与引理 2.1 同为 $\mathcal R=a\{\lvert B\rvert[R_{q_0}(x)-R_{q_0}(x_1)]+\lvert A\rvert R_1(x_1)\}$。 |
| 共用余体积不等式 | 对同一独立族代入上下界，正的行维数允许消去共同主项。若 $h$ 为负，先用 $(D-n)(-h)\le4Dx^{99}$ 控制缺少的维数。纸面结果 $m\mathcal R\le fa(\log b)^5$ 与 `star_inequality` 的 `D.logB ^ 2 * D.budget` 一致，因预算等于 $fa(\log b)^3$。 |

分布恒等式由有贡献的剩余类计数推出；它同时约束同一组自守数据上的两个尺度。紧凑版证明把第二尺度替换为窗口点后，才将此恒等式和 `star_inequality` 施于修改后的数据。[英文分布恒等式][ED] · [Lean 分布恒等式][D] · [英文消去主项][ES] · [Lean 消去主项][N0]

## 2　从余体积界到单侧估计的两种证明

固定 $(q_0,d)$ 和 $0<\varepsilon<1/100$。$\forall^{\mathrm{eventually}}x$ 的变量是实数，阈值可随这三个参数而变。初始数据共同满足 $\log b=x^\varepsilon$、$\log x_1=x^{\varepsilon/6}$、$(10^6\log x)^2\le\log x_1$ 以及 $\lvert A\rvert/\lvert B\rvert\le\log b$。[英文命题 3.1][EDat] · [Lean 数据存在声明][LDat]

| 步骤 | 英文稿 §3.3 | 紧凑 Lean |
| --- | --- | --- |
| 解析输入 | 令 $E_M(t)=\sum_{n\le t}\lambda_M(n)-t/\varphi(M)$。固定模数 $Md$ 时，算术级数素数定理给出任意对数次幂的节约。利用 $c_M=\int_1^\infty E_M(t)t^{-2}dt$，有 $R_M(y)=-\int_y^\infty E_M(t)t^{-2}dt$。 | 令 $F(v)=R_{q_0}(e^v)$、$F'(v)=R_1(e^v)$，此处撇号仅区别两个函数。`isPolar_primeError` 提供积分变换、增长及留数条件。`IsPolar.exists_window_sub_mul_le` 用两个函数的矩估计选择窗口点。 |
| 第二尺度 | 保留初始的 $\log x_1=x^{\varepsilon/6}$。取 $B'_0\varepsilon/6\ge3$，得到 $\lvert R_{q_0}(x_1)\rvert,\lvert R_1(x_1)\rvert=O_{q_0,d,\varepsilon}(x^{-3})$。 | 置 $t=10^6\log x$。对充分大的 $t$，每个 $X\in[0,e^t]$ 均有 $u\in[t,t^2]$ 使 $F(u)-XF'(u)\le e^{-t}$。在实际调用中 $X=\lvert A\rvert/\lvert B\rvert$；把数据改为 `D'`，令 $\log x'_1=u$ 并重证尺度条件。对应误差至多为 $x^{-10^6}$。 |
| 最终上界 | 从恒等式解出 $R_{q_0}(x)$，用 $m\ge\sqrt x$、$f=\varphi(q_0)\lvert A\rvert$，得 $\varphi(q_0)x^{-1/2+6\varepsilon}+O_{q_0,d,\varepsilon}(x^{-2})$。这是单侧上界。 | `eventually_primeError_le_rpow` 先用窗口控制上述差，再控制 $f(\log b)^5/(m\lvert B\rvert)$，最后得 $R_{q_0}(x)\le x^{-1/2+8\varepsilon}$。声明的指数 `8 * ε + 2⁻¹ - 1` 就是 $8\varepsilon-1/2$。 |

分布恒等式解出来的第二尺度项是 $R_{q_0}(x_1)-(\lvert A\rvert/\lvert B\rvert)R_1(x_1)$，其中负号使得窗口引理恰能作用。窗口的端点在对数坐标上，$u$ 是 $\log x'_1$。窗口断言的量词顺序是先给 $t$ 和 $X$，再选 $u$；它没有要求同一点分别压低两个余项的绝对值。[英文固定尺度证明][E3] · [窗口引理][W] · [更换数据及指数化简][N1]

## 3　同一个单侧判据如何排除复零点

1. **先固定原模数和候选零点。** 对模数 $q\ge1$ 的任意特征 $\chi$ 及 $\Re\rho>1/2$，取 $M=18480q$，以 $\chi$ 在 $M$ 上的诱导特征进行检验。$a_0=M/2-1=9240q-1$ 的平方模 $M$ 为 $1$，故它是单位类，此类中每个素数均与 $M$ 互素且模 $8$ 等于 $7$。改变层级引入的有限 Euler 因子 $1-\chi(p)p^{-\rho}$ 在 $\Re\rho>0$ 非零。英文从 Euler 因子的非零性转回原特征；`New.grh` 从假设原特征有零点出发，用 `LFunction_changeLevel` 将该零点传给诱导特征。[英文 §3.4][E4] · [Lean 升模][N2]
2. **选出适用的指数。** 英文先取 $1/2<\beta<\min(1,\Re\rho)$，再取 $0<\varepsilon<\min(1/100,(\beta-1/2)/6)$。严格的指数差吸收固定的 $\varphi(M)$ 和较小余项，使 $R_M(x)\le x^{\beta-1}$ 最终成立。Lean 直接设 $\varepsilon=(\min(\Re\rho,1)-1/2)/51$、$\beta=1/2+8\varepsilon$。于是 $0<\varepsilon\le1/102<1/100$、$1/2<\beta<\Re\rho$；上一步的 Lean 估计正好具有所需指数。两边均为每个给定的素数 $d\equiv a_0\bmod M$ 分别取阈值。[英文指数选择][E4] · [Lean 指数选择][N2]
3. **分开扭曲与未扭曲的零点。** 取 $T=|\Im\rho|$。英文 §3.5 与 `exists_entireL_quadTwist_ne_zero` 都允许选一个 $d\equiv a_0\bmod M$，使所有模 $M$ 的特征 $\xi$ 的二次扭曲在 $\Re s\ge\beta,\ |\Im s|\le T$ 同时非零。这一个 $d$ 可依赖 $(M,a_0,\beta,T)$；它供整个有限特征族使用。英文用指定等差数列中的素数定理与例外集计数选素数；紧凑版通过 `zero_density_quadTwist` 和类内素数加权级数的不收敛性落实选择。两者在这个环节得到的非零区域含其边界。[英文 §3.5][E5] · [Lean 选择二次扭曲][Q]
4. **判据使用实轴符号，再排除整个半平面的留数。** 令 $\Phi(s)=\int_1^\infty R_M(x)x^{-s}dx$。英文先在 $\Re s>1$ 计算，Lean 的 `IsPolar` 接口只需从 $\Re s>2$ 验证积分表示；令 $x=e^v$ 即得代码中的 $e^{(1-s)v}\,dv$。其亚纯表达式都是 $\Phi(s)=(G_M(s)/s-c_M)/(s-1)$，$s=1$ 为可去奇点。在 $z\ne1,\ \Re z>0$，留数是所有原特征的零点阶数减去各扭曲零点阶数之和，再除以 $\varphi(M)z(1-z)$。实点 $\beta<z<1$ 的留数非负。若有候选零点 $\rho$，扭曲在 $\rho$ 处的阶全为零，而原特征阶数之和为正，故该留数非零；$\rho=1$ 则由去极点函数在 $1$ 非零直接排除。[英文 Mellin 公式与符号][EM] · [Lean 余项留数][PR]
5. **同一 Landau 论证的两种表述。** 英文取最终非负函数 $x^{\beta-1}-R_M(x)$，用其积分变换在实收敛横坐标的奇性与留数符号矛盾，得到 $\Re s>\beta$ 内全纯。`IsPolar.landau` 把最终单侧界和实轴留数的非负性封装成 $\Re\rho>\beta\Rightarrow \operatorname{res}_{\rho}\Phi=0$，实现中在对数坐标选常数 $K$ 构造非负测度。`entireL_ne_zero_of_primeError_le` 用该零留数与上一步的非零留数矛盾。手稿命题 3.4 以 $8\mid M$ 及 $a_0\equiv7\bmod8$ 陈述；代码接口直接要求类内逐素数满足所需同余、互素及最终估计。两者对实际所选 $M,a_0$ 提供相同结论。[英文判据及证明][EZ] · [Lean 判据][C] · [Lean Landau 引理][L]

## 4　五个公开出口与边界

| 公开定理 | 紧凑源码实际调用 | 结论的精确范围 |
| --- | --- | --- |
| `riemannHypothesis` | `New.zeta_zeros_on_line New.grh` | 返回 Mathlib 的 `RiemannHypothesis`。$\zeta(s)=0$ 且 $s\notin\{-2,-4,\ldots\}$、$s\ne1$，则 $\Re s=1/2$；前提无开带限制。 |
| `riemannZeta_eq_zero_re` | `riemannHypothesis` | 用归档的显式谓词重述同一结论。排除集写作 $s=-2(n+1)$，$n\in\mathbb N$。$\zeta(0)\ne0$ 在辅助证明中使用。 |
| `LFunction_ne_zero_of_half_lt_re` | `New.grh` | 对每一正模数 $q$ 和每个 $\chi$，若 $\Re s>1/2$ 且 $(\chi\ne1\lor s\ne1)$，则 $L(s,\chi)\ne0$。非主特征在 $s=1$ 也在范围内。 |
| `LFunction_eq_zero_re` | `New.zeros_on_line New.grh` | 对每个 $\chi$，要求同时有 $0<\Re s<1$ 及 $L(s,\chi)=0$，才推出 $\Re s=1/2$。 |
| `LFunction_eq_zero_re_of_isPrimitive` | `LFunction_eq_zero_re N χ` | 将上一行专用于本原特征。公开类型保留 `χ.IsPrimitive`；证明可直接使用任意特征的较强结论。 |

一般特征的反射先降到本原诱导特征。`LFunction_one_sub_eq_zero` 在 $\Re s\ne0,\ s\ne1$ 给出析取「$\Gamma$ 因子的 Lean 值为零，或 $L(1-s,\chi^{-1})=0$」。Mathlib 将 $\Gamma$ 在极点处的函数值定义为零；在开带内 $\Gamma$ 因子非零。$\chi^{-1}=\bar\chi$，升模的有限 Euler 因子在此也非零，所以 $\Re s<1/2$ 会反射成 $\Re(1-s)>1/2$ 的零点。$\zeta$ 的两个公开出口还覆盖开带之外，代码另用已完成的 $\zeta$ 函数的函数方程、$\zeta(0)$ 和实 $\Gamma$ 因子处理平凡零点。这是从英文定理 1.1 的右半平面结论到两个 $\zeta$ 接口的附加推论。[英文函数方程][EF] · [Lean 一般特征反射][S] · [Lean 单独处理 ζ][N3] · [五项源码][M]

## 5　原始工程中的交叉定位

原始工程和紧凑工程的 `Statements.lean` 给出相同的四种显式谓词；另一个出口直接使用 Mathlib 的 `RiemannHypothesis`。原工程 `Main.lean` 的五个证明依次调用 `rhOfAll`、`rhOfAll`、`allChi`、`claimAll.2.1` 与 `critAll`。原工程 `Formalism.VW.critLine` 对本原特征直接用函数方程，`Formalism.VW.rh_of_every` 把模 $1$ 的非零性交给 `rh_of_right`，后者单独排除 $\zeta$ 的平凡零点。这些节点可以核实端点和出口的数学含义；原工程的中间声明另有命名和组织方式。[原始接口][OT] · [原始五项][OM] · [原始临界线推论][OC] · [原始 ζ 推论][OZ]

原始工程另有可直接核对的幂窗口判据。`Deduction.zeroFree_of_rpow_window` 的假设是 $0<\theta<1$、$\delta>0$，并且对每个 $Y_0$，存在 $Y\ge Y_0$，使每个 $y\in[Y,Y^{1+\delta}]$ 都满足 $G_m(F,y)\le C y^\theta$。它推出 `ZeroFree F θ`。`zeroFreeAll_of_topG` 在其证明中调用 `level_gm_le_on_family_scales` 和 `formB`。公开定理沿 `every_character_of_theta_integrals_local_matching` 进入 `every_character_of_green_v_win`，后者用 `imprimitive` 还原至本原特征，并由 `zero_free_all_of_green_v_win` 以 `la = 3/2` 调用 `zeroFreeAll_of_topG`。同库的 `plugWin`、`plugAll` 另给出同型的组装。请区分三个接口：原工程在任意远处寻找整段受控幂窗口，紧凑版在每个充分大的对数窗口寻找一个合适点，英文稿则评价固定的第二尺度。这里核对了这些节点的类型与调用，尚未建立原工程所有中间数据与手稿各项参数的一一识别。[原始的幂窗口判据][OW] · [原始族上估计][OG] · [公开分支的调用][OP] · [同型组装][OA]

[E]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex
[E2]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L55-L92
[ED]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L142-L157
[EDat]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L330-L346
[ES]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L398-L424
[E3]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L436-L491
[E4]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L493-L513
[EF]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L515-L532
[E5]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L534-L652
[EM]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L649-L694
[EZ]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L374-L382
[M]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/compact/src/Main.lean#L4-L13
[T]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/compact/src/Statements.lean#L3-L16
[N]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/compact/src/New/Main.lean#L117-L204
[N0]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/compact/src/New/Main.lean#L121-L145
[N1]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/compact/src/New/Main.lean#L147-L167
[N2]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/compact/src/New/Main.lean#L169-L190
[N3]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/compact/src/New/Main.lean#L192-L204
[P]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/compact/src/New/Endgame/PrimeError.lean#L23-L39
[PR]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/compact/src/New/Endgame/PrimeError.lean#L66-L110
[L]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/compact/src/Lib/Analytic/Landau/PolarLandau.lean#L84-L109
[W]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/compact/src/New/Endgame/OneSidedCriterion.lean#L38-L99
[C]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/compact/src/New/Endgame/OneSidedCriterion.lean#L23-L36
[LDat]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/compact/src/New/Data/DataExist.lean#L49-L55
[D]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/compact/src/New/Endgame/ShortAndEnough.lean#L84-L99
[Q]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/compact/src/Lib/Analytic/QuadraticTwist/ZeroFreeTwist.lean#L189-L206
[S]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/compact/src/Lib/General/NumberTheory/ZeroSymmetry.lean#L11-L33
[OM]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Main.lean#L4-L12
[OT]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Statements.lean#L3-L16
[OC]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Formalism/GammaFactorNonvanishing/CritLine.lean#L6-L31
[OZ]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Formalism/GammaFactorNonvanishing/RhOfRight.lean#L5-L26
[OW]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Development/AutomorphicArithmetic/DedekindLFunctions/LandauTheorems/ZeroFreeOfRpowWindow.lean#L9-L14
[OG]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Development/AutomorphicArithmetic/CharacterBoxes/ZeroFreeAllOfTopG.lean#L26-L36
[OA]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Development/AutomorphicArithmetic/CharacterBoxes/EveryCharacter.lean#L7-L18
[OP]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Development/AutomorphicArithmetic/ThetaCorrespondence/ThetaPairLifts/ThirdPlaceSeries/TopPlug.lean#L12-L18
