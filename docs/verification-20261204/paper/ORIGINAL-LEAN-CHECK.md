# 原始 Lean 4.33.1 工程：Dirichlet 零点定理与解析判据

原始工程的右半平面非消失定理使用了**在任意远的幂次窗口上成立的单侧上界**。其被估计量是一个正权有限特征族的平滑 Chebyshev 余项。在公开证明所走的分支里，窗口取为 $[Y,Y^{3/2}]$。紧凑工程的终端改用带辅助二次特征、固定同余类的余项。两条路线的输出都是任意正模数的全部 Dirichlet 特征在 $\Re s>1/2$ 的非消失定理，带主特征在 $s=1$ 的例外。[原始几何输入的组装][topplug] · [原始窗口判据][window] · [紧凑版终端][short-main]

本次在归档仓库提交 `c6e162c88f4a75319ca395fbaee9b813b6b45d30` 下逐份核读模块，在本地将取回的 34 个原始 Lean 源文件计算 Git blob 标识，均与该提交的相应路径相符。原工程工具链为 Lean `v4.33.1`，Mathlib 提交为 `0df444a360eaa60ab8c11dca51a86af692955474`。本文记录源码中的声明、证明调用和推导范围。本次未重编这个原始工程，未运行它的公理打印，也未对这份源码自行导出并作独立内核重放。[工具链][tool] · [依赖锁][manifest]

## 从五个公开定理读回右半平面定理

`Statements.lean` 只导入 Mathlib。令 $N$ 为带有 `NeZero N` 的自然数，$\chi$ 为模 $N$ 的复 Dirichlet 特征。下表按原始 `Main.lean` 的顺序排列。第二项刻意沿用与第一项相同的证明项，第三项是后两项反射论证所需的输入。[题面定义][stat] · [五个出口][main] · [装配模块][wrap]

| 公开定理 | 实际证明项 | 内容 |
| --- | --- | --- |
| `riemannHypothesis` | `rhOfAll` | Mathlib 的 `RiemannHypothesis` |
| `riemannZeta_eq_zero_re` | `rhOfAll` | 若 $\zeta(s)=0$，$s\ne1$，且 $s$ 不是 $-2,-4,\ldots$，则 $\Re s=1/2$ |
| `LFunction_ne_zero_of_half_lt_re` | `allChi` | 若 $\Re s>1/2$ 且 $\chi\ne1$ 或 $s\ne1$，则 $L(s,\chi)\ne0$。这里的逻辑括号是 $(\Re s>1/2)\land(\chi\ne1\lor s\ne1)$ |
| `LFunction_eq_zero_re` | `claimAll.2.1` | 对任意 $\chi$，若 $0<\Re s<1$ 且 $L(s,\chi)=0$，则 $\Re s=1/2$ |
| `LFunction_eq_zero_re_of_isPrimitive` | `critAll` | 加上 $\chi$ 本原的假设，得到同一开带结论 |

对于第四项，`Claim.prim_zero` 用变模公式剔除非本原特征的有限 Euler 因子。对于 $\Re s>0$ 与素数 $p$，有 $|\chi(p)p^{-s}|<1$，故 $1-\chi(p)p^{-s}\ne0$。若零点位于开带左半边，`Claim.prim_reflect` 用本原特征的完备 $L$ 函数方程，将其送到逆特征在 $1-s$ 的零点，此时 $\Re(1-s)>1/2$。这里反射点是 $1-s$，特征同时取逆；右半边则直接应用非消失。第五项在 `Formalism.VW.critLine` 中对本原特征单独实现这段反射。第一、二项经 `rh_of_every` 把模一主特征的 $L$ 函数换成 $\zeta$，再经 `rh_of_right` 处理非平凡零点。[一般特征与本原化][strip] · [本原反射及模一特化][critical] · [ζ 的右半平面归约][zeta]

## 哪一条调用链提供了非消失

`allChi` 直接使用 `UpperTheory.FinalTheorems.everyCharacter`。沿证明体向下读，可以把几何输入接到旧工程的窗口判据。下表的顺序为从结论反查所依赖的声明。

