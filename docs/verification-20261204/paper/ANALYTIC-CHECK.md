# 第 3.3、3.5 节的解析数论核算

固定英文稿 `6aef966fdad559c5bc53141cf3820cbfb8985e44`。以下以 §3.2 的式 (11) 为输入，从定义复算固定模数的素数幂余项及其单侧上界，再单独检验命题 3.4 怎样从该上界排除零点。按下述依赖，这两段推导成立。该判断以式 (11) 对每个充分大的实数尺度成立为前提。比较数据的存在性、两条余体积界及其共同适用性，均须由手稿的其他部分证明。[英文原稿及公式定位](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L323-L694)

## 1. 固定模数的常数与余项符号

固定 $q\in\{1,q_0\}$ 及与 $q$ 互素的许可素数 $d$。设 $\chi_d=(\cdot/d)$，令 $S_q(t)=\sum_{n\le t}\mathbf 1_{n\equiv1\pmod q}\Lambda(n)(1-\chi_d(n))$，$E_q(t)=S_q(t)-t/\varphi(q)$。

在模 $qd$ 的单位类中，同时指定模 $q$ 为 $1$、模 $d$ 为 $u$，恰得到一个类。对 $u$ 加权求和，系数总和为 $\sum_{u\in(\mathbb Z/d)^\times}(1-\chi_d(u))=d-1$。于是主项为 $(d-1)t/\varphi(qd)=t/\varphi(q)$。非单位的素数幂只可能来自 $d$ 或 $p\mid q$。前者至多贡献 $\lfloor\log t/\log d\rfloor\log d\le\log t$，后者不能模 $q$ 同余于 $1$。取 $q=1$ 时同样得到主项 $t$。对固定模数应用 Siegel–Walfisz，任意固定 $J>0$ 均有 $E_q(t)\ll_{q,d,J}t(\log t)^{-J}$（$t\ge2$）。这里允许阈值依赖于 $q,d,J$。[原稿 436–452 行](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L436-L452)

逐项积分 $\int_n^y t^{-2}\,dt$ 给出 $R_q(y)=\int_1^y E_q(t)t^{-2}\,dt-c_q$。常数必须同式 (1) 中由对数导数定义的 $c_q$ 核对。令 $D_q(s)=\sum_n\lambda_q(n)n^{-s}$。在 $\Re s>1$，由特征正交性，$D_q$ 等于各扭曲 $L'/L$ 减各未扭曲 $L'/L$ 后的平均。扭曲在模 $d$ 分量上非平凡，未扭曲的一侧则恰有一个主特征。将其 $L$ 替换成 $(s-1)L$ 后，要从平均中扣去 $1/(\varphi(q)(s-1))$；式 (1) 另有 $-1/\varphi(q)$。故

$$
G_q(s)=D_q(s)-\frac{s}{\varphi(q)(s-1)}
      =s\int_1^\infty E_q(t)t^{-s-1}\,dt .
$$

取实数 $s\downarrow1$。在 $t\ge2$ 可用 $C/[t(\log t)^J]$（$J>1$）控制被积函数，在 $1\le t\le2$ 有有界控制。因此 $G_q(1)$ 为实数且等于 $\int_1^\infty E_q(t)t^{-2}\,dt$。式 (2) 中的常数 $c_q=\Re G_q(1)$ 恰好消去这个积分。对 $B>0$ 取 $J=B+1$，可得带符号的恒等式和绝对值界

$$
R_q(y)=-\int_y^\infty E_q(t)\frac{dt}{t^2},
\qquad |R_q(y)|\ll_{q,d,B}\int_y^\infty\frac{dt}{t(\log t)^{B+1}}
=\frac{O_{q,d,B}(1)}{B(\log y)^B}\quad(y\ge2).
$$

这同时解释了式 (13) 绝对值内的尾积分，以及下文的 Mellin 变换在 $s=1$ 处为什么没有极点。[原稿 454–474 行](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L454-L474)

## 2. 同一组数据中的两个尺度

