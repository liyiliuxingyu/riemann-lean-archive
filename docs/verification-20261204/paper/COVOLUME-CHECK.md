# 同一组向量的余体积上下界如何消去主项

本节核查英文修订稿 §11.17 的最后三个不等式如何接到 §3.2 的式（11）。两端共用命题 3.2 给出的有序向量族。以下推导以短向量族、行列式高度估计和层级数据为前提。固定底本为 [§3.2 原文](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/opening.tex#L398-L424) 和 [§11.17 原文](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/volumes.tex#L708-L770)。

## 补全向量族的代价

记 $C=\mathcal B_{\rm cov}$，$s=D-n$。在同一组 $n$ 个独立向量上，进行两次有限处整性检验时，每个改变基的行列式各损失至多一个指数界 $\delta$。非阿基米德端的总损失因此以 $2\delta$ 计。记 $Z=(\mathfrak z(\vartheta_\iota)/\mathfrak z(1))_\iota$。§11.17 给出

$$
\operatorname{ht}(Z)\le V_{\rm up}+2\delta+s(x_1^2 b^2+x^{99}+4m^2t x^{999}).
$$

固定 $0<\varepsilon<1/100$，有 $b=\exp(x^\varepsilon)$，$x_1=\exp(x^{\varepsilon/6})$，$m\le2\sqrt{x}$。由 $r$ 是至少为 $x^5$ 的最小的 $3$ 的幂，得 $r<3x^5$，而 $t=5r<15x^5$。括号中三项分别除以 $b^3$ 后，第一项等于 $\exp(2x^{\varepsilon/6}-x^\varepsilon)\to0$，另两项之和至多为 $(x^{99}+240x^{1005})\exp(-3x^\varepsilon)\to0$。故对于充分大的 $x$，括号至多为 $b^3/4$。结合 $0\le s\le 4D/b^2$，补全的代价便至多为 $Db$。[参数 $m,r$](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/parameters.tex#L4-L10) · [参数 $t$](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/spaces.tex#L50)

§11.1 的高度上界在相乘时相加，且常值族 $1$ 的任何有效高度上界都非负。由于 $Z^2Z^{-2}=1$，把上界 $\operatorname{ht}(Z^{-2})\le 2D(2C-H)$ 与上述 $Z$ 的上界的两倍相加，得到

$$
0\le 2D(2C-H)+2(V_{\rm up}+2\delta+Db).
$$

移项给出 $D(H-2C-b)\le V_{\rm up}+2\delta$。由 $b\le C$ 得 $D(H-3C)\le V_{\rm up}+2\delta$，即命题 3.3 所需的不等式。这里的高度输入依赖英文稿前文所建立的整性、单射性和行列式比较。[高度定义及乘积公式](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/volumes.tex#L16-L46) · [逆平方的高度](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/volumes.tex#L680-L689)

## 保留维数差时的消元恒等式

设 $h=H-m\mathcal R+C$，$X=x^{99}$，$B=\mathcal B$，$L=\log(1+b^2)$。将 $V_{\rm up}=nh$ 代入命题 3.3，得到 $nh+2\delta-D(H-3C)\ge0$。另外 $h+b^2X\ge0$ 来自 $|H|+m|\mathcal R|\le b^2X$ 和 $C\ge0$。下面是一个恒等式：

$$
\begin{aligned}
D(4C+4X+10LB-m\mathcal R)
={}&[nh+2\delta-D(H-3C)]\\
&+(D-n)[h+b^2X]\\
&+X[4D-b^2(D-n)]\\
&+2[5DLB-\delta].
\end{aligned}
$$

右端前两项已说明非负。第三项使用 $n\ge(1-4/b^2)D$，第四项使用短向量族的指数界。$D>0$，故可除以 $D$ 得式（11）的第一步。不必假定 $h$ 或 $\mathcal R$ 的符号。特别是当 $h<0$ 时，$nh\ge Dh$；擅自用 $Dh$ 取代 $nh$ 作为上界会使比较失效。随附的[符号恒等式检验](check_covolume.py)将左右两边作为多项式展开，检查每个系数。

最后，若 $b\ge2$ 则 $\log(1+b^2)\le3\log b$。由 $C=B\log b=fa(\log b)^4$、$f\ge1$、$a\ge xb$，有 $X/C\le x^{98}\exp(-x^\varepsilon)/x^{4\varepsilon}\to0$。对于充分大的 $x$，可同时取 $X\le C$ 和 $\log b\ge38$。于是

$$
4C+4X+10LB\le 38C\le C\log b=fa(\log b)^5.
$$

这给出式（11）的第二步，并明确了阈值可以依赖固定的 $\varepsilon$。结论限于这些已列前提之间的蕴含。
