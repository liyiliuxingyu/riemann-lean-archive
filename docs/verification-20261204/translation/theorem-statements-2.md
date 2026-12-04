# 编号陈述逐条对照，第 23–43 项

按标签的 ASCII 顺序排列。两套源码均有 43 个陈述，标签一一对应，分别有 24 个引理、12 个命题、4 个定理、3 个推论。前一份截至 `lem:real-near-packing`，本份从 `lem:real-volume-kernel` 开始。本份涉及的 11 个英文章节文件均已对照 `sources.json`，其 SHA-256 与固定提交 `6aef966fdad559c5bc53141cf3820cbfb8985e44` 所登记的值全部相同。[英文底本](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/tree/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections)

下表英文行号相对于 `英文底本 sections/`，中文行号相对于 `docs/natural-language/sections/`。核对范围为陈述中的假设、量词、条件顺序、估计方向及归一化。遇有歧义，另查同一英文文件的定义或释义。此项工作未重证定理。

| 序号及标签 | 英文 | 中文 | 逐项结论 |
| --- | --- | --- | --- |
| 23　`lem:real-volume-kernel`（B.8） | real-cell.tex 1129–1144 | appendix-B.tex 1556–1563 | **上界措辞宜精确化。** 标架、嵌入、维数、对所有指定 γ 的共同非负函数与积分上界均齐。中文“控制上述体积比”没有直接写出逐点上界的方向，建议见下。 |
| 24　`lem:short-N-index`（8.3） | marked-scale.tex 375–383 | 08-short-comparison.tex 308–314 | 相符。每个嵌入、每个有限元组的量词完整；整系数重组的目标为交模，受赋值上界约束的是重组矩阵的行列式。 |
| 25　`lem:short-finite-comparison`（8.4） | marked-scale.tex 1463–1471 | 08-short-comparison.tex 837–839 | 相符。先固定 p、嵌入及严格小于给定阈值的整数 β，再取同一子模 M，使其同时适用于所有允许扭曲、交模中的 z 及每个 s。行列式代价上限无误。 |
| 26　`lem:small-columns`（8.1） | short-comparison.tex 25–29 | 08-short-comparison.tex 16–18 | 相符。张成性、全部有限处嵌入的整性、每个取值的所有共轭，以及 Weyl 范数**平方**的界均保留。 |
| 27　`lem:sum-local-loss`（8.2） | short-comparison.tex 204–206 | 08-short-comparison.tex 100–102 | 相符。对 p 求和时保留了权重 log p，方向为小于等于。 |
| 28　`prop:actual-finite-gram`（11.11） | volumes.tex 84–97 | 11-lower-volume-continued.tex 942–952 | 相符。固定素数与嵌入后，同一扭曲的每个幂均在原接收格上满足估计；严格 Selmer 条件与 ℓ 进绝对值的方向均正确。 |
| 29　`prop:data`（3.1） | opening.tex 330–346 | 03-assembly.tex 6–18 | 相符。ε 的开区间、“每个充分大的实数 x”、同一组数据、目标维数为正以及两组尺度和粗界均保留。 |
| 30　`prop:fit-twists`（9.1） | fit-twists.tex 239–259 | 09-fit-twists.tex 126–140 | 相符。每对参数可选一个同时适用的驯反分圆特征，无唯一性要求。支撑与其共轭不交且各幂支撑相同，逐 j 的检验、各分歧 P 上的两种符号、任意有限素数集上的两个总界均完整。 |
| 31　`prop:fo-lattice-return`（E.2） | first-order-return.tex 1076–1087 | appendix-E.tex 332–338 | 相符。等分量条件限定于支撑多项式非零的系统。整自同态的作用方向、正整数 d 的条件性整性结论，以及赋值等式均对应。 |
| 32　`prop:long`（3.3） | opening.tex 363–372 | 03-assembly.tex 31–39 | 相符。在秩下界和指数上界下，对所有 σ 同时成立的余体积上界推出数值不等式；`\volG`、`\Bcov` 与英文记号同义。 |
| 33　`prop:original-level-denominator`（10.1） | denominators.tex 28–43 | 10-denominators.tex 17–26 | 相符。第一组向量须在 ℓ 上方所有嵌入下为整，第二组只要求在给定嵌入处为整并满足分裂检验；投影作用在第二组，估计在原层级，指数中的源秩保留。 |
| 34　`prop:real-large-class`（B.7） | real-cell.tex 1023–1029 | appendix-B.tex 1505–1507 | 相符。稳定集合中各 n 层项满足严格判别式下界；固定三项参数后，振幅范数的上界只对选定的近项代表元求和。 |
| 35　`prop:real-peak-supplier`（B.1） | real-cell.tex 379–384 | appendix-B.tex 1219–1220 | 相符。给定实处参数与紧型后存在再生 Y，点的大小、非零要求，以及截断引理的明确 η 常数全部对应。 |
| 36　`prop:real-thin-class`（B.9） | real-cell.tex 1196–1202 | appendix-B.tex 1583–1585 | **绝对值与积分的次序待辨。** 层级、非严格判别式界、双陪集的左右作用及右侧上界一致。译稿明确把绝对值放在积分外，而英文陈述未用公式标出位置，见下。 |
| 37　`prop:short`（3.2） | opening.tex 348–361 | 03-assembly.tex 20–29 | 相符。存在同一组独立向量满足秩下界、指数界及所有复自同构下的余体积界。式中 `\B`、`\Bcov`、`\volG` 的中文宏均经核实。 |
| 38　`prop:zeros`（3.4） | opening.tex 374–382 | 03-assembly.tex 41–48 | 相符。模 8、单位剩余类、β 的严格下界均在；对每个 d 的充分大阈值容许依赖 d，结论覆盖每个特征和满足严格实部下界的每个 ρ。中文 `\Lnat` 为英文同一定义。 |
| 39　`thm:actual-comparison-forms`（11.10） | comparison-forms.tex 1385–1410 | 11-lower-volume-continued.tex 889–910 | 相符。区分 A 的满射及受限伴随的单射；复共轭下标量比的方向和平方归一化、所有分裂处的检验、避开支撑时传输 Weyl 格的嵌入次序、同一钩长整数与平凡扭曲处的界均正确。 |
| 40　`thm:actual-galois-rows`（F.1） | galois-rows.tex 639–645 | appendix-F.tex 130–132 | 相符。每对参数上列出的三类系统及其权、层级限制均有对应；有序辅助处的根串和余因子保留共同选取的要求。 |
| 41　`thm:comparison-normalized-exchange`（11.7） | comparison-exchange.tex 239–269 | 11-lower-volume-continued.tex 320–332 | 相符。符号型的秩及负指数关系、权下界、支撑恰为非空集合、对给定权不依赖驯特征和模的 x 与正 C 均齐。两侧的积分群、参数和变量次序、常数的模平方、商测度、零延拓及其他素位的真空均一致。 |
| 42　`thm:comparison-theta-exchange`（11.8，环境实际为命题） | comparison-exchange.tex 302–322 | 11-lower-volume-continued.tex 349–363 | 相符。每实处的权、非空精确驯支撑、驯特征之逆、任意第二分裂特征、Π 因子在分母以及常数独立性均在。前文第 288 行起明确 dτ 是每处给定的矩阵个数。 |
| 43　`thm:grh`（1.1） | opening.tex 4–9 | 01-introduction.tex 3–8 | 相符。所有 Dirichlet 特征、开临界带内的零点、临界线上实部等于 1/2，以及右半平面的非消失和主特征在 1 的极点例外，原译一致。 |

## 中文版处理

- **B.8，中文第 1557 行。** 英文第 1126–1127、1137–1139 行先给出带指数的体积比，再给出对所有满足条件的 $\gamma$ 同时有效的非负上界。现已明确写为“对每个这样的 $\gamma$，上述体积比都不超过 $K(A)$”。
- **B.9，中文第 1584、1621 行。** 英文第 1199、1295 行采用 *absolute cut integrals*。本次将陈述和证明统一译为“绝对截断积分”，并在命题中加注原词。原句没有用公式标出绝对值位于积分号的哪一侧。由 $|\int u|\leq\int |u|$，后者的上界自动适用于前者。从英文的非负积分估计本身不能断定原作者在该术语中约定的运算次序。

本份有 19 条未见实质差异，1 条可精确化，1 条为原文未用公式消除的术语歧义。未见整条陈述、假设段或结论段漏译。