固定 $q_0,d,\varepsilon$，其中 $0<\varepsilon<1/100$。命题 3.1 要求对每个充分大的实数 $x$ 都有一组数据，满足 $\log b=x^\varepsilon$、$\log x_1=x^{\varepsilon/6}$、$m\ge\sqrt x$、$0<|B|$、$|A|/|B|\le\log b$ 和 $f=\varphi(q_0)|A|$。由式 (4) 精确解得

$$
R_{q_0}(x)=\frac{\mathcal R}{a|B|}+R_{q_0}(x_1)-\frac{|A|}{|B|}R_1(x_1).
$$

代入式 (11) 的 $m\mathcal R\le fa(\log b)^5$，第一项至多为 $\varphi(q_0)(\log b)^6/m$。另两项在同一个 $x_1$ 应用式 (13)；取指数 $B_*=18/\varepsilon$，各自为 $O_{q_0,d,\varepsilon}(x^{-3})$。即使乘上 $|A|/|B|\le x^\varepsilon$，仍为 $O(x^{-2})$。因此

$$
R_{q_0}(x)\le\varphi(q_0)x^{-1/2+6\varepsilon}+O_{q_0,d,\varepsilon}(x^{-2}).
$$

对 $1/2<\beta<1$ 先取 $6\varepsilon<\beta-1/2$。将右端除以 $x^{\beta-1}$ 后，两项均趋于零，故命题 3.4 中系数为一的单侧界最终成立。精确量词是对每个许可的 $d$ 存在阈值 $X_d$，对一切实数 $x\ge X_d$ 成立（阈值还可依赖已固定的 $q_0,\beta,\varepsilon$）。一旦选定零点，后面的论证才选 $d$，继而对这个固定的 $d$ 使用单侧界。两个步骤都无需对递增的 $d$ 统一控制 $X_d$。若式 (11) 仅对某个无界的尺度子列成立，则本段只给出该子列上的界，无法供后面的正性论证使用。[原稿 330–346 行](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L330-L346) · [476–513 行](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L476-L513)

## 3. 可同时避开扭曲零点的素数

命题 3.4 的关键是，对固定 $q=q_0$、$1/2<\beta<1$、$T_0<\infty$，在指定同余类中选出同一个 $d$，使所有 $L(s,\psi\chi_d)$ 在 $\Re s\ge\beta$、$|\Im s|\le T_0$ 中无零点。以下复算原稿的异常集和三线估计。每个 $\psi$ 先取其本原诱导特征 $\psi_0$。因其导子与 $d$ 互素，$\psi_0\chi_d$ 本原且非主，导子 $Q\le qd$。补回非本原 Euler 因子时，其在 $\Re s>0$ 内无零点。

