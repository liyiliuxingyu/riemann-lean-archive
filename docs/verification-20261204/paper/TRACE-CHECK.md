# 第 6.2 节的投影、迹与目标空间非零性

固定英文稿 `6aef966fdad559c5bc53141cf3820cbfb8985e44`。第 6.2 节实际计算的是列空间 $C$ 上的普通迹，归一化发生在 Poincaré 映射 $Q$ 上。记 $d_c=\dim C$，$R$ 为到目标空间 $W$ 的正交投影。原文得到 $\operatorname{tr}(P^*RP)\ge (1-5b^{-4})d_c>0$，故 $D=\dim W>0$。以下复算这一推论的归一化和误差来源。再把同一估计写为迹范数不等式，还能直接核实 $D\ge(1-5b^{-4})d_c$。两条结论都以第 6.1 节的局部能量估计和有限处的相位估计为输入。[公式 (17) 的展开](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/spanning.tex#L105-L141) · [§6.2 原文](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/spanning.tex#L261-L390)

## 1. 两个体积因子怎样消去

设 $K(g)$ 为主层级核，$\nu>0$ 为类幺幂格的余体积，$\mathsf S$ 为 Bessel 子群，$\mathsf T$ 为其补集。原稿按 $A(s)=A_{\mathsf S}(s)+A_{\mathsf T}(s)$ 分开积分，$s$ 是有限群 $\mathbb G=K_f/K(g)$ 的元素。取内积对第二个变量线性。由 (17)，

$$
(Q^*\rho(s)Q)_{a,a'}=\operatorname{vol}(K(g))\,\overline{A(s)_{a,a'}},
\qquad
P=\frac{Q}{\sqrt{\operatorname{vol}(K(g))\,\nu}},
\qquad P^*\rho(s)P=\nu^{-1}\overline{A(s)} .
$$

