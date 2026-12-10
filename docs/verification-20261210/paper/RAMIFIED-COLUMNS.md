# §6.2–6.3 的分歧列、余维及指数预算

命题 3.2 同时要求向量族的秩接近目标维数 $D$，且其有限处指数有统一上界。下面从 §6.1 的总能量、§6.2 的近等距与失迹估计及 §6.3 的维数比较，复算选择平移的次数、在 $N$ 上方各素位损失的秩，以及怎样把相同的平移集合交给 §8。此前审阅止于目标空间非零性。[此前的迹核算][earlier] · [英文原稿][selection] · [中文译文][translation]

## 向任意给定子空间外增加维数

设列空间 $C$ 有正交归一基 $(u_a)$ 和维数 $d_c>0$。设 $\rho$ 为有限群 $G$ 的酉表示，$P$ 为归一化的 Poincaré 映射，$R$ 为像空间 $W$ 的中心正交投影。写 $D=\dim W>0$、$h=b^{-4}$、$L=d_\infty M_r$。核算所用的四个不等式如下。[总能量及归一化][energy] · [近等距、失迹与维数][preimage]

| 原稿公式 | 输入 |
| --- | --- |
| (19) | $\sum_{s\in G}\|P^*\rho(s)P\|_{\rm HS}^2\le(1+9h)d_c^2/L$ |
| (22) | $\sum_a\|(P^*P-I)u_a\|\le h\,d_c$ |
| (23) | $\operatorname{tr}\bigl(P^*(I-R)P\bigr)\le4h\,d_c$ |
| (24) | $D\le |G|L$ |

给定 $Y\subset W$，记 $\phi=\dim Y/D$，$A_s=\rho(s)P$，$U_s=(RA_s)^{-1}Y$。对 $U_s$ 的单位向量 $u$，有 $A_su=\operatorname{pr}_Y A_su+(I-R)A_su$，两项正交。在 $U_s$ 的正交基上求和，并从局部平方和放大到全体列的平方和。由 $R\rho(s)=\rho(s)R$，第二项贡献至多 $4h\,d_c$。用 (22) 补回 $I-A_s^*A_s=I-P^*P$ 时，迹的绝对值至多 $\sum_a|\langle\operatorname{pr}_{U_s}u_a,(I-P^*P)u_a\rangle|\le h\,d_c$。于是

$$
\dim U_s\le\operatorname{tr}(\operatorname{pr}_Y A_s A_s^*)+5h\,d_c .
$$

令 $H=\sum_s A_s A_s^*$。展开 $\operatorname{tr}(H^2)$，逐项有 $\operatorname{tr}(A_s A_s^* A_t A_t^*)=\|P^*\rho(s^{-1}t)P\|_{\rm HS}^2$。每个群元恰出现 $|G|$ 次。因而

$$
\frac{\operatorname{tr}(\operatorname{pr}_Y H)}{|G|}
 \le\sqrt{\frac{\dim Y}{|G|}\sum_g\|P^*\rho(g)P\|_{\rm HS}^2}
 \le d_c\sqrt{\phi(1+9h)}
 \le \frac{d_c}{2}(1+\phi+9h).
$$

最后一步是算术平均与几何平均不等式。因此对**每个** $Y$ **存在**一个平移 $s$，使 $\dim U_s\le d_c(1+\phi+19h)/2$。常数 $19$ 来自总能量中的 $9$ 加上两倍的迹误差 $5$。[紧凑源码中的量词与常数][moments]

## 分歧算子在每个素位付出的秩

原列层级 $K$ 在所选 $w\mid N$ 的剩余域上固定一条指定的非零行向量。取该处剩余标量群生成元的提升 $z_w$，扩大为 $K'=\langle K,z_w\rangle$。$z_w$ 来自中心，且 $z_w^i\in K$ 时其剩余标量必须固定上述非零行向量，即必须等于 $1$。因此 $N-1\mid [K':K]$。两个层级都保留标记素处的主同余条件。由 §5 的稳定子引理，每个 $K'$ 类上的 $K$ 类纤维有 $[K':K]$ 个元素。两个层级的每个类有相同的系数维数。被 $z_w$ 固定的列可下降到较粗层级，从而

