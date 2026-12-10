# §11.11 与 §11.16 的共同选择，以及固定限制点的插值计算

英文修订稿在 §11.11 固定比较映射，在 §11.16 固定限制点和补全族。下面核对两类选择的量词，展开限制点所需的四个矩阵恒等式，并给出一个可用有理数复算的例子。底本为英文提交 `6aef966f` 和中文提交 `52de32c5`。[英文比较定理][comparison] · [中文比较定理][zhcomparison] · [中文限制点][zhfixed]

## 两种满射的用途

| 对象 | 一次固定的内容 | 随扭曲变化的内容 | 后续用途 |
| --- | --- | --- | --- |
| §11.11 的 $A=u_1^*B_1$ | 固定阶段 $j$ 后，表空间 $\mathcal T_j$、目标 $\mathcal W_j$ 及满射 $A$ | 接收空间、$u_\eta,B_\eta$ 和非零标量 $\gamma_\eta$ | §11.13 比较行列式时，$\det(AA^*)$ 可以在同一阶段的两个扭曲之间约去 |
| §11.16 的 $r_0$ | 加大群上的主层级、实点 $\omega$、下降 $D_1$ 以及限制后的投影 | 最终较小群的检验水平、链 $\Theta_\vartheta$、末端配对和因子 $d(\vartheta)$ | 从固定输入张成集取得各扭曲共用的补全向量 |

第一行可直接沿伴随公式计算。其右端对同一 $F,\zeta$ 与 $\eta$ 无关。内积对第二个变量线性，在 $\eta$ 与 $1$ 处相除即得 $u_\eta^*B_\eta=\overline{\kappa_1/\kappa_\eta}\,A$。此处使用分离性与 $D>0$ 保证各 $\kappa_\eta\ne0$。分离性还保证 $A$ 的像的正交补为零。取伴随得到 $B_\eta^*u_\eta=\overline{\gamma_\eta}A^*$。如果 $z=u_\eta F$ 且 $B_\eta^*z=0$，则 $A^*F=0$。满射 $A$ 的伴随单射，故 $F=0$，从而 $z=0$。分离性是此推导的输入。[共同右端][adjunction] · [分离性与满射][comparison] · [单次行列式比值][onevolume]

## §11.16 在全体扭曲之前选择实点

只看一个无穷处。删去公共零权后，设 $m$ 为正偶数，依次排列 $m+1$ 个正权 $B_0>\cdots>B_m$ 和 $m$ 个负权 $A_0>\cdots>A_{m-1}$，得到 $t_0>\cdots>t_{2m}$。记
$$
D_t=\prod_{s\ne t}|t-s|,\qquad
L_i(X)=\prod_{a\ne i}\frac{X-A_a}{A_i-A_a},\qquad
P_A(X)=\prod_a(X-A_a).
$$
拼接后 $A_i$ 的节点号为 $m+1+i$。因 $m$ 为偶数，其全表符号为 $-(-1)^i$。对次数至多 $2m$ 的 $P$，Lagrange 插值的首项系数因此给出
$$
\sum_{k=0}^m\frac{(-1)^kP(B_k)}{D_{B_k}}
=[X^{2m}]P+\sum_{a=0}^{m-1}\frac{(-1)^a P(A_a)}{D_{A_a}} .
$$

分别代入四个多项式。记 $S(P)$ 为上式左端，由 $L_i(A_a)=\delta_{ia}$ 得
$$
\begin{aligned}
 S(L_iL_j)&=\delta_{ij}(-1)^i/D_{A_i},&
 S(X L_iL_j)&=\delta_{ij}(-1)^i A_i/D_{A_i},\\
 S(L_iP_A)&=0,&
 S(P_A^2)&=1 .
\end{aligned}
$$
前三个多项式次数至多为 $2m-1$。最后一个是首一的 $2m$ 次多项式，并在所有 $A_a$ 处取零。用 $\sqrt{D_{A_i}}L_i(B_k)/\sqrt{D_{B_k}}$ 作 $M_{ki}$，用 $P_A(B_k)/\sqrt{D_{B_k}}$ 作 $v_k$。上面四式分别给出
$$
 M^*J_BM=J_A,\quad M^*J_B\operatorname{diag}(B)M=J_A\operatorname{diag}(A),\quad
 M^*J_Bv=0,\quad v^*J_Bv=1 ,
$$
其中两块 $J$ 的对角符号均从正号开始交替。[原文的权顺序、矩阵与符号][fixed] · [中文对应公式][zhfixed]

