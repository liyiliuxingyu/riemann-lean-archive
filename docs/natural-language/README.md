# Dirichlet 广义黎曼猜想自然语言证明中文稿

**当前范围：摘要及英文原稿第 1–5 节，覆盖原 PDF 第 1、4–22 页的相应部分。** 中文五章对应原文五节。中文稿采用默认 `ctexbook`，保留原论证结构、公式、假设和局部引文。加写的内容以“阅读补注”标出。

- [中文 PDF](GRH-natural-language-zh.pdf) · [可编辑 TeX 入口](main.tex) · [分章源码](sections/)
- [纸面与 Lean 对照、依赖审阅](COMPARISON.md) · [全稿续作表](PROGRESS.md) · [固定来源与摘要](sources.json) · [PDF 构建记录](build-evidence.json)

底本不是此前的 322 页稿，而是 2026 年 11 月 30 日发布的 [337 页修订稿](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/proof-of-GRH.pdf)，固定英文提交 `6aef966fdad559c5bc53141cf3820cbfb8985e44`。原证明署名 Levent Alpöge 与 Claude，英文阐述为 Kaiwen Jin。见[变更记录](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/CHANGELOG.md)。

## 构建

装有 XeLaTeX、默认 CTeX/Fandol 字体和 latexmk 的 TeX Live 环境可直接执行：

```bash
python3 docs/natural-language/build.py
```

结果写到本目录 `build/main.pdf`，不会覆盖已发布的 PDF。若本地已检出仓库的 `project/texmf/`，脚本自动用于补充中文排版资源。使用已有私有 XeLaTeX 配置时，可用 `--tex-env` 指向相应 JSON 环境。编译过程不用联网，不执行 shell escape。

## 验证范围

本批完整译出第 5 节及其三个小节，包括自对偶格的构造、权与 Haar 测度、范数一环面的特征及有限层级 theta 提升。段落和公式核对见[第 5 节校对记录](REVIEW-05.md)。短提升族、正维数、下界等输入的完整论证在后续英文节及附录，尚未全部译入。英文稿采用固定模数素数定理的部分与紧凑 Lean 的窗口论证分别记录。没有执行 Yui 的完整 NL0 / Audit A 或重新形式化，也没有修改已验证的 Lean 源码。

## 署名和许可

本目录中文稿基于上述英文阐述，进行了中文翻译、重排和补注。按上游说明，英文阐述及对应改编采用 [CC BY 4.0](LICENSES/CC-BY-4.0.txt)，改编自 Lean 上游的材料另受 [Apache 2.0](LICENSES/Apache-2.0.txt) 约束。保留[上游 NOTICE](LICENSES/NOTICE)。原作者未为本中文稿背书。
