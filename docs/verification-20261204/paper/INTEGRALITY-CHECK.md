# §2.1 与 §11.17 的格指数、两次嵌入及高度见证

§11.17 的混合 Gram 行列式可以在同一复基上计算。对于固定的 $(\ell,\iota)$，两次整性检验用同一个扭曲 $\vartheta_\iota$ 和同一个复数 $d_\iota=d(\vartheta_\iota)/d(1)$，允许使用不同的局部重组矩阵。全体有限处共用的高度见证是平凡扭曲下的行列式 $\det G_1$。它直接见证的族包含因子 $(d_\iota\bar d_\iota)^{D-n}$。除掉该因子还要乘上 §11.16 提供的另一个高度见证。以下给出这些结论的计算和所用的上游条件。[指数的定义][index] · [补全向量的三条性质][inputs] · [原文的行列式论证][last]

## 1. 指数允许怎样重组

设 $y=(y_1,\ldots,y_n)$。§2.1 先选一族实数 $e_\ell$，要求每个有限素数集 $T$ 都满足 $\sum_{\ell\in T}e_\ell\le\delta$。随后，对每个素数 $\ell$、每个域嵌入 $\phi:\mathbb C\hookrightarrow\mathbb C_\ell$ 和每个导子素于 $\ell$ 的允许扭曲 $\vartheta$，才选
$$
U_{\ell,\phi,\vartheta}\in M_n(\mathcal O_\phi),\qquad
|\phi(\det U_{\ell,\phi,\vartheta})|_\ell\ge e^{-e_\ell},\qquad
\sum_j U_{ij}\Theta_\vartheta y_j\in\mathcal L_{\vartheta,\phi}\quad(1\le i\le n).
$$
这里 $\mathcal O_\phi=\phi^{-1}(\mathcal O_{\mathbb C_\ell})$，且 $|\ell|_\ell=\ell^{-1}$。若 $e_\ell>0$，行列式可以是非单位。下界保证复矩阵可逆。上界 $|\phi(\det U)|_\ell\le1$ 来自元素整性。由于平凡扭曲在每个 $\ell$ 均可用，$e_\ell\ge0$。统一的量是 $e_\ell$；定义给每次局部测试分别选择矩阵。[§2.1 原文][index] · [紧凑版定义][leanindex]

§10.5 给出了定义的一个实际来源。短族来自事先乘了同一个有理数 $u$ 的映射 $P_a=uQ_a$。在固定的 $(\ell,\phi)$ 下，将所选列按平移 $a\in T$ 分组。对每组，令 $B'$ 为已知整子格的方阵，$F$ 由选定的原像列组成，$S'$ 为 $[B'\mid F]$ 的像模的一组基。在整赋值环上，$[(S')^{-1}B'\mid(S')^{-1}F]$ 满射。取目标基的提升和核的一组基作幺模列变换，使上方块成为 $[I\mid0]$。变换后右下块 $U'$ 的列满足 $FU'\in\operatorname{im}B'$，因为每个核向量 $(a,b)$ 都满足 $B'a+Fb=0$。在方阵上计算行列式得
$$
v_\ell(\det U')=v_\ell(\det B')-v_\ell(\det S')\le v_\ell(\det B').
$$
使用行约定时把该块转置即可。于是每一组只付一次 $(\dim C)c_\ell$，组内列的数量不另入指数。将各组对角拼接并从 $v_\ell$ 换为对数绝对值，得到 $e_\ell=|T|(\dim C)c_\ell\log\ell$。这一局部推导以有界行列式损失的满秩子格为前提；原文对应的局部引理甚至在选扭曲之前就给出该子模。[局部引理及前提][local] · [分组重组和指数][recomb]

## 2. 哪些选择在嵌入之前完成