1. 令 $T=\sqrt{qX}$，$d\le X$。对 $g_j(u)=u^je^{-\pi u^2}$ 和固定的 $|c(n)|\le1$，将原稿第 561 行的 $\theta_{d,c}(t)$ 模平方展开，再对所有整数 $1\le d\le X$ 求和。交叉项的 Jacobi 符号以 $(nm)_{\mathrm{odd}}$ 为模。若其为平方，则 $nm$ 或 $2nm$ 为平方，可平凡地用 $T^2$ 控制内和。写 $n=av^2,m=aw^2$（$a$ 无平方因子），乘上 $|g_j(nt)g_j(mt)|\ll_\eta t^{-1-2\eta}(nm)^{-1/2-\eta}$ 后，求和由 $\sum_a a^{-1-2\eta}(\sum_v v^{-1-2\eta})^2$ 控制。对 $2nm$ 为平方的情形把 $n$ 换成 $2n$ 即可。另一类的特征非主，用 Pólya–Vinogradov，即使是非本原特征，内和也为 $O(\sqrt{nm}\log(2nm))$。用 $|g_j(u)|\ll_\eta u^{-3/2-\eta}$ 后，这部分为 $O_\eta(t^{-3-2\eta})$。当 $t\ge1/T$ 时，$t^{-2}\le T^2$。两部分相加得到式 (14) 的 $\sum_d|\theta_{d,c}(t)|^2\ll_\eta T^2t^{-1-2\eta}$。
2. Cauchy–Schwarz 给出 $\sum_d|\theta_{d,c}(t)|\ll_\eta \sqrt X\,Tt^{-1/2-\eta}$。乘 $dt/\sqrt t$ 从 $1/T$ 积分到无穷，所得至多为 $O_\eta(T^{2+\eta})$。对 $c=\psi_0$ 与 $c=\mu\psi_0$ 各用一次。两个尾积分之和超过 $T^{2\eta}$ 的指标至多有 $O_{q,\eta}(X^{1-\eta/2})$ 个。指定的素数 $d\equiv7\pmod8$ 满足 $(2/d)=1$，二次互反律把 Jacobi 符号还原为 $\chi_d(n)$，故整数指标上的估计控制所需的素数子集。
3. 对不在异常集的 $d$ 令 $\chi=\psi_0\chi_d$。取该特征的奇偶性 $j$。本原特征的 theta 变换给出 $|\theta_\chi(t)|=(\sqrt Q\,t)^{-1}|\theta_{\bar\chi}(1/(Qt))|$。代入 $u=1/(Qt)$，$dt/(\sqrt Q\,t^{3/2})$ 恰反向变成 $du/\sqrt u$。因此 $0<t<1/T$ 的积分等于 $u>T/Q$ 的尾积分，$Q\le T^2$ 保证它至多为已控制的尾积分。这里 $g_j$ 实值，故 $|\theta_{\bar\chi}|=|\theta_\chi|$；此处只对本原特征的和式使用 theta 变换。
4. 记 $G_j(s)=\tfrac12\pi^{-(s+j)/2}\Gamma((s+j)/2)$，并令 $M(s)$ 为 $\theta_{\mu\chi}(t)t^{s-1}$ 在 $[1/T,\infty)$ 上的积分。在 $1/2\le\Re s\le2$ 的条带内，$F(s)=G_j(s)^2-G_j(s)L(s,\chi)M(s)$ 由这些 Mellin 积分表示，解析并有界。在左边界，$|G_j L|\ll T^{2\eta}$ 且 $|M|\ll T^{2\eta}$，故 $|F|\ll T^{4\eta}$。在右边界，$\sum(\mu\chi)(n)n^{-s}=1/L(s,\chi)$ 绝对收敛，所以 $F$ 等于 $G_j L$ 乘以截掉的 $0<t<1/T$ 积分。由 $\sum_n|g_j(nt)|\ll t^{-1}$，截掉的量为 $O(T^{-1})$；而 $|G_j L|\le\zeta(2)\int_0^\infty g_j(u)u\,du$ 在该边上一致有界。
5. 在 $\Re s=1/2+9\eta$，三线定理中右边界的权为 $9\eta/(2-1/2)=6\eta$。故 $T$ 的指数为 $4\eta(1-6\eta)-6\eta=-2\eta-24\eta^2$；再向右只会下降。取 $0<9\eta<\beta-1/2$。若 $\chi$ 的 $L$ 函数在指定矩形内有零点，则 $F=G_j^2$。在 $1/2\le\Re s\le1, |\Im s|\le T_0$ 上，$|G_j^2|$ 有与 $d$ 无关的正下界，与 $O(T^{-2\eta})$ 矛盾；$\Re s>1$ 用 Euler 乘积。对有限多个 $\psi_0$ 取异常集的并，仍为 $O_{q,\eta}(X^{1-\eta/2})=o(X/\log X)$。固定互素同余类中的素数则有 $\asymp_q X/\log X$ 个，故同一个 $d$ 可同时避开全部异常集。

以上的零点排除只要求高度 $T_0$ 固定。下节令 $T_0=|\Im\rho|$，按待排除的单个零点选 $d$。[原稿 539–648 行](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L539-L648)

## 4. Mellin 留数与单侧正性

令 $q=q_0$，固定上述 $d$。在 $\Re s>1$，$R_q'(x)=E_q(x)/x^2$ 几乎处处，$R_q(1)=-c_q$。由分部积分和第 1 段的 $G_q$ 恒等式，

$$
H_R(s)=\int_1^\infty R_q(x)x^{-s}\,dx
=\frac{G_q(s)/s-c_q}{s-1}.
$$