于是 $U=(M\ v)$ 满足 $U^*J_BU=\operatorname{diag}(J_A,1)$，其逆为 $\operatorname{diag}(J_A,1)U^*J_B$。代入第二式得到 $U^{-1}\operatorname{diag}(B)U$ 的左上块为 $\operatorname{diag}(A)$。在公共零权上延拓恒等，取 $\omega_v=U^{-1}$。写 $H_B,H_A$ 为补上零权后的对角算子，$g'=U(g\oplus1)U^{-1}$。对于整数 $p\ge1$，有 $(g'-I)^p=U((g-I)^p\oplus0)U^{-1}$，因而
$$
 \operatorname{tr}\!\left(H_B(g'-I)^p\right)
 =\operatorname{tr}\!\left(H_A(g-I)^p\right).
$$
这一计算只用左上块，允许共轭算子的两个非对角块非零。所有输入均由无穷型及权决定，所以所有扭曲可共用 $\omega=(\omega_v)_v$。若各不同节点的距离介于 $1$ 与 $R=6w_0(v)$，逐因子估计还给出 $|M_{ki}|\le R^{2m-1}$、$|v_k|\le R^m$。由于 $U^{-1}$ 与 $U^*$ 仅相差两侧符号矩阵，二者的欧氏算子范数相等，得到文中所需的粗界 $\|\omega_v\|\le(r+1)^2R^{2m+1}$。[原文的范数与加权迹][fixed]

**有理数算例。** 取 $m=2$、$B=(5,3,1)$、$A=(-1,-3)$。五个 $D_t$ 依次为 $384,96,64,96,384$，且 $L_0=(X+3)/2$、$L_1=-(X+1)/2$。直接求和得
$$
 (S(L_iL_j))=\operatorname{diag}(1/96,-1/384),\qquad
 (S(XL_iL_j))=\operatorname{diag}(-1/96,1/128).
$$
两个 $S(L_iP_A)$ 均为零，$S(P_A^2)=1$。这个算例检查节点从零编号后的符号，通式由前面的插值推导给出。

## 从固定实点到同一组补全向量

要由固定点取得满射，原文还使用该点上实周期的正下界，以及厚区和尖点区对正交补元素 $F$ 的一致估计。两区分别给出 $|F(p)|\le c\sup|F|$，其中的两个常数均严格小于 $1/2$。取上确界即得 $F=0$，所以在有限维空间里，限制再投影的像为全空间。将它与固定主层级上的满射 $D_1$ 复合，得到 $r_0$。这里的加权迹恒等式只是实周期估计的一个输入。要独立审完满射的分析部分，仍须核查实矩阵系数的衰减、Poincaré 级数展开以及尖点位移估计。[实周期与厚区][period] · [尖点区的估计][cusp] · [下降、限制和投影][rzero]

两个一致常数的最后一步可直接代数核算。记 $q=q_*$、$A_*=r^4$、$E_*=(2r+1)^2$ 及 $d_*=q^{20A_*(f+1)}$。原文给出 $q\ge10^{12}$、$20E_*<A_*$，并以 $J_*\le(8q^{2r^2}2^{2A_*})^f$ 控制再生核的矩。从 $8\le q$、$2\le q$、$1+2r^2\le2A_*$ 得 $J_*\le q^{4A_*f}$；又有 $2q\le q^2$、$10\le q$。于是厚区和尖点区系数分别满足
$$
 \frac{10}{d_*}(2q)^{3A_*f}q^{20E_*f}J_*
 \le q^{1+11A_*f-20A_*(f+1)},\qquad
 \frac{2q}{d_*}J_*\le q^{2+4A_*f-20A_*(f+1)}.
$$
对 $A_*,f\ge1$，两个右端均小于 $1/2$。此处每个上界均独立于点 $p$，取上确界无需假设 $|F|$ 取得最大值。[参数与厚区误差][thickinputs] · [矩估计][period] · [尖点误差][cusp]

对加大群上的固定短整点形式集 $\Phi$ 取像。原文证明 $\alpha\ne0$ 后，以同一个标量乘 $r_0\phi$，再对每个 $\phi\in\Phi$ 施以 $|\mathbb G|e_0$。所得集合张成 $W$。按文中点检验，每个成员均满足所有允许扭曲及其全部系数嵌入所需的整性，同时满足平凡扭曲下的共轭范数界。对给定的独立短族 $y$，只需在 $W/\operatorname{span}(y)$ 中从这一集合选取一组基的原像，数量为 $D-n$。于是选定补全向量后才能随 $(\ell,\iota)$ 作局部检验，$D=n$ 时所选族为空。本次展开验证了构造 $\omega$ 的代数步骤及两处满射的不同用途。端点清分母和格配对的既有核算可与本项合读。[点形式及投影][points] · [原文补全基][end] · [既有格指数审阅][previous]

[comparison]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/comparison-forms.tex#L1385-L1439
[adjunction]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/comparison-forms.tex#L694-L725
[onevolume]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/volumes.tex#L153-L180
[fixed]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/completion-rows.tex#L61-L103
[thickinputs]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/completion-rows.tex#L30-L59
[period]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/completion-rows.tex#L105-L262
[cusp]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/completion-rows.tex#L264-L379
[rzero]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/completion-rows.tex#L461-L505
[points]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/completion-rows.tex#L1079-L1164
[end]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/volumes.tex#L693-L720
[zhcomparison]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/docs/natural-language/sections/11-lower-volume-continued.tex#L889-L929
[zhfixed]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/docs/natural-language/sections/11-lower-volume-continued.tex#L1398-L1421
[previous]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/docs/verification-20261204/paper/INTEGRALITY-CHECK.md
