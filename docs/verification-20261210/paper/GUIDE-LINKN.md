# 31 页导读校读：从上同调长度到几何尺寸，再到逐点误差

旧导读在“从长度预算到几何误差的一步吸收”中列出了 `HypV`、秩相等和对数吸收。原始 Lean 定理还显式使用 `LinkN`。它比较两种不同的量，一边是扭曲有限处的加权和，另一边包含上同调长度和。下文按归档提交 `52de32c549482cc6a9a97e229a7636da592a1a2f` 的原始 Lean 4.33.1 源码核对该步以及随后导读略写的逐点误差括号。[导读算术章第 229–234 行][guide1] · [第 261–305 行][guide2]

## 长度预算在哪一步成为几何估计

固定族、尺度和宿主，再固定满足提升条件的指标 $j$。令 $S=\sum'_\ell\mathrm{vvTerm}(\ell)$，$d_j$ 为 `dZ0 j`。令 $\eta_j$ 为 `etaSum L j`，它只在有限支撑中满足 $\mu(w)\ne\mu_0$ 的位置上求和，每项是对数权重、分歧指数和 $\eta_J(j,w)$ 的乘积。以下是从族条件到点态估计的三个输入。[定义第 25–63 行][global]

| 输入 | 在证明中取得什么 |
| --- | --- |
| `HypV` | 在所有充分大的尺度和所有宿主上给出 `VVle`。通过 `vvRecord` 得到 `ShaFinOdd`、可求和性和 $S\le\sqrt b$。 |
| `LinkN` | 对该族选择一个实数 $C$ 和一个阈值。超过阈值后，对每个满足 `ShaFinOdd` 的宿主及每个允许的 $j$，可求和性给出下面的第一个不等式。 |
| `SmallLevelRankEq` | 在自身阈值之后，对所有这些宿主和 $j$ 有 $d_j=D_0$。 |

写 $y=x^\varepsilon$。在源码的局部尺度中 $x>1$、$y\ge1$、$b\ge1$、$f,m\ge1$、$N_c\ge0$，且 $B_0=fmb y$。增大阈值使 $(\log x)^2\le y$。由 `LinkN_at` 和秩相等得到

$$
\eta_j\le D_0\bigl[C\{fmb y^2+(\log x)^2N_c\}+S\bigr].
$$

花括号内非负，且至多 $y(B_0+N_c)$。此外，$S\le\sqrt b\le b\le B_0\le y(B_0+N_c)$。即使 $C<0$，也可以先用 $C\le|C|$，再放大非负花括号。由 $D_0\ge0$ 得

$$
\eta_j\le D_0(|C|+1)y(B_0+N_c).
$$

这恰好给出 `DIVinN_at`。对族取长度预算、`LinkN`、秩相等、对数吸收和族自身尺度阈值的最大值，得到 `DIVinN`，同一族内使用统一常数 $|C|+1$。[从长度条件取得三个结果][vv] · [点态不等式与族阈值][div]

**导读第 234 行的补正读法。** 在选定的同一族上，先由 `HypV` 取得长度有限、可求和及其预算，再以 `LinkN` 将 $\eta_j$ 与该预算联系，最后利用秩相等及对数吸收得到 `DIVinN`。在 `topDesWin` 的九个条件中，`LinkN` 是单列的 `hN`，应用合取时称 `aN`，与 `aZ` 一起送入 `divinN_of_hypV`。`shapeWin` 调用此定理时传入 `nRest`。[同族的实际调用][des] · [调用处的实参][shape]

还可以从定义追到 `LinkN` 的一个上游入口。`ConclF` 要求一个统一 $C,x_0$，超过阈值后对每个满足长度有限条件的宿主，存在一份满足局部结论的 `HubData`。证明 `GlobalTheory.LinkFam.main` 先用这些见证得到族的 `AdmF`，再调用 `stmtF_holds` 和 `linkN_of`。最后的 `export_link_iff_family` 原样保留常数和阈值，将可求和性与提升指标的传参顺序调换，得到 `OrbitValuationBound` 和 `LinkN` 的等价。要继续审阅局部见证给出估计的数学内容，可从 `admittedStatements_of_localBoundsConclusion_alt` 和 `stmtF_holds` 的证明体开始。[局部见证][conclf] · [从局部结论到族界][linkfam] · [两个族条件的双向转换][export]

## 导读中的误差括号具体是什么

沿 `ChainTied → CoreAtH → ch_top` 的原始路线，令 $n=|A|$、$t=|TT|$、$t_2=|T_2|$，$a,b,k$ 表示同一记录中的尺寸参数，$m$ 是提升次数。这里的标量 $a$ 对应 `Dd.a`，采样权函数在源码中另作参数。对每个 $u$，`IdentU` 先统一采样权、各提升的权、欧拉常数、一个对数导数实部及算术求和。用两份显式双射重排有限和后，得到 $\mathrm{gapA}(\mathrm{tr}(u))=\mathrm{ASK}(u)-\mathrm{Main}(u)$。[识别条件][ident] · [重排及相减][chtop]

