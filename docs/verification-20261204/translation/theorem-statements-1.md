# 正式定理类陈述的中英对照（标签序 1–22）

固定英文提交 `6aef966fdad559c5bc53141cf3820cbfb8985e44`。从英文 `sections/` 和中文 `docs/natural-language/sections/` 各提取 `theorem`、`lemma`、`proposition`、`corollary` 的完整环境，均为 43 项，标签集合相同。按标签的 ASCII 字典序分工，本表覆盖第 1 至 22 项，以 `lem:real-near-packing` 结束；第 23 项从 `lem:real-volume-kernel` 开始。环境类型与印出编号均按两版源码及各自的 `main.aux` 核对。表内行号包括环境的首行和末行。

逐项对照发现一处可能误读源端秩的措辞，其余 21 项未见改变数学陈述的译差。以下记录给出可以直接回到源码核对的条件与结论，覆盖陈述本身。

## 推论 10.5 的秩指向源端

英文 `denominators.tex:378` 用 “the rank-$r$ cut” 指代第九章定义的第一类截取。审阅时中文 `10-denominators.tex:197` 写作“设 $Z=Z_{j,\xi}$ 为秩 $r$ 的截取子空间”，容易读成该子空间本身的维数为 $r$。英文 `fit-twists.tex:16–17,35–37,56–57,77–78` 把 $r$ 赋给源端，截取子空间是辅助提升的像。英文 `denominators.tex:7–10` 另记其复维数为 $d_Z$，而推论上界的指数中同时出现 $d_Z$ 与 $r$。中文版已改为“设源端秩为 $r$，令 $Z=Z_{j,\xi}$ 为相应的截取子空间”。

## 逐项记录