| 对象 | 选择范围及用途 |
| --- | --- |
| $y$ 与补全向量 $z_1,\ldots,z_s$ | 一次在复空间 $W$ 中选定，$s=D-n$。所有扭曲用同一个有序基 $\mathbf v=(y,z_1,\ldots,z_s)$。 |
| $\vartheta_\iota$ 与 $d_\iota$ | 可随 $(\ell,\iota)$ 变化。固定 $\iota$ 后，在 $\iota$ 和 $\iota\circ c$ 两次检验中保持相同，$c$ 为通常的复共轭。 |
| $U_+,U_-$ | 对同一个 $\vartheta_\iota$，分别在 $\iota$ 和 $\iota\circ c$ 选取。行列式下界同为 $e^{-e_\ell}$。 |
| 类代表 | 对同一 $(\ell,\vartheta_\iota)$ 的两次检验，逐类使用同一代表，可使它在 $\ell$ 上方所有处同时为整。不同扭曲的接收空间、水平和类集可以不同。 |
| $w_0=\det G_1$ | 单一非零复数。固定基和平凡扭曲确定 $w_0$，它对所有 $\ell,\iota,\sigma$ 共用。 |

从“逐嵌入可补全”并不能推出上表第一行。这里的依据是 §11.16 实际构造了一个**每个成员均通过全部所需测试**的张成集。限制点 $\omega$、较深主水平和满射 $r_0$ 固定，原文在定义 $r_0$ 后明说它与扭曲无关。第 $j$ 步交换引入 $d_j(\vartheta)$，相乘得到 $d(\vartheta)$。周期恒等式中的 $\alpha$ 对各扭曲相同。非零空间时，用 $r_0$ 的满射性、平凡扭曲提升的单射性及一个反权点形式测试推出 $\alpha\ne0$。[满射的构造][r0] · [交换因子及其高度][d] · [共同常数的非零性][alpha]

具体地，取加大定号群上固定张成集中的短整点形式 $\phi$，先取
$$
\widetilde z_\phi=
\frac{d(1)a_{\rm W}N_{\rm end}}{\alpha d_{\rm Weyl}}\,r_0\phi,
$$
再施以 $|\mathbb G|e_0$ 投影。点测试使用 $C_{\rm W}A_{\rm W}=a_{\rm W}I$，配对两端消去同一 $a_{\rm W}$，从而对每个 $\ell\nmid\mathrm NQ(\vartheta)$ 和每个系数嵌入得到 $[d(\vartheta)/d(1)]\Theta_\vartheta z_\phi$ 的整性。这里允许 $\ell\mid a_{\rm W}$，因为先在等式中消去因子，右端剩余的 $N_{\rm end}T_\vartheta$ 已由清分母估计控制。原文另给出平凡扭曲处投影后向量的共轭平方范数上界。投影像张成 $W$，所以在 $W/\operatorname{span}(y)$ 中从这个集合的像取一组基，选回对应的 $s$ 个成员即可。选择发生在任何局部重组之前。[端点清分母][clear] · [坐标测试和投影][tests] · [紧凑版张成集的量词][leancrude]

## 3. 同一扭曲的混合行列式

在高度定义中，$\iota$ 是 $\mathbb C\simeq\overline{\mathbb Q}_\ell$ 的域同构。将它与 $\overline{\mathbb Q}_\ell\hookrightarrow\mathbb C_\ell$ 复合后，$\iota$ 和 $\iota\circ c$ 都是 §2.1 所允许的嵌入。选扭曲命题保证 $\vartheta=\vartheta_\iota$ 的支集避开 $\ell$。因此在第二次测试时仍可将**这同一个** $\vartheta$ 交给指数条件。这里没有使用 $\vartheta_{\iota\circ c}$，也没有使用 $d(\bar\vartheta)=\overline{d(\vartheta)}$ 一类等式。[高度的索引][height] · [所选扭曲的支集][fit]

记 $X_i=\Theta_\vartheta v_i$，$G_\vartheta=(\langle X_i,X_j\rangle)_{ij}$，内积对第一个变量共轭线性。局部重组取
$$
A=\operatorname{diag}(U_-,d_\iota I_s),\qquad
B=\operatorname{diag}(U_+,d_\iota I_s).
$$
$A$ 的各行给出在 $\iota\circ c$ 处整的提升，$B$ 的各行给出在 $\iota$ 处整的提升。§2.1 对矩阵本身的整性要求只用于前 $n$ 个向量。补全块由 §11.16 直接保证重组后向量的整性，$d_\iota$ 自身可有分母。混合内积矩阵为
$$
M_{ab}=\left\langle\sum_i A_{ai}X_i,\sum_j B_{bj}X_j\right\rangle,\qquad
M=\overline A\,G_\vartheta B^{\mathsf t}.
$$

