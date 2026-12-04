# 337 页英文手稿的中文全译审查记录

本次从英文第 141 页 §11.7 首段接续，译完第 11 章余下的 11 节、附录 A–F 和第 336–337 页参考文献。第 141 页含有此前已译的 §11.6 末尾，因此接续位置按节和段落确定。英文底本固定于提交 `6aef966fdad559c5bc53141cf3820cbfb8985e44`，英文 PDF 的 SHA-256 为 `990325b2b638b16486ab90814d2bb885b9859b95ac06d700f97f3268d29320fa`。英文各章、附录的起始页见 [PROGRESS.md](PROGRESS.md)，各输入文件的身份见 [sources.json](sources.json)。

## 全稿编号与引文

分别编译中英文源码，从两份目录核对所有编号标题的次序，从两份辅助文件逐项比较标签键、印刷编号和文献序号。另在输入树中清点定理类和证明环境。结果详见 [number-comparison.json](number-comparison.json)。

| 核查对象 | 中英文结果 |
| --- | --- |
| 编号目录 | 两版依次都有 17 个一级标题（正文 11 章、附录 6 篇）、91 个二级标题、8 个三级标题。全部编号与次序一致。另有 8 个无编号的同层次小标题。 |
| 带标签公式 | 共 210 个，编号为（1）至（205），另有（101a）至（101e）。每个英文公式标签在中文稿中都指向相同编号。 |
| 定理类陈述 | 定理 4 个、引理 24 个、命题 12 个、推论 3 个，合计 43 个；两版标签与编号一致。另各有 35 个显式证明环境。 |
| 带标签章节 | 63 个英文结构标签在中文稿中以相同键对应相同章节编号。 |
| 参考文献 | 42 条文献的引用键、顺序和编号全部一致。 |

英文共有 335 个标签，中文有 323 个。除上表三类带编号的标签外，两版还共有 5 个 `page:` 定位键。另有 14 个仅供英文排版定位的 `page:` 键，在英文正文中没有交叉引用，中文稿未设置。它们均以 `page:` 开头，具体后缀为 `parameters`、`spaces`、`spanning`、`short`、`fit-twists`、`denominators`、`volumes`、`derivatives`、`sieve`、`local`、`crystalline-defect`、`first-order-return`、`galois-rows`、`bibliography`。相应正文及书目均已译入。中文另设两个阅读定位键，`sec:covol-index` 指向 §2.1「余体积与指数」，`sec:zero-proof` 指向 §3.5「单侧判据的证明」。

## 影响数学含义的复核实例

- **§11.16 的加权类积分。** 式（101d）中，每个类的权重为其稳定子阶的倒数；紧子群上的平均用概率 Haar 测度，在全文采用的有限 Haar 测度下，极大紧子群的体积为一。若子层级 $K' \subset K$ 固定被积函数，则加权积分等于子层级类和乘以指数 $[K:K']$ 的倒数，即 $\mathcal I_K f=[K:K']^{-1}\Sigma_{K'}f$。译文保留了这三个不同位置的归一化。
- **§B.14 的 Cartan 分解。** 在末标架配对的绝对值大于一时，分解中的左右因子属于紧子群，中间因子给出非紧方向。已将此处译为「相对于紧子群的 Cartan 分解」。该节 33 个带标签公式已与英文逐项比对，包括顶层 Gram 表达式、逐层积分递推式，以及底层能量上界。用作积分和式指标的「链节」沿用第 6 章译名，其子空间定义见 §B.1。
- **§D.2 的共同符号假设。** 已补入「在每个标号处，两侧的符号相反」。此句位于四组估计之前，适用于该节的估计。该节 5 个带标签公式均已复核；周期环整除条件中的蕴含方向，以及结论中的包含关系，在译文中均与原文一致。

## 对照英文底本的文字校订

