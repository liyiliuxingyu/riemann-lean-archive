# 附录 A.1　复乘 theta 平移的局部整性

取系数嵌入 $\iota:\mathbb C\hookrightarrow\mathbb C_p$，记 $R=\mathcal O_{\mathbb C_p}$，$k=\overline{\mathbb F}_p$。本项核对引理 A.1 从光滑模型到平移商及混合导数的计算。原文使用 CM 曲线潜在好约化、好模型上自同态的延拓、复均匀化和 theta 的加法与乘子公式。这些是以下核算的输入。[英文底本][model] · [中文对应段落][chinese]

**标记点与判别式。** 在奇素数处，二挠点由平展性保持非零。在 $p=2$，$\mathcal O_K/2\mathcal O_K$ 的两个幂等元分出秩二因子；若二者在特殊纤维都连通，则二者切空间都非零，与椭圆曲线的切空间维数一矛盾。标记点在两因子上的分量都非零，故其平展分量约化后仍非零。将它移到光滑整模型的 $(0,0)$，代入方程得 $a_6=0$。Weierstrass 取逆 $(x,y)\mapsto(x,-y-a_1x-a_3)$ 固定此二挠点，故 $a_3=0$。在该点，方程两偏导分别为 $-a_4,0$，所以 $a_4$ 为单位。以其四次根缩放，再取满足 $s^2+a_1s=a_2$ 的整根作剪切，得到 $y^2+a_1xy=x^3+x$。两份保留标记点的归一化模型之间的平移量均为零，缩放满足 $u^4=1$，剪切满足 $s(s+a_1)=0$。因此从已知整的归一化模型到手稿使用的模型仍保持整性。该方程有 $b_2=a_1^2,b_4=2,b_6=0,b_8=-1$，故 $\Delta=a_1^4-64$ 为单位。原点处对 $\xi$ 的偏导为 $-1$，所以 $\xi\in R[[\phi]]$；又 $\phi'=1+3\xi^2-a_1\phi$，得 $\partial_z R[[\phi]]\subset R[[\phi]]$。[模型归一化][model]

**倍点与取上确界。** 写 $S=\sigma(z),T=\theta(z)$。给二者同除以模为 $h=\max(|S|_p,|T|_p)$ 的数。余坐标至少一个非零。第二个八次式 $(T^4-S^4)^2$ 若消失，则两坐标均非零，$r=S^2/T^2$ 满足 $r^2=1$。第一个八次式除去单位后剩 $8+a_1^2r$。在奇特征，$r=\pm1$，而 $(a_1^2-8)(a_1^2+8)=\Delta$ 表明两个因子均为单位。在特征二，$r=1$，余式为 $a_1^2\ne0$。故两式的最大绝对值为 $h^8$，即 $h(2z)=h(z)^4$。固定挠点 $y$，设 $M_a=\sup_z R_{a,y}(z)$。截面的张成公式与挠点乘子律给出 $0<M_a<\infty$。倍点恒等式逐点给出 $M_a^4\le M_a M_1$，先取 $a=1$ 得 $M_1^4\le M_1^2$，所以 $M_1\le1$。回代得 $M_a^3\le1$。取上确界无需存在最大值点。[倍点公式][double] · [有界性与乘子律][sup]

**平移商的两个系数多项式。** 取 $a=\bar\delta$ 且 $\delta y\in\Lambda$。由乘子公式和在标记点的极点阶数，商 $V_y$ 写成 $P(\xi)+\phi Q(\xi)$。在整值 $x=\xi$ 上，$h=|T|_p$，故每个纤维点上 $|V_y|_p\le1$。两根 $v_1,v_2$ 满足 $v^2+a_1xv=x^3+x$，均为整，且
$$
 (v_1-v_2)^2=a_1^2x^2+4x^3+4x .
$$
右端模 $p$ 为非零多项式，特征二时为 $\overline{a_1}^2 x^2$。避开其有限个零点，两根差为单位。两次求值相减即得 $|Q(x)|_p\le1$，回代得 $|P(x)|_p\le1$。若某一多项式有系数模大于一，除以最大模的系数可得非零的约化多项式。在无限域 $k$ 同时避开它和上述判别多项式的零点，便与求值上界矛盾。这样的剩余类可取代数数提升，因 $\iota(\mathbb C)$ 包含 $\mathbb Q$ 在 $\mathbb C_p$ 中的代数闭包。因此 $P,Q\in R[X]$，从而 $V_y\in R[[\phi]]$。[两根求值与 Gauss 范数][fibres]

**分裂处的混合导数。** 写 $\theta=e^{-L}$。加法式给出 $L''=L_2+\xi$。$\omega=(1+\sqrt{-d})/2$ 与 $\bar\omega$ 的范数相同，两平移商在 $y=0$ 的对数导数之差的一次项为 $\pm\sqrt{-d}\,L_2$。两商都是常数项一的 $R[[\phi]]$ 单位，且 $\phi'(0)=1$，所以 $\sqrt{-d}\,L_2$ 和 $d L_2$ 均整。令 $\mathcal B=R[[\phi]][L',\theta]$。由 $d\partial_z L'=d(L_2+\xi)$、$d\partial_z\theta=-d L'\theta$ 知 $d\partial_z$ 保持 $\mathcal B$，而其中每个元素在零点取整值。令 $w_i=\sum_jc_{ij}z_j/\bar\delta$。第 $i$ 个平移因子等于 $(\theta^{\delta\bar\delta}V_{y_i})(w_i)$。对这些因子的乘积，每次 $\partial_{z_j}$ 都按链式法则作用为
$$
 \sum_i\frac{c_{ij}}{\bar\delta d}\,(d\partial_{w_i}).
$$
各系数按假设为整。任意次迭代后仍是各 $\mathcal B$ 副本的元素之积的整线性组合，故原点处全部混合导数均整。这里得到的是导数值的界；换算为 Taylor 系数时还要除以多重阶乘。非分裂素处的参数同余从下一引理另行开始。[对数导数及链式法则][jet]

[model]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/derivatives.tex#L14-L80
[double]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/derivatives.tex#L82-L114
[sup]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/derivatives.tex#L116-L141
[fibres]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/derivatives.tex#L143-L159
[jet]: https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/derivatives.tex#L161-L190
[chinese]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/docs/natural-language/sections/appendix-A.tex#L9-L61
