# 中文版内部章、节引称核对

范围为 `docs/natural-language/main.tex` 和其中读入的 18 份 `sections/*.tex`。按实际读入次序识别编号标题及随后的标签，附录从 `\appendix` 起算。用同一版本已编译的中文 `main.aux` 核对标签的印出号码和超链接层级。65 个章节标签及紧随标题的 2 个页定位标签全部吻合；其中正文的单个章号印作汉字。

## 修订结果

对指向标题的 188 次 `\ref` 与 35 次 `\upref` 分别检查前后引称。后一个宏在主文件第 28 行定义为仅输出第一参数的 `\ref`；编号区间两端和并列的两个引用均按各自标签计数。

| 引用目标和修饰 | 修订前 | 修订后 |
| --- | ---: | ---: |
| 正文章，称“章” | 68 | 88 |
| 正文章，误称“节” | 20 | 0 |
| 附录章，称“附录” | 27 | 27 |
| 节，称“节” | 100 | 100 |
| 附录内的节，写成“附录 A.4”等 | 8 | 8 |
| 合计 | 223 | 223 |

本轮从附录 F 已单独修订的中文稿起算。该附录先前改正的四处章、节引称已在起始计数中归入“章”。

## 20 处修改的位置

下表列出中文源码行号。每处只把引用后的“节”改为“章”，当前文件的行号与修改前相同。

| 文件（均在 `sections/`） | 行号 → 所引章 | 次数 |
| --- | --- | ---: |
| `08-short-comparison.tex` | 6 → 五；37 → 五；39 → 六；879 → 五；896 → 七；911 → 四；924 → 六 | 7 |
| `appendix-A.tex` | 251 → 五 | 1 |
| `appendix-B.tex` | 472 → 五；577 → 六；1316 → 六 | 3 |
| `appendix-C.tex` | 21 → 六；111 → 五 | 2 |
| `appendix-D.tex` | 4 → 十；16 → 十；27 → 十；46 → 五；986 → 四；1089 → 十 | 6 |
| `appendix-E.tex` | 210 → 十 | 1 |

两遍扫描之间的 20 项替换均只改变一个汉字。各引用命令、两种宏的参数、标签、公式、引文和换行保留原样。另逐处检查明确使用原文编号的叙述（如主文件第 54 行、第二章第 122、204 行、第三章第 94–95 行）以及外部文献的节号，均保留其原有指代。

## 标签映射

首列为本书章号。各单元格的数字为小节印出号码。两个以 `page:` 开头的键虽紧随章节标题，但没有正文引用。其余 65 个键中，16 个附在章标题、48 个附在节标题、1 个附在小节标题。

| 章 | 章标题标签 | 下级标题的号码与标签 |
| --- | --- | --- |
| 一 | `page:opening` | — |
| 二 | `sec:data` | 2.1 `sec:covol-index`；2.2 `sec:notation-conventions` |
| 三 | `sec:assembly` | 3.5 `sec:zero-proof` |
| 四 | `sec:parameter-choice` | 4.3 `sec:archimedean-size` |
| 五 | `sec:hermitian-spaces` | — |
| 六 | `sec:spanning` | 6.3 `sec:principal-traces` |
| 七 | `sec:seesaw`、`page:seesaw` | 7.2 `sec:seesaw-projections`；7.5 `sec:paired-arrow-evaluation` |
| 八 | `sec:short-comparison` | 8.2 `sec:short-projection`；8.4 `sec:short-integral-columns`；8.5 `sec:short-conjugate-size` |
| 九 | `sec:fit-twists` | 9.1 `sec:fit-galois`；9.2 `sec:fit-pencils`；9.3 `sec:fit-specialization`；9.4 `sec:fit-euler-insertion`；9.5 `sec:fit-one-character`；9.6 `sec:fit-odd-cocycles`；9.7 `sec:fit-summation` |
| 十 | `sec:denominators` | — |
| 十一 | `sec:lower-volume` | 11.3 `sec:comparison-rallis`；11.4 `sec:rank-one-height`；11.5 `sec:comparison-exchange`；11.6 `sec:exchange-fourier-determination`；11.7 `sec:exchange-top`；11.8 `sec:exchange-one-plane`；11.9 `sec:exchange-equal-rank`；11.10 `sec:exchange-polynomials`；11.11 `sec:comparison-forms`；11.12 `sec:actual-finite-gram`；11.14 `sec:weighted-triangle`；11.16 `sec:completion-rows` |
| A | `app:coupled-derivatives` | A.1 `sec:cm-theta`；A.4 `sec:theta-period`；A.5 `sec:standard-theta-products`；A.6 `sec:arch-theta-conjugates` |
| B | `app:poisson` | B.1 `sec:open-cell-coordinates`；B.4 `app:unipotent-measure`；B.6 `sec:link-discriminant`；B.7 `sec:link-count`；B.9 `sec:finite-cell-measures`；B.10 `sec:finite-cell-fourier`；B.11 `sec:finite-cell-bottom`；B.12 `sec:finite-cell-packets`；B.13 `sec:finite-cell-energy`；B.14 `app:real-cell`；B.14.1 `sec:real-bessel-existence` |
| C | `app:local` | C.3 `sec:infinite-tests` |
| D | `app:crystalline-defect` | — |
| E | `app:first-order-return` | E.1 `subsec:fo-local-operator`；E.2 `subsec:fo-ordered-places`；E.3 `subsec:fo-first-order-coefficient`；E.4 `subsec:fo-exact-return` |
| F | `app:galois-rows` | — |

B.4、B.14 的键以 `app:` 开头，但实际目标为节；E.1–E.4 的键以 `subsec:` 开头，但实际目标同样为节。可由对应的标题声明和 `main.aux` 中的 `section.B.4`、`section.B.14` 及 `section.E.*` 复核。
