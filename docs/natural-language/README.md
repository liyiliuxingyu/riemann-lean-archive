# Dirichlet 广义黎曼猜想自然语言证明中文稿

**中文全译本，共 398 页。** 底本为 337 页英文修订稿，涵盖摘要、正文第 1–11 节、附录 A–F 和全部 42 条中外文题名对照的参考文献。各定理和公式沿用原编号。文中的“阅读补注”为中文稿所加。

- [中文 PDF](GRH-natural-language-zh.pdf) · [可编辑 TeX 入口](main.tex) · [分章源码](sections/)
- [纸面与 Lean 对照、依赖审阅](COMPARISON.md) · [全书覆盖表](PROGRESS.md) · [固定来源与摘要](sources.json) · [PDF 构建记录](build-evidence.json)

底本不是此前的 322 页稿，而是 2026 年 11 月 30 日发布的 [337 页修订稿](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/proof-of-GRH.pdf)，固定英文提交 `6aef966fdad559c5bc53141cf3820cbfb8985e44`。原证明署名 Levent Alpöge 与 Claude，英文阐述为 Kaiwen Jin。见[变更记录](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/blob/6aef966fdad559c5bc53141cf3820cbfb8985e44/CHANGELOG.md)。

## 构建

装有 XeLaTeX、默认 CTeX/Fandol 字体和 latexmk 的 TeX Live 环境可直接执行：

```bash
python3 docs/natural-language/build.py
```

结果写到本目录 `build/main.pdf`，不会覆盖已发布的 PDF。若本地已检出仓库的 `project/texmf/`，脚本自动用于补充中文排版资源。使用已有私有 XeLaTeX 配置时，可用 `--tex-env` 指向相应 JSON 环境。编译过程不用联网，不执行 shell escape。

## 验证范围

本次补全第 11.7–11.17 节及六个附录，并复核全稿的定理、公式编号、交叉引用和书目。[全稿校核记录](REVIEW-COMPLETE.md)列出实际检查范围。[31 页说明与全译本对照](READING_CROSSWALK.md)可按问题定位短稿所压缩的依赖。英文稿的固定模数办法与紧凑 Lean 窗口法的差异见[论证对照](COMPARISON.md)。

## 署名和许可

本目录中文稿基于上述英文阐述，进行了中文翻译、重排和补注。按上游说明，英文阐述及对应改编采用 [CC BY 4.0](LICENSES/CC-BY-4.0.txt)，改编自 Lean 上游的材料另受 [Apache 2.0](LICENSES/Apache-2.0.txt) 约束。保留[上游 NOTICE](LICENSES/NOTICE)。原作者未为本中文稿背书。