第一式的有限处交集要么为空，要么是整个 $K(g)$ 陪集，故取到的是该陪集的体积。再看 $s=1$ 的子群项。投影到定号分量 $H_0$ 后必须同时有相同的列类和该类的恒等自同构；余下有理点正好是类幺幂格。将第二个截断函数在该格上求和得到一，第一截断函数沿幺幂方向积分得到 $\nu$，其余积分是 Bessel 坐标的正交关系。因此 $A_{\mathsf S}(1)=\nu I_C$，在 $P^*P$ 中的贡献恰为 $I_C$。矩阵中的横线是逐元共轭，取两列配对时由 Hermitian 对称性出现。对 Hilbert–Schmidt 范数及普通迹的绝对值没有影响。[子群主项](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/spanning.tex#L316-L335) · [实处 Bessel 坐标的归一化](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/real-cell.tex#L448-L467)

## 2. 有限群幂等元在单位元处的系数

设 $e^{(j)}$ 为标记素数 $g_j$ 上保留良好元组的中心正交幂等元，$x_j=1-e^{(j)}$，$j=0,1$。群代数使用计数卷积，单位为单位元处的点质量。若 $x=x^*=x^2$，则 $(x^**x)(1)=\sum_t|x(t)|^2=x(1)$。正则表示中乘以 $x$ 的迹为 $|\mathbb G_j|x(1)$，故 $x_j(1)$ 是排除部分在正则表示中的比例。

复核式 (21) 的数值。令 $q=g_j$，若平方自由标号的不可约因子次数为 $d_i$，则 $\sum_i d_i=r$。将原稿引用的 Green 次数公式除以有限一般线性群的阶，得到该标号在正则表示中的比例

$$
\frac{(\dim\tau)^2}{|\mathrm{GL}_r(\mathbf F_q)|}
=q^{-r}\frac{\prod_{a=1}^r(1-q^{-a})}{\prod_i(1-q^{-d_i})^2}
\ge q^{-r}(1-r/q).
$$

禁用的一次因子至多 $1+M_\omega$ 个，包括零根。含重因子的首一多项式数至多 $\sum_{1\le d'\le r/2}q^{d'}q^{r-2d'}\le rq^{r-1}$。所以每个因子的坏比例至多 $(1+M_\omega+2r)/q$。另一方面，$\mathbf F_{q^r}^\times$ 中生成元的 Frobenius 轨道均长 $r$，给出 $\varphi(q^r-1)/r$ 个本原标号。利用 $n/\varphi(n)\le 1+2\log n$，以及 $(1-r/q)(q^r-1)\ge q^r/2$，每个因子分给本原标号的比例至少为 $p=1/(2r(1+2r\log q))$。各因子在直积的正则表示中独立，故

$$
x_j(1)\le f(1+M_\omega+2r)/q+(1-p)^f .
$$

第 4 章给出 $q\ge b^{10}$，且 $f,M_\omega,r$ 随 $x$ 至多多项式增长，故第一项最终至多为 $b^{-9}$。由 $f\ge x^{11}$、$r\le3x^5$ 和 $\log q\le11x^\varepsilon$ 得 $fp\gg x^{1-\varepsilon}\ge9\log b$（最终成立），第二项也至多为 $b^{-9}$。从而 $x_j(1)\le\tfrac12b^{-8}$。此步使用普通正则表示的重数，并未假定良好元组在自守空间内已经出现。[标号、计数和式 (21)](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/spanning.tex#L263-L314) · [Green 原文，第 8 节定理 14](https://www.ams.org/tran/1955-080-02/S0002-9947-1955-0072878-2/S0002-9947-1955-0072878-2.pdf)

## 3. 从局部能量到式 (22)

记 $\bar{\mathsf S}$ 为 Bessel 子群整点在 $\mathbb G$ 中的像。对支撑于第 $j$ 个因子的中心自伴幂等元 $x$，令 $F_x=x*(A_{\mathsf T}/\nu)$。$F_x(1)$ 是 $P^*\rho(x)P$ 中补集项的逐元共轭。这里需要子群平移下的协变性。原文在每个列类上选有理代表，将 $s\in\bar{\mathsf S}$ 的作用写作列类置换、Bessel 坐标的酉变换和模一相位。由于 $x$ 为中心元，卷积求和中的共轭重排不变，遂得 $\|F_x(s)\|_{\rm HS}=\|F_x(1)\|_{\rm HS}$。

$\Omega_{1-j}$ 只限制另一标记素数处的分量，是第 $j$ 个因子的完整纤维之并。因此该集合上的计数 $L^2$ 空间在第 $j$ 因子左平移下不变，左卷积 $x$ 是正交投影。把无穷处和有限处的能量细节集中在局部输入 (18) 后，有

$$
|\bar{\mathsf S}|\,\|F_x(1)\|_{\rm HS}^2
\le\sum_{s\in\Omega_{1-j}}\|F_x(s)\|_{\rm HS}^2
\le\sum_{s\in\Omega_{1-j}}\|A_{\mathsf T}(s)/\nu\|_{\rm HS}^2
\le b^{-12}|\bar{\mathsf S}|d_c .
$$

消去 $|\bar{\mathsf S}|$ 得 $\|F_x(1)\|_{\rm HS}\le b^{-6}\sqrt{d_c}$。按正交列基 $(u_a)$ 使用 Cauchy–Schwarz，有 $\sum_a\|F_x(1)u_a\|\le b^{-6}d_c$。取群代数单位 $x=1$ 并用第 1 段的主项，得

$$
\sum_a\|(P^*P-I)u_a\|\le b^{-6}d_c\le b^{-4}d_c ,
$$

即式 (22)。这一推导所需的是补集项在 $\Omega_{1-j}$ 上的能量。仅取总能量或单个群元上的值，不能直接复原上述消去 $|\bar{\mathsf S}|$ 的步骤。[局部能量 (18)](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/spanning.tex#L170-L185) · [卷积估计](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/spanning.tex#L337-L359)

## 4. 有限处相位的概率归一化与失迹

在 $x=x_j$ 时，子群项一般有非零的迹。原稿对 $H_0$ 上能贡献迹的类自同构使用另一标记素数处的自由性。在该素数上其约化是单位元。此处单独使用一层标记也足以说明这一点：减去秩的迹若非零，其绝对范数至少为 $g_{1-j}^f$（在全部 $f$ 个所选素位可整除），而无穷处酉性给出上界 $(2k)^{2f}$，与 $g_{1-j}>(2k)^2$ 矛盾。因此只留下幺幂子群的相位。原稿将这部分迹写成对各列的相位和，且可在该标记因子上取共轭平均，因为 $x_j$ 是中心元。[原稿的相位和](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/spanning.tex#L361-L376)

附录中 $K$ 为标记处整群、$K_1$ 为约化核、$M$ 为原 Haar 测度。将附录的相位函数记为 $\chi_g$，对 $t$ 的任意提升 $k_t$，其概率平均为
$$
\phi_t=M(K)^{-1}\int_K\chi_g(yk_ty^{-1})\,dM(y).
$$
由于 $K_1$ 正规且相位右 $K_1$ 不变，该平均在 $k_tK_1$ 上为常数。若 $\kappa(K)$ 表示用未归一化 $dM$ 在内外两层作积分的模平方，则这些互异陪集的总贡献恰为 $M(K_1)M(K)^2\sum_{t\in\mathbb G_j}|\phi_t|^2$。附录的共轭平均界给出 $\kappa(K)\le2M(K_1)M(K)^2$，所以 $\sum_t|\phi_t|^2\le2$。这一步核实了两个 Haar 因子的幂次，避免将未归一化积分直接当成概率平均。[有限处共轭平均的估计](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/finite-cell.tex#L495-L559) · [该估计换算成相位平方和](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/local.tex#L229-L257)

结合第 2 段的 $\sum_t|x_j(t)|^2=x_j(1)$，每列的相位和绝对值至多 $\sqrt{2x_j(1)}\le b^{-4}$。子群项的迹绝对值因此至多为 $b^{-4}d_c$。对补集项使用第 3 段的列范数和，得到同一上界。两个坏投影 $X_j=\rho(1-e^{(j)})$ 可交换，
$$
I-R=X_0+X_1-X_0X_1\le X_0+X_1 ,
$$
因为 $X_0X_1$ 也是正交投影。两部分、两个标记素数的界合起来给出 $0\le\operatorname{tr}(P^*(I-R)P)\le4b^{-4}d_c$，即式 (23)。

## 5. 可直接核实的维数推论与依赖边界

由 (22)，$|\operatorname{tr}(P^*P)-d_c|\le b^{-4}d_c$。减去 (23) 得 $\operatorname{tr}(P^*RP)=\|RP\|_{\rm HS}^2\ge(1-5b^{-4})d_c$。列类至少有单位类，每一实处的系数空间维数 $\binom{k-1+a_{v,1}}{k-1}\ge1$；在原稿的非零 Bessel 向量及正交归一化下，$d_c>0$。所以 $b$ 充分大时 $RP\ne0$，从而 $D>0$。普通迹本身不等于 $\operatorname{rank}(RP)$。若要得到维数的定量下界，可以从同两个输入再推一步。

记 $\|\cdot\|_1$ 为奇异值之和。对任意算子 $T$，由秩一分解 $T=\sum_a(Tu_a)u_a^*$ 有 $\|T\|_1\le\sum_a\|Tu_a\|$。由 (22) 以及 $P^*(I-R)P\ge0$，得到
$$
\|I-P^*RP\|_1
\le\|I-P^*P\|_1+\operatorname{tr}(P^*(I-R)P)
\le5b^{-4}d_c .
$$
在 $\ker(RP)$ 上 $I-P^*RP$ 是恒等映射；它为自伴算子，故每个这样的单位特征值对迹范数贡献一。由此
$$
D\ge\operatorname{rank}(RP)\ge(1-5b^{-4})d_c .
$$
这一加强仅用于交叉检验。后文要证明列像占 $D$ 的比例，还需要比较 $d_c$、$D$、总能量和不同平移的像。上式只给出了以 $d_c$ 为基准的下界。

| 环节 | 本次核验范围 |
| --- | --- |
| 展开 (17)、子群主项 $\nu I$、列类协变性 | 按原文的展开、正交性和类作用核对缩放与群代数运算。实处非零 Bessel 向量、周期化的绝对收敛和尖性仍使用附录及 §7 的结果。 |
| 局部补集能量 (18)、有限处相位估计 | 明确取用的子集、符号和测度，并由它们推导 (22)、(23)。附录中逐层积分、开胞计数与尾部控制未在此重新证明。原稿在粗估计处指定取 $w=0$ 以得到 (18)。[粗估计定位](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/local.tex#L122-L148) |
| (19)、(24)、$N$ 处分歧列的选择 | 它们在说明 $D>0$ 之后进入张成比例估计。因此，确认这一步迹为正还不能确认命题 3.2 所需的余维和指数控制。[后续使用处](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/spanning.tex#L386-L456) |