每个类上同时搬移到 $\ell$ 上方所有处的整坐标，第一列族系数的复共轭在 $\iota$ 下为整，第二列族直接在 $\iota$ 下为整。所用 Weyl 配对在指定格上为整，其 Gram 矩阵是在子式乘积整基中展开核多项式的系数矩阵。只知道矩阵有理不足以得出这一结论。最终类稳定子也确实平凡：其秩至多 $2n_m$，水平在标记素处包含于相应主同余子群；原文的迹估计迫使稳定元的迹等于秩，酉性遂迫使其为恒等。于是类和权 $1/|\operatorname{Aut}|$ 等于 $1$。两项合起来给出 $\iota(M_{ab})\in\mathcal O_{\mathbb C_\ell}$ 及 $|\iota(\det M)|_\ell\le1$。[同时搬移的弱逼近][weak] · [坐标格的变换][gauge] · [稳定子和类和归一化][stab] · [整 Gram 矩阵的定义][leangram] · [逐点到类和的整性引理][leanpair]

直接取行列式可得
$$
\det M=\overline{\det U_-}\,\det U_+\,(d_\iota\bar d_\iota)^s\det G_\vartheta,\qquad
|\iota(\overline{\det U_-})|_\ell=|(\iota\circ c)(\det U_-)|_\ell.
$$
两项行列式下界给出 $|\iota((d_\iota\bar d_\iota)^s\det G_\vartheta)|_\ell\le e^{2e_\ell}$。这里先在 $\mathbb C$ 中取 $d_\iota\bar d_\iota$，再映到 $\ell$ 进域。例如取 $\ell=5$、$d=2+i$，选 $\iota(i)\equiv-2\pmod5$ 的嵌入。$2-\iota(i)$ 是单位，而 $(2+\iota(i))(2-\iota(i))=5$，故 $|\iota(d\bar d)|_5=1/5$，$|\iota(d)|_5^2=1/25$。替换成单一局部范数的平方会改变结论。[原文的两次测试][last] · [紧凑版的同一族、两次矩阵及行列式][leanone]

## 4. 共用见证如何产生，何时要更换

在 $W$ 的一个固定 Petersson 正交归一基中，设 $P$ 的各列为 $\mathbf v$ 的坐标，$K_\vartheta$ 为 $\Theta_\vartheta^*\Theta_\vartheta$ 的矩阵。则 $G_\vartheta=P^*K_\vartheta P$，所以
$$
\det G_\vartheta=|\det P|^2\,\mathfrak z(\vartheta),\qquad
\frac{\det G_\vartheta}{\det G_1}=\frac{\mathfrak z(\vartheta)}{\mathfrak z(1)}.
$$
平凡扭曲的单射性给出 $w_0=\det G_1>0$。这个等式用相同的定义域基；各 $K_\vartheta$ 已将在其各自目标空间中的类和内积拉回 $W$。不同水平的目标空间之间无需另加识别。[平方体积的定义][voldef] · [单射性和归一化][inject] · [原文的换基比值][last]

