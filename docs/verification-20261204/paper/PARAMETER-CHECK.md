# 第 4 章的参数、素数区间与命题 3.1 的依赖

审阅对象为固定提交 `6aef966fdad559c5bc53141cf3820cbfb8985e44` 的第 4 章及命题 3.1。下列复算覆盖实数尺度、整数及同余条件、集合 $B$、素数 $g_0,g_1,N$ 的依次选取，以及 $H,\mathcal R,H_N$ 的标量估计。对每组固定的 $q_0,d,\varepsilon$，这些构造均可对所有充分大的实数 $x$ 进行。命题中的 $D>0$ 还有第 6 章的算子估计作为独立前提。[第 4 章原文](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/parameters.tex) · [命题 3.1](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L325-L346)

## 1. 实数尺度、整数与集合大小

令 $L=\log b=x^\varepsilon$、$L_1=\log x_1=x^{\varepsilon/6}$，其中 $0<\varepsilon<1/100$。则 $L^{100}\le x$。由 $L_1/(\log x)^2\to\infty$ 和 $L/L_1\to\infty$，有 $(10^6\log x)^2\le L_1$、$10^6\log x\le L_1$ 和 $10^6L_1\le L$。后二式即 $x^{10^6}\le x_1$ 和 $x_1^{10^6}\le b$。等式 $6\log\log x_1=\log\log b$ 精确成立。

取 $m=2^{\lceil\log_2\sqrt x\rceil}$、$r=3^{\lceil\log_3 x^5\rceil}$，故 $\sqrt x\le m<2\sqrt x$、$x^5\le r<3x^5$。$x$ 充分大时 $m$ 为偶数、$r$ 为奇数，$k=r+1-m$ 为正偶数，$\varrho=m/2-1$ 为非负整数，$2\varrho+k+1=r$。后文使用 $t=5r$ 为奇数，$h_2=r^8$、$h=2r^8$ 为整数。$w=a/x$ 或 $a/x_1$ 可以是实数；进入阶乘和权的 $w_0=N_1\lceil w/N_1\rceil+r^8$ 是整数，且 $w_0\equiv h_2\pmod{N_1}$。

