# 余体积比较中保留维数差的条件估计（§11.17 至 §3.2）

[已有核算](../../verification-20261204/paper/COVOLUME-CHECK.md)从命题 3.2、3.3 推出式（11）。这里直接使用手稿在放宽这两条界之前的估计。在下列上游条件成立时，可得

$$
m\mathcal R\le \bigl(20\log b+14+o(1)\bigr)\mathcal B,
\qquad \mathcal B=fa(\log b)^3.
$$

这是从中间不等式推得的单侧上界。常数未作最优化。消元时只需控制 $|H|$，无需预先控制 $|\mathcal R|$。以下行号均指[中文底本][src]，对应英文提交见[来源清单](../../natural-language/sources.json)。

## 同一个数据组

固定 $q_0,d$ 和 $0<\varepsilon<1/100$。对每个充分大的实数 $x$，取 $L=\log b=x^\varepsilon$、$\log x_1=x^{\varepsilon/6}$、$\sqrt x\le m\le2\sqrt x$、$x^5\le r\le3x^5$、$k=r+1-m$、$t=5r$。$D=\dim W>0$ 可以随 $x$ 变化。[参数][params] · [秩][rank] · [三个命题][props]

先固定同一个短族 $y$ 和各素数的指数预算 $e_\ell$。从 §11.16 的共同张成集中补入 $s=D-n$ 个元素得到一组基。对每个 $(\ell,\iota)$，同一个 $\vartheta_\iota$ 同时用于 $1\le j\le m$ 的所有幂以及 $\iota$、$\iota\circ c$ 两次整性检验，其中 $c$ 为复共轭。两次局部重组矩阵可不同，行列式损失各至多 $e_\ell$。这要求扭曲支撑避开 $\ell$，且 $e_\ell$ 对嵌入与扭曲通用。[指数定义][index] · [扭曲选择][twists] · [共同补全](../../verification-20261210/paper/JOINT-FAMILY.md) · [混合行列式](../../verification-20261204/paper/INTEGRALITY-CHECK.md)

## 保留三个中间上界

1. 令 $F=5\mathcal B+x^{99}$。由 $H_N\le H-m\mathcal R+\mathcal B$ 以及共轭长度平方界 $\exp(H_N+4\mathcal B+x^{99})$，同一元组的 Gram 行列式用 Hadamard 不等式得 $V_{\rm up}=n(H-m\mathcal R+F)$。同时 $0\le s\le4D/b^2$，$2\delta\le10D\log(1+b^2)\mathcal B$。[层级项][row] · [短向量及指数][short]

2. 令 $Z_\iota=\mathfrak z(\vartheta_\iota)/\mathfrak z(1)$，$M=x_1^2b^2+x^{99}+4m^2t x^{999}$。保留 §11.17 的第一行上界 $\operatorname{ht}(Z)\le V_{\rm up}+2\delta+sM$。其中 $sM$ 包括去掉补全向量上共同标量所需的逆平方高度。[补全与高度][complete]

3. 置 $B_0=\mathcal B/(mk)$，$\mathfrak U=H/(mk)$。[单次行列式恒等式][step]给出
   $\lambda_j(1)/\lambda_j(\vartheta_\iota)=(c_\eta/c_1)|\gamma_\eta|^{-2D}$，其中 $\eta=\vartheta_\iota^j$。固定 $j$ 时，$\det(AA^*)$ 在两端约去，且 $\gamma_1=1$（同一文件第 934 行）。第一因子的高度上界为 $3DrB_0$，第二因子用[秩一估计][scalar]得到上界 $D[10m x^{999}+k(6B_0-\mathfrak U)]$。相加并对 $m$ 步求和，得到
   $D[(3r/k+6)\mathcal B+10m^2 x^{999}-H]$。在[整链公式][chain]中取逆平方，前述和需加倍，整链标量另贡献至多 $2Dm^2t x^{999}$。因此

$$
\operatorname{ht}(Z^{-2})\le 2D(P-H),\qquad
P=\left(3\frac rk+6\right)\mathcal B+(10+t)m^2x^{999}.
$$

## 正性给出的严格限制

按 [§11.1][height]，族的高度上界在相乘时相加，常值族 $1$ 的任一有效上界均非负。将 $Z$ 的见证使用两次，再乘 $Z^{-2}$ 的见证，除以 $2$ 得

$$
\begin{aligned}
0&\le D(P-H)+n(H-m\mathcal R+F)+2\delta+sM\\
 &=DP+nF+2\delta+s(M-H)-nm\mathcal R .
\end{aligned}
$$

若 $nm\mathcal R$ 严格超过右端其余各项的和，就会给出常值族 $1$ 的负高度上界，直接矛盾。移项后除以 $n\ge(1-4/b^2)D>0$，再用 $s(M-H)\le (4D/b^2)(M+|H|)$ 和非负的分子上界，得到

$$
m\mathcal R\le F+
\frac{P+10\log(1+b^2)\mathcal B+4(M+|H|)/b^2}{1-4/b^2}.
$$

由 $a\ge xb$、$f\ge1$ 可知 $\mathcal B\ge xbL^3$。于是 $x^{99}$ 和 $(10+t)m^2x^{999}=O(x^{1005})$ 都是 $o(\mathcal B)$。又有 $|H|/b^2=o(1)$，且 $x_1^2/b=\exp(2x^{\varepsilon/6}-x^\varepsilon)\to0$，故 $(M+|H|)/b^2=o(\mathcal B)$。最后 $r/k\to1$，$\log(1+b^2)=2L+O(b^{-2})$，$L/b^2\to0$。除以 $\mathcal B$，常数项来自 $5+3+6=14$，两次指数损失贡献 $20L+o(1)$。[主项粗界][row] · [原式（11）][cancel]