在无穷处，$\sigma\in\operatorname{Aut}(\mathbb C)$ 可以不和 $c$ 交换。由于 Weyl 矩阵与类权有理，$\sigma(\det G_1)$ 是 $\sigma'=c\sigma c$ 所作用的提升与 $\sigma$ 所作用的提升之间的混合行列式。外幂 Cauchy–Schwarz 不等式、逐个投影后加入补全向量，以及对所有自同构成立的短族体积界给出
$$
|\sigma w_0|
\le\big(\mathcal V_{\sigma'}(\mathbf v)\mathcal V_\sigma(\mathbf v)\big)^{1/2}
\le e^{\,A_0},\qquad A_0=V_{\rm up}+s(x_1^2b^2+x^{99}).
$$
这个统一上界还蕴含 $w_0$ 是代数数。若 $w_0$ 超越，取包含 $w_0$ 的超越基，令其中 $w_0\mapsto Nw_0$、其余基元不动，可对任意正整数 $N$ 延拓为 $\mathbb C$ 的自同构，与上界矛盾。构造见证时无须额外假定全部提升的坐标代数。[共轭内积的约定][arch] · [外幂估计][last]

令 $Z_\iota=\mathfrak z(\vartheta_\iota)/\mathfrak z(1)$，$q_\iota=d_\iota\bar d_\iota$。于是前面的有限处不等式**恰好**是 $|\iota(w_0 q_\iota^s Z_\iota)|_\ell\le e^{2e_\ell}$。在 §11.1 的高度定义中取 $(w_0,A_0,E_\ell=2e_\ell)$，每个有限集的和界保证 $\operatorname{ht}(q^s Z)\le A_0+2\delta$。§11.16 给出 $\operatorname{ht}(q^{-1})\le4m^2t x^{999}$。若其见证是 $(u,A_1,F_\ell)$，则 $Z$ 的见证可具体取为
$$
(w_0u^s,\ A_0+sA_1,\ 2e_\ell+sF_\ell).
$$
两者的有限处条件逐项相乘即得 $\operatorname{ht}(Z)\le A_0+2\delta+4sm^2t x^{999}$。因此，共用见证没有跨嵌入变化；移去因子时，见证的改变由高度乘法明确给出。$s=0$ 时两个空块和该因子均取 $1$，同样适用。[高度乘法][height] · [逆因子的高度][inputs] · [紧凑版的调用和乘法][leanlong]

## 5. 本项审阅的结论和前提

在上述前提下，从指数和补全族到混合行列式的推导成立。特别检查了局部矩阵的存在量词、同一扭曲的两种系数嵌入、补全族的共同性、格配对的归一化、稳定子以及两个高度见证的乘法。短族的局部格损失、满射 $r_0$、各次周期交换、其乘子高度、平凡扭曲单射性，以及用来消去 $Z$ 的逆平方高度估计，都是实质性上游结果。本项核对了它们的陈述和接入位置；这些上游结果各自的完整证明以及整篇 GRH 论证的有效性不由此项计算独立确定。[短族局部前提][local] · [补全输入][inputs] · [逆平方高度][inv] · [紧凑版的组装][leanlong]

[index]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L213-L248
[inputs]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/volumes.tex#L693-L709
[last]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/volumes.tex#L711-L764
[height]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/volumes.tex#L4-L44
[voldef]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/volumes.tex#L48-L60
[inject]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/volumes.tex#L665-L678
[arch]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/volumes.tex#L121-L134
[inv]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/volumes.tex#L680-L689
[local]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/marked-scale.tex#L1463-L1492
[recomb]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/short-comparison.tex#L370-L432
[r0]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/completion-rows.tex#L487-L505
[d]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/completion-rows.tex#L871-L895
[alpha]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/completion-rows.tex#L1079-L1105
[clear]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/completion-rows.tex#L1031-L1062
[tests]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/completion-rows.tex#L1113-L1164
[fit]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/fit-twists.tex#L239-L258
[weak]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/denominators.tex#L394-L423
[gauge]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/short-comparison.tex#L99-L111
[stab]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/spaces.tex#L114-L124
[leanindex]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/compact/src/New/Endgame/ShortAndEnough.lean#L128-L141
[leancrude]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/compact/src/New/Exchange/CrudeRows.lean#L186-L200
[leangram]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/compact/src/Lib/General/Algebra/ZerosCostDegree.lean#L186-L199
[leanpair]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/compact/src/Lib/Adelic/CuspForms/LevelForms.lean#L175-L195
[leanone]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/compact/src/New/Heights/OneDeterminant.lean#L124-L149
[leanlong]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/c6e162c88f4a75319ca395fbaee9b813b6b45d30/project/lean/compact/src/New/Endgame/LongForms.lean#L36-L69