| 所读声明 | 证明体使用的下一步 |
| --- | --- |
| `everyCharacter`、`everyCharacter_of_row` | 传入 `galoisLocalGlobalStrong_recParameter`，组装局部对应与 `vwin_of_row`，调用 `every_character_of_literature_of_vWin`。[总入口][conclusion] |
| `every_character_of_literature_of_vWin` | 向 `every_character_of_theta_integrals_local_matching` 提供 theta 积分、局部匹配、余体积等输入，其中明确调用 `topCovolSlim2_use_alt_alt`。[文献输入组装][assembly] |
| `every_character_of_theta_integrals_local_matching` | 用 `nonempty_hyps_definite_side_of_closed_bound` 和有限一般线性群的 Green 特征标输入，调用 `every_character_of_green_v_win`。[定号侧与局部匹配][matching] |
| `every_character_of_green_v_win` | 调用 `imprimitive` 与 `zero_free_all_of_green_v_win`。后者以 `la := 3 / 2` 调用 `zeroFreeAll_of_topG`，并用 `supplyChi` 给出各本原特征所需的数据。[实际调用处][topplug] · [补回 Euler 因子][imprimitive] |
| `zeroFreeAll_of_topG` | 对循环层级 `Level.cyc ψ`，把 `level_gm_le_on_family_scales` 给出的算术估计、`formB` 给出的解析判据及窗口的存在性送入 `zeroFreeOn_of_tiedWin_cyc`。[特征层级的组装][topg] · [算术估计接口][scale] · [逐特征窗口][topwin] |
| `UpperTheory.Comparison₂.formB` | `level_family` 给出一个有限特征族 $F$，逐点识别两个余项，并对每个 $\theta$ 识别两边的非消失命题。随后取 $\delta=\mathrm{la}-1$、$C=1$ 应用 `Deduction.zeroFree_of_rpow_window`。[特征族识别][levelfam] · [解析判据调用][formb] |

这一区分关系到复查方法。原树还包含命名较短的 `plugWin`、`plugAll`，其证明体同样出现 $3/2$ 和非本原化；公开定理沿上表进入 `ThirdPlaceSeries/TopPlug.lean` 中的声明。单凭一个模块出现在导入图中，无法判断同型引理中哪一个被实际调用。[并行的组装声明][parallel] · [公开分支上的组装声明][topplug]

## 原始数学导读：从加权素数幂和到无零点

对有限特征族 $F=(\chi_i,a_i)$，形式化定义要求 $a_i>0$，且每个指标满足其模数为一或 $\chi_i\ne1$。令 $\Lambda(n)$ 为 von Mangoldt 函数，令
$$
S_\chi(y)=\sum_{1\le n\le\lfloor y\rfloor}\Lambda(n)\chi(n)\max(y/n-1,0).
$$
若 $\chi\ne1$，则 $G_\chi(y)=S_\chi(y)+yL'(1,\chi)/L(1,\chi)$。若为模一的平凡特征，则 $G_1(y)=S_1(y)-y\log y+(1+\gamma)y$，其中 $\gamma$ 是 Euler 常数。最后取 $G_F(y)=\sum_i a_i\Re G_{\chi_i}(y)$。在旧工程的层级构造中，平凡特征权为一，指定的非平凡特征若出现也取权一，其余非平凡特征的权为 $(3o+1)^{-1}$，其中 $o$ 为该层级的整数参数。Lean 中使用的 `Gm F` 正是此加权和。[平滑和、权和零点定义][family] · [层级权][levelwt] · [两种表示逐点相等][levelfam]

`Deduction.zeroFree_of_rpow_window` 的假设为 $0<\theta<1$、$\delta>0$ 以及固定实常数 $C$ 满足
$$
 \forall Y_0\in\mathbb R\quad\exists Y\ge Y_0\quad
 \forall y\in[Y,Y^{1+\delta}],\qquad G_F(y)\le C y^\theta .
$$
这里同一个 $Y$ 要覆盖整个闭区间。结论是对每个 $i$ 和每个复数 $s$，只要 $\Re s>\theta$，就有 $L(s,\chi_i)\ne0$。为了推出半平面结论，`level_of_tiedWin` 针对一个给定的 $\Re s>1/2$ 取
$$
\theta=\tfrac12+\tfrac12\min(\Re s-\tfrac12,\tfrac12).
$$
这个选择保证 $1/2<\theta<\min(1,\Re s)$。算术部分选好误差参数后，窗口上的界即可应用到该点。[幂次窗口][window] · [指数选择][topwin]

这个判据的证明体调用 `windowHyp_of_rpow` 和 `lemmaL`。前者把逐点上界变为窗口上对非负控制函数的加权积分界；换元 $y=e^u$ 后，窗口变为 $[U,(1+\delta)U]$。后者调用 `poleData`，为 $u\mapsto G_F(e^u)$ 的 Laplace 变换提供亚纯延拓信息。定义中的候选极点来自 $\Re\rho>0$ 且存在某个 $i$ 使 $L(\rho,\chi_i)=0$ 或 $L(\overline\rho,\chi_i)=0$。对应极点的留数非零，实极点的留数为正实数；这些性质在 `PoleData` 中分别列出，并由 `poleData F` 构造。随后 `landau_window` 从窗口积分界推出这些极点满足 $\Re\rho\le\theta$。`lemmaL` 对 $\Re s\ge1$ 另用族内的已证非消失，对 $\theta<\Re s<1$ 的假设零点则用上述极点结论导出矛盾。[逐点界到积分界][hyp] · [实变量窗口与极点条件][poledef] · [构造解析数据][pole] · [窗口版 Landau 论证][landau] · [两种实部分支][lemmaL]

## 与紧凑版及英文手稿的对应范围