- §2.2 恢复了 $q$ 的取值范围、主特征与非主特征对应的两种 $L^\natural$ 定义，以及对每个嵌入 $\sigma$ 的量词。§3 的二次扭曲非消失论证恢复了剩余类的适用范围；在主特征情形，$s=1$ 明确为极点。§4 明确各处一对局部因子的赋值无需固定配序。
- §§5–7 澄清了源端和目标端特征的秩偏移与取逆方向，统一了离散系列、酉群的不同形式和 Eichler 错切等术语。§§8–10 恢复了标记处及分歧素理想处的量词，指明 $X_{\rm odd}$ 给出奇类群项的上界。§§11.1–11.6 区分了剩余域的特征与其乘法特征，澄清了 Hecke 非消失的取值点。
- §11.7–11.17 的 207 个英文段块均在中文中找到对应位置。§11.11 澄清同一个有理左平移同时适用于指定素数上方的所有处；§11.14 澄清两次实处卷积合起来贡献一个标量。附录 A–C 的 266 个英文段块也已逐一定位。在 B.13，$C_*$ 的表达式取自所引公式之后的定义；在 C.1，分母格由相应的全体迷向行张成。D、E、F 按小节与证明结构核对，并抽查关键推导。D 中消去的因子为可逆元，E 中所用系数环是 $\mathbf Q_\ell$ 有限扩张的整数环。
- 对文献引用，逐一保留定位号码并译出「定理」「推论」等定位词。参考文献 42 条均在原题前列出中文译名。对照英文编译所得的书目，补回第 7、14 条的编者，第 18 条的预印本标识，第 24 条的版次以及第 27 条的丛书和卷号。
- 新版全文中的跨章公式与定理引用均由 LaTeX 解析目标标签；删除了连载时期在标签缺失时显示预填号码的处理。编译结果、嵌入字体和 PDF 摘要见[构建记录](build-evidence.json)。

## §11.16 与 §11.17 的补全形式和混合行列式