1. `LChain.SizeData₂` 是十一项合取，依次为 `HidaSetting`、`DIV`、`EComp5`、`HComp`、`Count5`、`Slopes`、`QuotientSlopeBoundsWith`、`LossBounds`、`SlopeIneq`、`HHBound`、`FParams`。`each_unit_bound_statement` 给出 $\mathrm{ASK}(u)\le\mathrm{Main}(u)+\mathrm{ErrX5at}(u)$。这一步使用逐点损失的两个分量和加权均值界，乘以 $(1-\bar\delta)^{-1}4\log(1+x^{c_{HH}})$ 时用到 $\bar\delta<1$ 以保持不等式方向。[十一项输入][size] · [结论类型][point] · [证明第 175–197 行][each]
2. `ErrWindows` 除了尺度范围和系数界，还给出 $(\bar\eta+4\sqrt{\bar e})x^{c_{HH}}b\le Kx^\varepsilon t a$。`LargeX` 另要求 $\log x\le x^\varepsilon$ 及 $200(1+K)^2(1+c_{HH})(1+e_K)\le x^\varepsilon$。代入 `errX5at_le` 得 $\mathrm{ErrX5at}(u)\le x^{(C.eDiv+C.eLoss+3)\varepsilon}\mathrm{ErrText}$。源码第 653–658 行将幂明确拆成五个因子。其中三个额外的 $x^\varepsilon$ 总共贡献指数 $3\varepsilon$。[窗口和大尺度定义][err] · [误差估计与指数拆分][errpf]
3. 由顶部索引与 $TT$ 的双射，$n_T=t$。此时 $\mathrm{ErrText}=t a(1+m^2/k)+m(B_0+N_c)$。`BNBoundsU` 的两个分量分别控制 $B_0$ 和 $N_c$，且 $m\ge0$，从而得到导读略写的括号
   $$
   \mathcal B(x)=t a(1+m^2/k)
      +m\left(2nmbx^\varepsilon+
        \frac{t_2 k b x^\varepsilon}{n(n x^{-\varepsilon})}\right).
   $$
   由于 $x>0$，乘上原来的幂保持方向。这样才得到 $\mathrm{gapA}(\mathrm{tr}(u))\le x^{(C.eDiv+C.eLoss+3)\varepsilon}\mathcal B(x)$。在具体的 `tiedCore_of_chainTied` 中，构造取 $\mathrm{tr}=\mathrm{id}$，所以指定 $s\in A_0$ 时可直接选 $u=s$；抽象的 `CoreAtH` 仅要求每个这样的 $s$ 有原像。[两项基数上界][ident] · [括号定义][bracket] · [最后三步不等式][chtop] · [具体选取][tied]

本次逐项对照了上述原始源码和导读。更上游的局部见证、逐单位界采用的几何斜率估计、以及长手稿中的对应构造仍需独立审阅。

[guide1]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/chapters/arithmetic.tex#L229-L234
[guide2]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/chapters/arithmetic.tex#L261-L305
[global]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/lean/original/src/Formalism/SharpRestriction/GlobalTheoremInputs.lean#L25-L63
[vv]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/lean/original/src/Development/AutomorphicArithmetic/CharacterBoxes/DivinNOfHypV.lean#L10-L57
[div]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/lean/original/src/Development/AutomorphicArithmetic/CharacterBoxes/DivinNOfHypV.lean#L76-L130
[des]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/lean/original/src/Development/AutomorphicArithmetic/CharacterBoxes/DesWin.lean#L11-L31
[shape]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/lean/original/src/Development/AutomorphicArithmetic/CharacterBoxes/ShapeWin.lean#L41-L49
[conclf]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/lean/original/src/Development/AbelianVarietyTheory/Definitions/NonGaloisDescent/BoundAtTwoThreeFamily.lean#L141-L143
[linkfam]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/lean/original/src/Development/AbelianVarietyTheory/Proofs/InertiaEigenvalues/LinkNAlongFamilyOfLocalBounds.lean#L11-L17
[export]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/lean/original/src/Formalism/SharpRestriction/LevelLetterCocycles/ThetaScalarFamilyOfEigenvalue.lean#L26-L46
[ident]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/lean/original/src/Development/AutomorphicArithmetic/DedekindLFunctions/SplitInertia.lean#L67-L77
[chtop]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/lean/original/src/Development/AutomorphicArithmetic/DedekindLFunctions/LandauTheorems/ChTop.lean#L11-L72
[size]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/lean/original/src/Formalism/SizeWindowBrackets/SChain.lean#L17-L19
[point]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/lean/original/src/Formalism/SizeWindowBrackets/QuotientSlopeBoundsWith.lean#L72-L75
[each]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/lean/original/src/Formalism/SizeWindowBrackets/ChainSlopeWindows/LevelOfCongruence.lean#L175-L197
[err]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/lean/original/src/Formalism/SizeWindowBrackets/ErrorFormsWeakWindowsFalse.lean#L16-L52
[errpf]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/lean/original/src/Formalism/SizeWindowBrackets/ChainSlopeWindows/PChain.lean#L613-L672
[bracket]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/lean/original/src/Formalism/SizeWindowBrackets/ErrorFormsWeakWindowsFalse.lean#L133-L135
[tied]: https://github.com/liyiliuxingyu/riemann-lean-archive/blob/52de32c549482cc6a9a97e229a7636da592a1a2f/project/lean/original/src/Development/AutomorphicArithmetic/PrimitiveCosets/LevelGmLeOnFamilyScales.lean#L13-L26
