# 337 页手稿续作记录

固定版本 `6aef966fdad559c5bc53141cf3820cbfb8985e44`。原 PDF 页是每节起始页，不是中文 PDF 页。各章跨度和审查情况不可从公式编号或页数比例推算。

2026 年 12 月 4 日：依据[英文作者的引言勘误](https://github.com/yuiyuiui/Natural-Language-Proof-Generalized-Riemann-Hypothesis/commit/ff4c5ac1ad0365e83f3628c3b091d7c3676f9fe3)修正两处尺度说明。校正项取在较大的尺度 `x₁`；固定模数的素数定理控制 `x₁` 处的余项，以得到 `x` 处余项的单侧估计。其余正文和 Lean 文件未改动。

| 原文 | 原 PDF 起页 | 英文源码 | 中文状态 |
| --- | ---: | --- | --- |
| 摘要 | 1 | `main.tex` | 已译 |
| §1 引言 | 4 | `opening.tex` | 已译 |
| §2 素数幂余项与形式空间 | 4 | `opening.tex` | 已译，含引理及定义 |
| §3 四命题与应用 | 8 | `opening.tex` | 已译，含 §3.5 零点判据证明 |
| §4 比较数据 | 14 | `parameters.tex` | 已译 |
| §5 Hermitian 空间与层级 | 16 | `spaces.tex` | 已译，含 §5.1–5.3 |
| §6 主层级下的张成 | 22 | `spanning.tex` | 已译，含 §6.1–6.3 |
| §7 提升的定号表达式 | 29 | `seesaw.tex` | 已译，含 §7.1–7.6 |
| §8 整除性与短向量族 | 45 | `short-comparison.tex`、`marked-scale.tex` | 已译，含 §8.1–8.6 |
| §9 适用于下界的同时扭曲 | 72 | `fit-twists.tex` | 已译，含 §9.1–9.7 |
| §10 整关系与提升投影的分母 | 99 | `denominators.tex` | 已译，含 §10.1–10.3 |
| §11 高度和余体积下界 | 106 | `volumes.tex`及其 Rallis、rank-one、exchange、comparison、completion 子文件 | 已译，含 §11.1–11.17 及补全原向量族 |
| 附录 A 耦合 theta 导数 | 204 | `derivatives.tex`、`theta-products.tex` | 已译，含 A.1–A.6 |
| 附录 B 开胞腔和局部估计 | 218 | `sieve.tex`、`finite-cell.tex`、`real-cell.tex` | 已译，含 B.1–B.14 |
| 附录 C 局部比较 | 273 | `local.tex` | 已译，含 C.1–C.3 |
| 附录 D 行格上的晶体余循环 | 278 | `crystalline-defect.tex` | 已译，含 D.1–D.4 |
| 附录 E 一阶返回原层级 | 309 | `first-order-return.tex` | 已译，含 E.1–E.4 |
| 附录 F 行系统与列系统的 Galois 表示 | 326 | `galois-rows.tex` | 已译，含 F.1–F.5 |
| 参考文献 | 336 | `references.bib` | 已收录原书目全部 42 条，逐条附中文题名、原题与出版信息，按英文底本顺序排列 |

英文 PDF 第 2–3 页是目录，中文目录依照译文页码生成。本次从第 141 页 §11.7 接续至第 337 页书目末。见[全稿校核与构建记录](REVIEW-COMPLETE.md)。数学审稿和 Lean 独立核验另行记录。

2026 年 12 月 4 日又校正了 §11.16 的权和高度代价，对读附录 D、E、F，并统一了指向正文章的内部引用。最新版仍为 398 页。[复核记录](REVIEW-COMPLETE.md)

全书 43 个编号定理类陈述已逐项中英对读。推论 10.5、引理 B.8 和命题 B.9 的译文及说明已更新。[陈述校对](REVIEW-COMPLETE.md)