- §11.16 开头将 $\Xi$ 明确为「具有相反权的代数形式」。本节后文以具有相反权的点形式测试提升，并明确写出相反权之间的 Weyl 对偶矩阵。中文见 `sections/11-lower-volume-continued.tex` 第 1368、1772–1779 行。[英文开头](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/completion-rows.tex#L4-L16) · [相反权的点检验](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/completion-rows.tex#L1089-L1123)
- §11.16 由 $j$ 过渡到 $j+1$ 时，原文分别给出两条路径各自的交换次数和所得乘子的高度代价。中文第 1624 行现明确写出 $c_{j,z}$ 的高度代价按 $j$ 个方格计。第 1696–1700 行再合并各项，得 $|d(\vartheta_\iota)/d(1)|^{-2}$ 的高度上界。[单条路径的代价](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/completion-rows.tex#L638-L645) · [因子的乘积与高度](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/completion-rows.tex#L875-L895)
- 对读 §11.16 的点检验、投影和 §11.17 全节。中文第 1788 行保留了约去 $a_{\rm W}$ 与对每个系数嵌入成立的条件。第 1792–1807 行保留了张成集全部成员共用的非零因子 $d(\vartheta)$。第 1811–1836 行先固定补全基，再对同一扭曲在 $\iota$ 与 $\iota\circ c$ 分别重组，使用相同的类代表元。$\det G_1$ 见证带因子 $(d_\iota\overline{d_\iota})^s$ 的体积平方比，两个行列式的损失合计为 $2\delta$。[点检验和投影](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/completion-rows.tex#L1125-L1164) · [三项输入和混合行列式](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/sections/volumes.tex#L693-L770)

## 复现编号核查

以下命令从本仓库根目录运行，使用 Git、Python 3 和具备 XeLaTeX、BibTeX、`latexmk`、CTeX 的 TeX 环境。示例在临时目录检出固定英文版本，保留中英文两次编译的 `main.aux` 和 `main.toc`，并另存比较结果。

```sh
set -eu
review_dir=$(mktemp -d)
english_src="$review_dir/english"
chinese_src="$PWD/docs/natural-language"

git clone -q https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis.git "$english_src"
git -C "$english_src" checkout -q --detach 6aef966fdad559c5bc53141cf3820cbfb8985e44
(
  cd "$english_src"
  xelatex -interaction=nonstopmode -halt-on-error main.tex
  bibtex main
  xelatex -interaction=nonstopmode -halt-on-error main.tex
  xelatex -interaction=nonstopmode -halt-on-error main.tex
)
python3 "$chinese_src/build.py" --outdir "$review_dir/chinese-build"
python3 "$chinese_src/audit_numbers.py" \
  --english-source "$english_src" \
  --english-build "$english_src" \
  --chinese-source "$chinese_src" \
  --chinese-build "$review_dir/chinese-build" \
  --output "$review_dir/number-comparison.json"
```

## 数学审查范围

全稿的结构、交叉引用和书目经过逐项核查，数学文字经过分节翻译和重点对读。逐行独立重证英文推导、全面复核所引定理在各处的适用条件、Yui NL0 或 Audit A/B，以及依据中文译稿重新给出 Lean 形式化，均未完成。现有 Lean 工程针对其固定提交的核验有单独记录；原论文的数学结论仍应按相应证明及其审查范围判断。各阶段的英文与 Lean 对读范围见 [COMPARISON.md](COMPARISON.md)。

## 2026 年 12 月 4 日附录与章引用复核

英文与中文附录 E 的 66 个段块、附录 F 的 36 个段块逐段对读。E.2 补明 Frobenius 列为有限列，E.3 澄清先作标量乘法，再取特征多项式的系数。F.1 区分无穷小参数的各项与局部表示的分量，F.4 明确剩余域上的特征及群对直线的作用。附录 D 的 122 对段块逐块核对数学片段和交叉引用，并对读局部跳跃窗口、杯积下降等条件。[附录 D、E、F 分项记录](https://github.com/liyiliuxingyu/riemann-lean-archive/tree/main/docs/verification-20261204/translation)

在已校正附录 F 的基础上，另核查全书 223 次标题标签引用，将 20 处指向正文章的“节”改为“章”。英文与中文的 210 个带标号公式、43 个定理类陈述和 42 条书目记录仍对应。新 PDF 为 398 页，全部 116 个书签的标题及目标页与前次构建一致。全书逐页以相同参数渲染比较，362 页的灰度图像与前次构建相同，36 页有变化。编译日志中缺字、溢出版面及未解析引用均为零。[构建记录](build-evidence.json)

## 全部 43 个编号陈述的中英对读

逐条比对了 4 个定理、24 个引理、12 个命题和 3 个推论的假设、量词、估计方向及结论。推论 10.5 将源端的秩 $r$ 与截取子空间的维数 $d_Z$ 明确分开。引理 B.8 明写体积比逐点不超过同一函数 $K(A)$。命题 B.9 的陈述和证明统一采用“绝对截断积分”，另以译注说明英文原句 *absolute cut integrals* 未用公式标明绝对值的位置。其余 40 条未发现影响陈述含义的译差。各项均附中英文文件名与行号。[陈述 1–22](https://github.com/liyiliuxingyu/riemann-lean-archive/blob/main/docs/verification-20261204/translation/theorem-statements-1.md) · [陈述 23–43](https://github.com/liyiliuxingyu/riemann-lean-archive/blob/main/docs/verification-20261204/translation/theorem-statements-2.md)

本版 PDF 仍为 398 页，同前版逐页比较，仅物理页 130、131、305、306、307 的渲染有变。116 个书签的标题、层级及目标页全部一致，41 种字体均已嵌入。另在两个干净目录独立编译，所得文件仅 PDF 尾部的文档标识不同。[逐页核查](https://github.com/liyiliuxingyu/riemann-lean-archive/blob/main/docs/verification-20261204/translation/numbered-statements-pdf.json) · [双编译结果](https://github.com/liyiliuxingyu/riemann-lean-archive/blob/main/docs/verification-20261204/translation/repeat-build.json)