写 $m=2^u$、$s=22u$、$c=\lfloor\log_3s\rfloor+5$、$N_1=q_0 2^s3^c$。则 $2^s=m^{22}\in[x^{11},2^{22}x^{11}]$，$s\le22+(11/\log2)\log x\le32\log x$（最终成立），$3^c\le243s$。由 $18480\mid q_0$ 得 $2,3\mid q_0$，故 $\varphi(N_1)/\varphi(q_0)=2^s3^c$ **精确**成立。$d\equiv q_0/2-1\pmod{q_0}$ 保证 $(d,N_1)=1$、$d\equiv7\pmod8$。$K=\mathbb Q(\sqrt{-d})$ 在 $d$ 处分歧，而 $\mathbb Q(\zeta_{N_1})$ 在 $d$ 处不分歧，二者交于 $\mathbb Q$。因此 $f=[E:\mathbb Q]/2=\varphi(N_1)$，$|A|=2^s3^c$，$f=\varphi(q_0)|A|=O_{q_0}(x^{12})$。取 $a=N_1\lceil xb/N_1\rceil$，有 $xb\le a<xb+N_1\le2xb$。这些取整对每个实 $x$ 都适用。[第 2 章定义](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L55-L116) · [第 4 章 4–18 行](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/parameters.tex#L4-L18)

## 2. 集合 $B$ 的计数和无进位条件

令 $v=v_2(q_0)$、$u_0=1+q_0 3^c$。它与 $N_1$ 互素，且 $v_2(u_0-1)=v\ge2$。对 $h\ge0$，平方分解和 $u_0^{2^h}\equiv1\pmod4$ 给出 $v_2(u_0^{2^h}-1)=v+h$。故当 $s>v$ 时，$u_0$ 模 $2^s$ 的阶恰为 $2^{s-v}$。这里用 $u_0$ 表示原稿的 $u$，以区别于 $m$ 的指数。

固定整数 $n>264/\varepsilon$，令 $J_0=324s$，$M$ 为满足 $M^n\le2^s/L_1$ 的最大二次幂。由于 $2^s/L_1\to\infty$，最终 $M\ge2$。最大性给出 $M^n>2^s/(2^nL_1)$；又因 $2^v(324s)^n/L_1\to0$，有 $(J_0M)^n\le2^{s-v}$。在 $\{0,\ldots,M-1\}^n$ 中选取一个等平方范数层，元素数至少 $M^n/(nM^2)$，因为可取的平方范数数目至多 $n(M-1)^2+1\le nM^2$。

将向量的各位作为以 $J_0M$ 为底的数字，令 $[a]=\sum_{h=0}^{n-1}a_h(J_0M)^h$。指数小于 $2^{s-v}$，类 $-u_0^{[a]}$ 因而在模 $2^s$ 约化后也互异，且均为模 $q_0 3^c$ 的 $-1$ 类。对 $0<i<j\le J_0$，式 (15) 的假设给出
$$
j[b']\equiv i[c']+(j-i)[a]\pmod {2^{s-v}} .
$$
两边的每一位均不超过 $j(M-1)<J_0M$，故无进位；两边均小于 $(J_0M)^n\le2^{s-v}$，不存在模回绕。于是逐坐标有 $b'=(i/j)c'+(1-i/j)a$。相同平方范数和严格凸性强迫 $a=b'=c'$。这给出式 (15)，也给出稍强的三元相等结论。

由 $M^2\le (2^{22}x^{11})^{2/n}$ 可得
$$
|B|>\frac{2^s}{2^n n\,2^{44/n}x^{\varepsilon/6+22/n}} .
$$
其中 $\varepsilon/6+22/n<\varepsilon/4$。与 $|A|\le243s2^s$ 相比，$x^{3\varepsilon/4}/s\to\infty$，所以最终 $|B|\ge |A|/\log b$，且 $B$ 非空。[第 4 章 20–65 行](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/parameters.tex#L20-L65)

## 3. 变模数的区间减法

写 $M_\omega=(q_0d)^{s+6}$、$Q=M_\omega^2$。由于 $c\le s+5$ 且 $6\mid q_0$，整数 $q_0^{s+5}$ 同时提供 $2^s,3^c$ 的全部所需赋值，故 $N_1d\mid M_\omega$。此处 $Q$ 随 $x$ 增长，必须使用在所需模数范围内一致的算术级数素数定理。

从 $s\le32\log x$ 得 $\log Q\le(64\log x+12)\log(q_0d)$。只要 $U\ge10L$，就有 $\log U\ge\varepsilon\log x+\log10$。因此可预先固定 $A_0>(64\log(q_0d)+1)/\varepsilon$，使得对所有充分大 $x$ 和所有这样的 $U$ 都有 $Q\le U^{A_0}$。在 $y=e^U$ 和 $y=e^{U+1}$ 两端分别满足 $Q\le(\log y)^{A_0}$。Montgomery–Vaughan 推论 11.19 给出
$$
\psi(y;Q,1)=\frac{y}{\varphi(Q)}
       +O_{A_0}\!\left(y\exp(-c_0\sqrt{\log y})\right).
$$
两端相减，主项为 $(e-1)e^U/\varphi(Q)$。误差与主项之比为 $O_{A_0}(U^{A_0}e^{-c_0\sqrt U})=o(1)$。令 $Z=e^{U+1}$。对于指数 $h\ge2$，素数幂 $p^h\le Z$ 的底数个数至多 $Z^{1/2}$，指数个数至多 $\log Z/\log2$，各权重 $\log p\le\log Z$。即便把所有同余类内的真素数幂都计入，权重也仅有 $O(Z^{1/2}(\log Z)^2)$。它与主项之比为 $O(U^{A_0+2}e^{-U/2})=o(1)$。两个比值都在 $U\ge10L\to\infty$ 上一致趋零，故 $(e^U,e^{U+1}]$ 中确有素数 $1\pmod Q$。这种相对固定长度的区间只需从 Siegel–Walfisz 作差，不需要更短区间的素数定理。[第 4 章 67–84 行](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/parameters.tex#L67-L84) · [Montgomery–Vaughan，第 11.3 节、推论 11.19](https://ndl.ethernet.edu.et/bitstream/123456789/23715/1/Hugh%20L.%20Montgomery.pdf)

先取标记素数，再决定 $N$。

1. 写 $h_K=|\operatorname{Cl}(K)|$，取 $U_i=10L+2i$（$0\le i\le h_K$）。区间互不相交，$h_K$ 对当前的 $d$ 是常数，最终 $10L+2h_K+1\le11L$。所得 $h_K+1$ 个不同素数均在 $[b^{10},b^{11}]$，其更精确的对数是 $10L+O_d(1)$。由二次 Gauss 和 $\tau^2=-d$，有 $E\subset\mathbb Q(\zeta_{N_1d})$。这些素数模 $N_1d$ 同余于 $1$，在 $E$ 中全分裂。每个素数在 $K$ 中选一个上方素理想，抽屉原理给出同类的一对 $\mathfrak p_0,\mathfrak p_1$，位于 $g_0,g_1$ 上。由于 $[\overline{\mathfrak p_1}]=[\mathfrak p_1]^{-1}$，存在 $\pi_g\in\mathcal O_K$ 使 $\mathfrak p_0\overline{\mathfrak p_1}=(\pi_g)$。取理想范数得到 $\pi_g\bar\pi_g=g_0g_1$。每个 $g_i$ 的 $2f$ 个素位组成 $f$ 对，每对恰一侧整除 $\bar\pi_g$。
2. 令 $g=g_0g_1$。在 $n=N_1d$ 的本原单位根处对 $T^n-1$ 的分解求导，可知 $\Phi_n'(\zeta_n)\mid n$，故分圆域的根判别式至多 $n$。塔公式给出 $1\le\operatorname{rd}_E\le n$，从而 $\log\operatorname{rd}_E=O_{q_0,d}(\log x)$。由 $\log g_i=10L+O_d(1)$ 得 $G=\log(g\operatorname{rd}_E/(2\pi))=20L+o(L)$。又 $w\in\{a/x,a/x_1\}$ 及 $L_1=o(L)$ 蕴含 $\overline w=f^{-1}\sum\log w=(1+o(1))L$。于是 $\lambda=m(\overline w+G)-G-\tfrac{15}{2}L$ 满足 $\lambda/(mL)\to21$，特别有 $mL\le\lambda\le29mL$。这同时核实了两个减项的符号及数量级。
3. 最终 $m>11$，所以 $U=\lambda\ge10L$，可再次使用区间结论，选 $N\equiv1\pmod Q$，$\lambda<\log N\le\lambda+1$。因 $\sqrt L\ge1$ 且 $mL\ge1$，有 $\log N\le\lambda+\sqrt L$ 及 $\log N\le30mL$。同时 $\log N>11L\ge\log g_i$，各素数互异。$N$ 也在 $E$ 中全分裂。由 $4\mid Q$，$N\equiv1\pmod4$，所以 $N$ 在 $\mathbb Z[i]$ 中是两个共轭 Gaussian 素数之积，范数均为 $N$。由于 $4\mid N_1$，$i\in E$，可取其中一个作为 $\pi_N\in\mathcal O_E$。在任一 $w\mid N$，$v_w(\pi_N),v_w(\bar\pi_N)$ 是非负整数，和为 $v_w(N)=1$，故恰为 $0,1$。
4. 后文也使用 $Q\mid(g_i-1)$。循环群 $\mathbf F_{g_i}^\times$ 确实有阶 $M_\omega^2$ 的特征，取其 $M_\omega$ 次幂后阶恰为 $M_\omega$。因 $N_1\mid M_\omega$，其在阶整除 $N_1$ 的元素上平凡。$M_\omega>m$ 最终成立，所以它的第 $1$ 至第 $m$ 次幂都非平凡。这是标记处的局部算术条件。[第 4 章 86–132 行](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/parameters.tex#L86-L132) · [第 5 章对剩余特征的使用](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/spaces.tex#L250-L281)

## 4. 对 $H$、余项和层级代价的复算

因为 $N_1+r^8$ 随 $x$ 至多为多项式而 $b=e^{x^\varepsilon}$，有 $0<w\le a/x=b+o(b)$、$w_0\le2b$。对 $0<u\le a$，由 $0\le1-\chi_d\le2$、$\Lambda(n)\le\log n$ 得 $0\le P(u,\tau)\le2u\log a(1+\log a)$。其中 $\log a=(1+o(1))L$。又由 $\Omega$ 的定义，$\log(\Omega/g)=O_{q_0,d}(L)$，故 $|J(w_0)|\ll_{q_0,d} bL$。结合 $|P_*|\ll_{q_0,d}aL$，
$$
|H|\ll_{q_0,d}mkfbL^2,\qquad m|\mathcal R|\ll_{q_0,d}mfaL^2 .
$$
两者至多是 $b$ 乘以 $x$ 的固定次幂，故其和为 $o(b^2)$，给出命题 3.1 所要的 $\le b^2 x^{99}$。

另核查短族上界所用的精确层级抵消。对模 $1$，$(s-1)\zeta(s)=1+\gamma(s-1)+O((s-1)^2)$，故式 (1) 的常数为 $c_1=-1-\gamma+L'(1,\chi_d)/L(1,\chi_d)=-1-\log(\Omega\operatorname{rd}_E/(2\pi))$。代回 $J(a)-P_*$ 有
$$
J(a)-P_*=\log(a!)-a\log a+a(1+\overline w+G).
$$
对 $\log t$ 使用逐单位区间的梯形公式和凹性，得 $\log(a!)-\tfrac12\log a\le a\log a-a+1$。因此
$$
\begin{aligned}
H_N-(H-m\mathcal R)
&=|A|\{m(J(a)-P_*)-a\log N\}\\
&\le |A|\{m(1+\tfrac12\log a)+a(G+\tfrac{15}{2}L)\}.
\end{aligned}
$$
最后一步使用 $\log N\ge\lambda$，$a m(\overline w+G)$ 被抵消。右端为 $O_{q_0,d}(faL)$，因为 $|A|\le f$、$m\le a$、$G=O(L)$，最终至多为 $\mathcal B=faL^3$。这里控制了 $H_N$ 中实际扣除的层级项。[第 4 章 134–169 行](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/parameters.tex#L134-L169)

## 5. 命题 3.1 的依赖表

| 命题的要求 | 原稿支持位置 | 本次核查所得 |
| --- | --- | --- |
| 对每个充分大实数 $x$ 实现式 (3)、(6) 及 $(10^6\log x)^2\le\log x_1$ | 第 4 章 4–18 行、§4.1 | 显式实数和取整构造，$B$ 满足大小和式 (15)；阈值允许随三个固定参数变化。 |
| 同一组秩、域、标记处、层级素数 | 第 2 章定义、§4.2、第 5 章开头 | 在选定 $B$ 后可取两标记素数，再由它们确定 $G,\lambda$，最后选取 $N$。这消除了参数选择上的相互依赖。 |
| 同一组扭曲提升及实数 | [§5.2–5.3](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/spaces.tex#L195-L303)、[第 2 章的共体积、格与主项定义](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L173-L276) | 局部层级所需的整数、特征阶和取整条件如上。构造整体特征、实处调和向量和 theta 积分属于后续论证。在每个有限嵌入选取同时满足额外估计的扭曲，另依赖[第 10 章的有条件命题及其 Galois 输入](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/fit-twists.tex#L239-L263)。 |
| 目标维数 $D>0$ | [§6.2 的近等距及失迹估计](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/spanning.tex#L356-L390) | 原稿得 $\operatorname{tr}(P^*RP)\ge(1-5b^{-4})d_c>0$，其中 $R$ 投影到 $W$。若 $W=0$ 则左边为零，故这些估计足以推出 $D>0$。本次定位并检查这一步推论，未重证其能量估计。 |
| 同一数据上的 $\lvert H\rvert+m\lvert\mathcal R\rvert\le b^2x^{99}$ | §4.3，第 3.1 节回引 | 第 4 段的直接估计给出更强的 $o(b^2)$。$H_N$ 的层级项另由 $\log N\ge\lambda$ 得到所需上界。 |

在所列整数条件、无进位论证、素数区间及标量估计中，本次核查未发现同余不相容、主项被误差淹没或阈值次序颠倒的情形。对命题 3.1 中空间和提升的数学性质，上表保留了各自必须继续核验的依赖。