$$
\dim\ker(I-z_w)\le \frac{d_c}{[K':K]}\le\frac{d_c}{N-1}.
$$

此处使用的是标量子群作用在一个指定非零行上的阶。放松到所有非零行时出现的 $N^k-1$ 属于另一个层级指数。[非零行参数化][row] · [标记层级的自由作用][free] · [紧凑源码的扩大层级与指数计算][ramified]

对线性映射 $B:C\to C$ 和 $U\subset C$，正合列 $0\to\ker B\to B^{-1}U\xrightarrow{B}U\cap\operatorname{im} B\to0$ 给出 $\dim B^{-1}U\le\dim\ker B+\dim U$。对 $f$ 个因子逐次使用，令 $R_N=\prod_{w\mid N}(I-z_w)$ 和 $B_s=RA_sR_N$，则

$$
\dim B_s^{-1}Y\le d_c\left(\frac{1+\phi}{2}+
                             \frac{19}{2b^4}+\frac f{N-1}\right).
$$

这里无需不同素位的核彼此独立。由 $N-1\ge b^9$、$f\le b$，最后两项之和至多 $19/(2b^4)+b^{-8}\le b^{-2}=\eta$（原稿取 $b\ge1000$）。[正文的分歧界][selection] · [紧凑源码的分歧列张成引理][filling]

## 同一组平移同时控制秩和指数

若当前余维比例 $t=1-\dim Y/D>4\eta$，将上述 $s$ 的像加入 $Y$。商映射 $C\xrightarrow{B_s}W\to W/Y$ 的核正是 $B_s^{-1}Y$，故实际余维比例减量 $\Delta'$ 满足 $D\Delta'\ge(t/2-\eta)d_c>0$。这保证取得此前尚未选过的平移，并使整维数至少增加一。对势函数 $\Psi(t)=5D\log(1+t/\eta)$，

$$
\Psi(t)-\Psi(t-\Delta')
 =5D\int_{t-\Delta'}^t\frac{du}{u+\eta}
 \ge\frac{5D\Delta'}{t+\eta}\ge d_c .
$$

末步使用 $5(t/2-\eta)-(t+\eta)=3(t-4\eta)/2\ge0$。每次计费 $d_c$，势函数非负且初值为 $5D\log(1+b^2)$。于是算法有限终止，并给出同一个集合 $T\subseteq G$ 满足

$$
n=\dim\sum_{s\in T}\operatorname{im}B_s\ge(1-4/b^2)D,\qquad
|T|d_c\le5D\log(1+b^2).
$$

§8 的有理缩放 $u\ne0$ 保持各像。将该节给出的分歧列张成集经各平移映射后，从其并集中取基，遂得同一批 $n$ 个向量。对选定的 $T$，该节的局部格重组给 $e_\ell=|T|d_c c_\ell\log\ell$。在其局部损失和界 $\sum_{\ell\in U}c_\ell\log\ell\le\mathcal B$ 下，每个有限素数集合 $U$ 均满足 $\sum_{\ell\in U}e_\ell\le5D\log(1+b^2)\mathcal B$，正好是命题 3.2 的指数预算。[英文原稿 §8 的基与按平移计费][short] · [紧凑源码的一般选择引理][few] · [实际工程中的两项结论][enough]

## 独立核算覆盖的范围

上述论证核实了 (19)、(22)–(24) 如何给出分歧列的余维及平移费用，并核对了该费用进入 §8 有限处指数的方式。总能量 (19) 的局部积分与尾项估计和 §8 各 $c_\ell$ 的局部格存在性在此作为输入。

对于 (24)，粗层级类稳定子阶为 $a_c$ 时，其在主层级有 $|G|/a_c$ 个提升。故定号群上**全部**主层级形式的维数为 $|G|d_\infty\sum_c1/a_c=|G|d_\infty M_r$。原稿还需将给定的良好部分从非紧群转到定号群。所引 Harris–Labesse 命题 1.10.6 在指定假设下保证存在有共同转移的函数；要将迹等式用于手稿选定的两个测试，仍须核对它们具有同一转移及其谱作用。原稿在 §6.3 指出两个分裂素位与实处测试各自满足的条件。本项核对了被引命题的陈述与层级计数，尚未逐处重作轨道积分及谱隔离的证明。紧凑 Lean 的维数引理单独调用良好形式的维数转移。[正文的转移与计数][transfer] · [Harris–Labesse 原文，命题 1.10.5–1.10.6][hl] · [紧凑源码的维数上界][mass]

[earlier]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/docs/verification-20261204/paper/TRACE-CHECK.md
[selection]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/spanning.tex#L386-L456
[translation]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/docs/natural-language/sections/06-spanning.tex#L333-L395
[energy]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/spanning.tex#L170-L182
[preimage]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/spanning.tex#L348-L405
[moments]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/lean/compact/src/New/Filling/Moments.lean#L298-L345
[row]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/sieve.tex#L718-L741
[free]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/spaces.tex#L114-L124
[ramified]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/lean/compact/src/New/Columns/ChainValuation.lean#L214-L246
[filling]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/lean/compact/src/New/Filling/FillingTheorem.lean#L16-L39
[short]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/short-comparison.tex#L381-L433
[few]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/lean/compact/src/New/Heights/OneDeterminant.lean#L88-L111
[enough]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/lean/compact/src/New/Endgame/ShortAndEnough.lean#L170-L181
[transfer]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/spanning.tex#L479-L533
[hl]: https://webusers.imj-prg.fr/~michael.harris/harlab.pdf#page=18
[mass]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/lean/compact/src/New/Filling/RowDimension.lean#L13-L25