在 $s=1$ 分子为零，奇点可去。设 $z\ne1$、$\Re z>0$，记 $U_z=\sum_{\psi\bmod q}\operatorname{ord}_z L^\natural(s,\psi)$，$V_z$ 为相应的扭曲阶数之和。由对数导数在零点的留数等于重数，有

$$
\operatorname*{Res}_{s=z}G_q(s)=\frac{V_z-U_z}{\varphi(q)},\qquad
\operatorname*{Res}_{s=z}H_R(s)=\frac{U_z-V_z}{\varphi(q)z(1-z)} .
$$

取 $A(x)=x^{\beta-1}-R_q(x)$，由假设它在某个 $X_d$ 后非负。其变换 $H_A(s)=1/(s-\beta)-H_R(s)$ 在 $\Re s>1$ 等于收敛的积分，且右端将它亚纯延拓至 $\Re s>0$。若积分收敛横坐标 $\sigma_c>\beta$，则 $\sigma_c\le1$，依 Landau 引理，实点 $\sigma_c$ 必为奇点。$s=1$ 已可去。每个实 $z\in(\beta,1)$ 都在扭曲无零区，故 $V_z=0$。若此处真有极点，则 $U_z>0$，且 $H_A$ 的留数严格为负。从右沿实轴逼近这样的收敛横坐标将得到 $H_A(s)\to-\infty$。但 $[1,X_d]$ 上积分在该点附近有界，而其后的积分非负，矛盾。故 $\sigma_c\le\beta$（也包括收敛横坐标为 $-\infty$ 的情形）。积分在 $\Re s>\beta$ 全纯，且由延拓唯一性等于上述亚纯式。

若 $\Re\rho>\beta$ 是一个未扭曲的零点，则为它选取的 $d$ 使 $V_\rho=0$、$U_\rho>0$。因 $L^\natural(1,\psi)$ 非零且 $\Re\rho>0$，留数公式给出 $H_A$ 在 $\rho$ 有真正的极点，与全纯性冲突。这里对实点使用留数的符号，对非实零点只需留数非零。对于 $\beta\ge1$，开半平面中的非消失性直接由 Euler 乘积给出。[原稿 650–694 行](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L650-L694)

对任意原模数 $q$，§3.4 将其特征诱导至 $q_0=18480q$。补入的 Euler 因子在 $\Re s>0$ 内非零。对每个 $\Re\rho>1/2$ 先选 $1/2<\beta<\min(1,\Re\rho)$，即可使用上面固定 $\beta$ 的结论。取模 $q_0$ 的类 $q_0/2-1$，它与 $q_0$ 互素且模 $8$ 为 $7$。临界带内对本原特征再用函数方程，左半带的零点会给共轭特征带来右半带的零点；补入非本原 Euler 因子亦不改变该结论。主特征在 $s=1$ 的极点已在 $L^\natural$ 的定义中处理。[原稿 493–532 行](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L493-L532)

## 经典输入与核查边界

Montgomery 与 Vaughan 的 *Multiplicative Number Theory I. Classical Theory* 中，推论 11.19 给出算术级数中 $\psi(x;q,a)$ 的 Siegel–Walfisz 估计，固定 $q$ 后，其指数型误差蕴含上文任意固定次对数幂的节省。定理 9.18 的 Pólya–Vinogradov 界适用于非主特征，包括非本原者。引理 15.1 采用的 Mellin 权恰为 $x^{-s}\,dx$，条件是局部有界且 Riemann 可积、最终非负，这里 $A$ 连续，满足所需正则性。[Montgomery–Vaughan 原书](https://ndl.ethernet.edu.et/bitstream/123456789/23715/1/Hugh%20L.%20Montgomery.pdf) · [出版社目录](https://assets.cambridge.org/97805218/49036/frontmatter/9780521849036_frontmatter.pdf)

以上还调用二次互反律、本原 Dirichlet 特征的 Poisson–theta 变换、Hadamard 三线定理、Dirichlet 函数在 $s=1$ 的非消失性及函数方程。本文复核了这些输入在手稿中的适用条件和产生的因子。能由固定模数素数定理本身直接得到的是在 $x_1$ 处的式 (13)；在 $x$ 处取得所需幂次节省，依赖式 (11) 及比较数据在所有充分大实数尺度上的存在性。