| 顺序 | 环境及印出编号 / 标签 | 英文文件与行号 | 中文文件与行号 | 条件与结论对照 |
| ---: | --- | --- | --- | --- |
| 1 | 推论 10.5 · `cor:original-level-gram` | `denominators.tex:377–392` | `10-denominators.tex:196–205` | 须澄清 $r$ 的归属，见上文。其余前提均保留：$(B^*)\rvert_Z$ 单射、$BB^*Z$ 通过分裂检验；对每个嵌入，表坐标在共轭嵌入处整时，像在给定嵌入处整。结论中的指数为 $d_ZrB_\ell\log\ell$。 |
| 2 | 推论 B.4 · `cor:real-absolute-tail` | `real-cell.tex:628–636` | `appendix-B.tex:1321–1323` | 先固定 $c,s$ 得到绝对收敛。对任意稳定的有理项集合，先积分核之差的范数，再对 $c'$ 求和，上界保留因子 $1/2$。加权版本仍要求每个左右幺幂轨道上的非负可测权重之和为一。 |
| 3 | 引理 A.1 · `lem:cm-integral-algebra` | `derivatives.tex:35–50` | `appendix-A.tex:16–23` | “每个嵌入”适用于三次方程的整性与判别式为单位。微分保持指定幂级数环；平移公式要求 $\delta\ne0$ 及 $\delta y\in\Lambda$。末句约束的是 $\sqrt{-d}L_2$ 的整性。 |
| 4 | 引理 A.2 · `lem:cm-nonsplit-parameter` | `derivatives.tex:192–212` | `appendix-A.tex:63–75` | 条件为 $p\ge13$ 且不分裂；惰性与 $p=d$ 两种情形的 $e$ 分别为 2、1。对每个与 $p$ 互素的正整数 $n$，先选单位 $N_p$ 和有指定赋值的 $\kappa$，再对所有满足 $ny\in\Lambda$ 的 $y$ 使用同一正规式。 |
| 5 | 引理 11.9 · `lem:comparison-classwise-match` | `comparison-forms.tex:490–499` | `11-lower-volume-continued.tex:549–556` | 比例因子 $\kappa_\eta$ 对所有 $i,g'$ 通用；平方模乘 $\Gamma_j(\eta)$ 等于与 $\eta$ 无关的 $C_j$。两个独立性条件均保留。 |
| 6 | 引理 11.1 · `lem:comparison-rallis-injective` | `comparison-rallis.tex:201–218` | `11-lower-volume.tex:123–132` | 单射断言先覆盖指定实型的整个速降主层级空间，然后专门用于每个 $u_{\eta,j}$。配对所用的公共标量含 $\lvert R\rvert^{-nr}$；陪集所对应子群的整性和代表元的支撑均在指定素位集合以外。 |
| 7 | 推论 11.2 · `lem:comparison-rallis-real-convolution` | `comparison-rallis.tex:434–453` | `11-lower-volume.tex:212–218` | 两种许可情形为源端定号，或接收端定号且分裂标记处有本原支撑。保留 $n>2r$、$w<n-r$、紧开子群示性函数的非零常数倍、源形式的 $J$ 不变性和 $k$ 的可积性。结论是每个源点的卷积等于零。 |
| 8 | 引理 A.3 · `lem:coupling` | `derivatives.tex:352–381` | `appendix-A.tex:129–145` | 惰性时取奇数 $j$，分歧时取 $j\ge0$。消去关系只要求相应的 $p^j\le B$，同时模 $\pi$ 并舍弃高于 $B$ 次的项；指数级数的整性含第 $B$ 次。末句关于非零系数的充要条件保留惰性和 $\beta$ 为单位两项前提。 |
| 9 | 引理 10.4 · `lem:denominator-cofactor` | `denominators.tex:216–243` | `10-denominators.tex:114–128` | 先对每个 $g$ 在规定范围内选平移指数，再取行列式为单位的开邻域。有限个竞争系统共同满足同余和特征值一的条件；在该邻域内作逐系数严格比较。余因子整且在 1 处为单位，允许乘整标量使其值为 1。 |
| 10 | 引理 10.3 · `lem:denominator-hecke-string` | `denominators.tex:193–197` | `10-denominators.tex:103–105` | 分裂、球形、$w\nmid\ell$ 及归一化 Frobenius 有特征值 1 均为前提；根为 $a_w(Nw)^i$，范围 $0\le i<t_{\rm in}$ 不含右端点。 |
| 11 | 引理 2.1 · `lem:distribution` | `opening.tex:142–148` | `02-remainder.tex:85–91` | 对前述素数幂权重，$\lvert B\rvert$ 乘的是 $R_{q_0}(x)-R_{q_0}(x_1)$；另加 $\lvert A\rvertR_1(x_1)$，外有共同因子 $a$。两种尺度、相减方向和精确等号均一致。 |
| 12 | 引理 11.4 · `lem:exchange-column-tests` | `comparison-exchange.tex:136–151` | `11-lower-volume.tex:821–829` | 保留 $sX=1$、矩阵的行列次序、非单位处取零和 $\chi^{-1}$。结论为平移张成的空间包含每个符合本原支撑及右变换律的局部常值函数，包含方向正确。 |
| 13 | 引理 11.6 · `lem:exchange-equal-rank-constant` | `comparison-exchange-global.tex:11–14` | `11-lower-volume-continued.tex:266–268` | 保留驯支撑非空、$v$ 速降。所称常数是相对于 $g$ 而言。 |
| 14 | 引理 11.3 · `lem:exchange-finite-partners` | `comparison-exchange.tex:47–72` | `11-lower-volume.tex:773–790` | 取 $k^{-1}$ 的末 $a$ 行和 $k$ 的前 $b$ 列；商环内的两个自变量分别先作 $X_2^{-1}X_1$、$-Y_2Y_1^{-1}$ 再约化。不可逆时对应函数为零，配对等式的特征与构造公式的逆特征均保留。 |
| 15 | 引理 11.5 · `lem:exchange-fourier-determination` | `comparison-coefficients.tex:36–55` | `11-lower-volume.tex:875–883` | 分别核对外部各处的右不变性、所选处的左平移及共轭处的逆伴随；不变性须遍及每个正交的适配双曲平面。假设的消失点和结论中无穷处及指定有限处分量为一的点，两组条件均保留。 |
| 16 | 引理 9.2 · `lem:fit-strict-selmer` | `fit-twists.tex:266–291` | `09-fit-twists.tex:144–157` | 第一条 Galois 假设下只取一个扭曲用于所有 $j$。每个 $i$ 先选 $\gamma_i,s_i$，在任意充分大的系数环上再取供所有 $j$ 共用的格；$s_i-1$ 为单位。严格余循环的非分歧、晶体及指定元处取零三条件，以及长度上界均保留。 |
| 17 | 引理 E.1 · `lem:fo-aux-local` | `first-order-return.tex:185–200` | `appendix-E.tex:62–73` | 按 $j$ 选保格算子，按 $u$ 选 $Z_{j,u}$。两条同余均在整自同态环中模 $m_\nu$，另外两条零等式在特征零的形式空间成立。算子次序和与其他辅助处算子的可交换性均一致。 |
| 18 | 引理 10.2 · `lem:graph` | `denominators.tex:82–88` | `10-denominators.tex:48–51` | Galois 群逐列左乘。每个满足所列关系的行余循环，来自某个稳定子格中的晶体余循环，等变映射从 $Y$ 指向 $T/aT$。 |
| 19 | 引理 B.5 · `lem:real-cell-Haar` | `real-cell.tex:701–711` | `appendix-B.tex:1358–1364` | 只在 $\Delta(Z)>0$ 的区域给出 Haar 测度；坐标的逆取在整个右侧乘积上，密度中 $\Delta$ 的指数为 $k-1$。商上的测度归一为概率，结果与 $H_0$ 代表元无关。 |
| 20 | 引理 B.6 · `lem:real-cell-contraction` | `real-cell.tex:795–814` | `appendix-B.tex:1395–1408` | 先要求存在同一 $y$ 使它与 $\gamma^{-1}y$ 都在盒内，再选紧集、$t$ 的概率分布及有限测度，供任意有界可测 $a$ 使用。期望的平方范数、总质量的上界和末句的“几乎必然”三层结论均一致。 |
| 21 | 引理 B.2 · `lem:real-cutoff` | `real-cell.tex:448–471` | `appendix-B.tex:1254–1270` | 峰值及衰减两组输入、系数参数的绝对值上界、$b\ge2000$ 和 $r+L+1\le b^4$ 均保留。坐标按指定平方范数归一；尾项以平方范数估计，额外因子 $b^{-3r^3f}$ 仅在 $W\ne V$ 时适用。 |
| 22 | 引理 B.3 · `lem:real-near-packing` | `real-cell.tex:575–587` | `appendix-B.tex:1306–1311` | 先固定不同标号，仅要求正权重标号各有代表；同一代表在每个无穷处满足盒条件及 $\sigma$ 上界。标架之差在同一个 $D$ 维实子空间中，逐项非负权重满足上界时，总和至多为 $a b^{6n^2D}$。 |

在这 22 项中，另提取到 22 个独立展示式；除引理 2.1 的内部圆括号使用不同的 TeX 尺寸命令外，忽略空白后的展示式相同。中英行内数学的逐条多重集只在引理 9.2 有一处差异：译文将该系数素数处的 Galois 实现明写为“$\ell$-进实现”。人工对照同时检查了公式以外的条件、指代和结论。