因 $20L+14+o(1)<L^2$ 最终成立，这已足够推出原文的 $m\mathcal R\le faL^5$。为避免混淆集合 $B$ 与预算 $\mathcal B$，先将[分布恒等式][dist]改写为

$$
R_{q_0}(x) = \frac{m\mathcal R}{ma|B|}
  + R_{q_0}(x_1)-\frac{|A|}{|B|}R_1(x_1).
$$

第一项至多为 $(20L+14+o(1))fL^3/(m|B|)$。用 $f=\varphi(q_0)|A|$、$|A|/|B|\le L$ 及[第二尺度估计][second]，还得到

$$
R_{q_0}(x)\le (20+o(1))\varphi(q_0)x^{-1/2+5\varepsilon}
 +O_{q_0,d,\varepsilon}(x^{-2}).
$$

按原稿取 $1/2<\beta<1$、$6\varepsilon<\beta-1/2$，右端除以 $x^{\beta-1}$ 后趋于零。对每个许可的固定 $d$，存在可依赖 $d$ 的阈值，使其后所有实数 $x$ 满足所需单侧界。余体积比较到此给出[单侧判据的输入](../../verification-20261204/paper/ANALYTIC-CHECK.md)，没有给出 $|R_{q_0}(x)|$ 的同阶双侧界。

以上计算仍以短族的秩与整性、同一扭曲族的存在、单次行列式及整链标量的高度估计、共同补全的满射性和配对整性为前提。这些构造各自的证明需要分别审阅。

## 哪一步经过 Lean 核验

[VolumeBound.lean](VolumeBound.lean) 只导入 Lean 自带库。定理 `chain` 在交换环上核对 $P-H$ 中各系数的展开。定理 `eliminate` 在有序交换环上用三个高度不等式和维数、指数等条件，推出以下不含除法的结论。

$$
 (1-u)(Y-F)\le P+K+u(M+h).
$$

其中 $Y=m\mathcal R$，$u=4/b^2$，$h=|H|$，$K=10\log(1+b^2)\mathcal B$。`direct` 和 `inverse` 是分别用于 $Z$ 与 $Z^{-2}$ 的高度上界见证，`unitHeight` 假设其组合非负。证明把 $Y-F$ 的正负分开处理。两条定理都只涉及代数推导，手稿中的存在性、算术几何估计和渐近分析仍是独立的审阅事项。

在本目录使用 [Lean 4.33.1](https://github.com/leanprover/lean4/releases/tag/v4.33.1) 运行以下命令。两条定理的公理输出均为 `propext`、`Classical.choice`、`Quot.sound`。[工具版本及核验输出](lean-check.log)

```sh
lean -DwarningAsError=true VolumeBound.lean
```

[src]: https://github.com/liyiliuxingyu/riemann-lean-archive/tree/8dce2bd3df4cc96761661a01b86c7fbc50712c15/docs/natural-language/sections
[params]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/8dce2bd3df4cc96761661a01b86c7fbc50712c15/docs/natural-language/sections/04-parameters.tex#L3-L15
[rank]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/8dce2bd3df4cc96761661a01b86c7fbc50712c15/docs/natural-language/sections/05-spaces.tex#L44
[props]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/8dce2bd3df4cc96761661a01b86c7fbc50712c15/docs/natural-language/sections/03-assembly.tex#L3-L39
[index]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/8dce2bd3df4cc96761661a01b86c7fbc50712c15/docs/natural-language/sections/02-remainder.tex#L136-L169
[twists]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/8dce2bd3df4cc96761661a01b86c7fbc50712c15/docs/natural-language/sections/09-fit-twists.tex#L126-L140
[row]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/8dce2bd3df4cc96761661a01b86c7fbc50712c15/docs/natural-language/sections/04-parameters.tex#L127-L165
[short]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/8dce2bd3df4cc96761661a01b86c7fbc50712c15/docs/natural-language/sections/08-short-comparison.tex#L903-L924
[complete]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/8dce2bd3df4cc96761661a01b86c7fbc50712c15/docs/natural-language/sections/11-lower-volume-continued.tex#L1792-L1836
[step]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/8dce2bd3df4cc96761661a01b86c7fbc50712c15/docs/natural-language/sections/11-lower-volume-continued.tex#L962-L1017
[scalar]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/8dce2bd3df4cc96761661a01b86c7fbc50712c15/docs/natural-language/sections/11-lower-volume.tex#L738-L744
[chain]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/8dce2bd3df4cc96761661a01b86c7fbc50712c15/docs/natural-language/sections/11-lower-volume-continued.tex#L1177-L1185
[height]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/8dce2bd3df4cc96761661a01b86c7fbc50712c15/docs/natural-language/sections/11-lower-volume.tex#L4-L25
[cancel]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/8dce2bd3df4cc96761661a01b86c7fbc50712c15/docs/natural-language/sections/03-assembly.tex#L63-L97
[dist]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/8dce2bd3df4cc96761661a01b86c7fbc50712c15/docs/natural-language/sections/02-remainder.tex#L79-L112
[second]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/8dce2bd3df4cc96761661a01b86c7fbc50712c15/docs/natural-language/sections/03-assembly.tex#L124-L164