紧凑版固定于上游提交 `72fead102f663d5c7a407964a13dc0cf9d977207`。在 `New.Main` 中，`eventually_primeError_le_rpow` 对选定的算术数据给出最终成立的点态单侧估计。`New.grh` 从待排除的零点 $\rho$ 出发，取 $M=18480q$，把特征升至模 $M$，在模 $M$ 的指定剩余类 $9240q-1$ 中选辅助素数，向 `entireL_ne_zero_of_primeError_le` 提供所需估计。英文手稿第 3 节也有一条以 $R_q$ 表述的路线：须为可能的零点选 $d$，验证扭曲项在该点不消去未扭曲零点形成的极点，再对最终非负的 $x^{\beta-1}-R_q(x)$ 使用 Landau 引理。原始工程的上述正式接口则直接接收**正权特征族**的**幂次窗口界**。三者可核对最终命题、单侧估计和零点产生极点的机制。要把特定的旧窗口不等式识别为手稿的某一条 $R_q$ 不等式，还需要额外的定义或变换证明，本文未建立这种等价。[紧凑版参数与终端][short-main] · [紧凑版单侧判据][shortcriterion] · [英文手稿第 3 节][paper3]

**复查范围。** 上表从五个公开声明反查到了原始有限特征族的素数幂和和窗口版零点判据。几何端已定位余体积、theta 局部匹配、Galois 行数据的传递位置；本文未逐项复证这些输入背后的全部模块。源码范围核对、特定文件的 Git 内容校验和全工程重新编译是三项不同的结果，仅前两项记在本报告中。

[tool]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/lean-toolchain
[manifest]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/lake-manifest.json#L5-L17
[short-main]: https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh-compact/src/New/Main.lean#L149-L190
[shortcriterion]: https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh-compact/src/New/Endgame/OneSidedCriterion.lean#L28-L40
[paper3]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L644-L693
[stat]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Statements.lean#L3-L16
[main]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Main.lean#L4-L12
[wrap]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Supplements/Kernels/MainTheorems.lean#L7-L16
[strip]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Development/AutomorphicArithmetic/CharacterBoxes/ClaimStrip.lean#L7-L73
[critical]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Formalism/GammaFactorNonvanishing/CritLine.lean#L6-L32
[zeta]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Formalism/GammaFactorNonvanishing/RhOfRight.lean#L5-L62
[conclusion]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Development/AutomorphicArithmetic/CharacterBoxes/MainConclusion.lean#L7-L14
[assembly]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Development/AutomorphicArithmetic/ThetaCorrespondence/ThetaPairLifts/ThirdPlaceSeries/EveryCharacterOfLiteratureOfVWin.lean#L810-L813
[matching]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Development/AutomorphicArithmetic/ThetaCorrespondence/ThetaPairLifts/ThirdPlaceSeries/SiegelEisensteinSecondTermHypotheses.lean#L69-L73
[topplug]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Development/AutomorphicArithmetic/ThetaCorrespondence/ThetaPairLifts/ThirdPlaceSeries/TopPlug.lean#L12-L18
[imprimitive]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Development/AutomorphicArithmetic/CharacterBoxes/Imprimitive.lean#L5-L35
[topg]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Development/AutomorphicArithmetic/CharacterBoxes/ZeroFreeAllOfTopG.lean#L26-L36
[scale]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Development/AutomorphicArithmetic/PrimitiveCosets/LevelGmLeOnFamilyScales.lean#L26-L32
[topwin]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Formalism/SharpRestriction/RamificationFrobenius/TotientGaloisClasses/TopWin.lean#L68-L92
[levelfam]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Development/AutomorphicArithmetic/PrimitiveCosets/LevelFamily.lean#L26-L51
[formb]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Development/AutomorphicArithmetic/PrimitiveCosets/Imports.lean#L8-L18
[parallel]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Development/AutomorphicArithmetic/CharacterBoxes/EveryCharacter.lean#L7-L18
[family]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Development/AutomorphicArithmetic/DedekindLFunctions/CharFamily.lean#L10-L46
[levelwt]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Formalism/SharpRestriction/RamificationFrobenius/TotientGaloisClasses/ExplicitFormulaErrorOfHostConditions.lean#L23-L42
[window]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Development/AutomorphicArithmetic/DedekindLFunctions/LandauTheorems/ZeroFreeOfRpowWindow.lean#L11-L14
[hyp]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Development/AutomorphicArithmetic/DedekindLFunctions/LandauTheorems/WindowHypOfRpow.lean#L12-L59
[poledef]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Development/AutomorphicArithmetic/DedekindLFunctions/LandauZeroFreeCriterion.lean#L9-L30
[pole]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Development/AutomorphicArithmetic/DedekindLFunctions/LandauTheorems/poleData.lean#L248-L401
[landau]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Development/AutomorphicArithmetic/DedekindLFunctions/LandauTheorems/landauWindow.lean#L83-L167
[lemmaL]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/original/src/Development/AutomorphicArithmetic/DedekindLFunctions/LandauTheorems/lemmaL.lean#L13-L23
