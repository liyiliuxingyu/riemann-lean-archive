# 原始 Lean 工程 PR #1 的局部模块核验

在 GitHub Actions 手动运行 **Original Lean PR 1 local module comparison**。输入固定为 `liyiliuxingyu/riemann-lean-archive` 的基线 `b32465bf0a42b702d7834fbb5f983fe413fa5aa6`、候选 `550ee3100e5b5460da2d373a80a5fffe2c2377f2`。脚本校验每个选定源码和配置文件的 Git 对象 ID，从两个版本的原始文件分别构建。Lean 的版本为 4.33.1，Linux 发布包按 SHA-256 校验。依赖按原始 `lake-manifest.json` 锁定，Mathlib 的提交为 `0df444a360eaa60ab8c11dca51a86af692955474`。两个版本共用同一份外部缓存，各用独立的本工程编译产物目录。

| PR 涉及的模块 | 基线本工程闭包 | 候选本工程闭包 | 实际检查范围 |
|---|---:|---:|---|
| `ClaimStrip` | 2 | 3 | 两边编译，比较 4 个定理 |
| `DirichletLZeroSymmetry` | 5 | 6 | 两边编译，比较 2 个定理 |
| `ContinuousConstSMulQuotient` | 2 | 2 | 两边编译，比较 1 个定理 |
| `GammaFactor` | 此文件尚不存在 | 1 | 编译候选，导出 1 个定理 |
| `CritLine` | 14,301 | 14,302 | 两边核对源码对象，此次不编译 |

计数包含目标本身。合并重叠依赖后，编译顺序内有基线 9 个、候选 10 个原工程模块。`CritLine` 的计数来自固定源码的导入图，其旧版 `Formalism.VW.gammaFactor_ne_zero` 随该模块排除。候选同名定理可从新的 `GammaFactor` 模块导出。核验器直接逐个调用 `lean`，工作流借 `lake exe cache get Mathlib` 下载或复用 Mathlib 官方缓存，缺少外部编译产物时报告失败。

成功运行后下载 `original-pr1-real-modules-…` 产物。`plan.json` 列出经哈希核验的源文件、选择的编译顺序与排除项。`compiled.json` 和两个编译日志记录版本、依赖提交、工程选项和已编译模块。`baseline-api.json`、`candidate-api.json` 保存所选定理的完整内核类型表达式、宇宙参数及 Lean 的 `collectAxioms` 结果。`comparison.json` 核对七个共有定理的类型，仅剥离绑定变量名中的编译器宏作用域，并单列可能的公理集合变化。若出现 `propext`、`Classical.choice`、`Quot.sound` 之外的公理，检查会失败。覆盖范围为这批局部接口，未重编整个工程，未核验从 `CritLine` 导出的旧证明。

手动工作流提供三个范围。选择 `small-source-closures` 即运行上表中的三个小闭包。默认选择 `critline-frozen-imports` 时，工作流从第三方冻结缓存恢复基线 `CritLine` 的 14,301 个本工程模块，使用固定清单逐个验证 LTAR 的 SHA-256，并把解出的每个 `.olean` 与 MIT 独立公布的清单逐一比对。MIT 构建的绝对目录会写入部分 `.olean`，所以逐项记录差异。该模式需要足够的磁盘保存冻结的 `.olean` 和 Mathlib 缓存。

随后，冻结依赖模式以未修改的基线源码重新编译 `CritLine`。它再用候选的真实源码重新编译 `GammaFactor` 和 `CritLine`。两次均导出 `Formalism.VW.gammaFactor_ne_zero`、`Formalism.VW.critLine`、`Formalism.VW.rh_of_every` 的实际类型和公理，结果在 `critline-comparison.json`。候选闭包有 14,302 个工程模块，其中 5,899 个的源码或传递导入涉及本次修改。此模式使用冻结的 `EveryCharacter` 等上游模块，不构成这 5,899 个模块全部按候选源码的重建。若某版本重新编译或导出失败，工作流返回失败，保留现有日志。

`derive-critline-plan.py GIT_DIR OUTPUT.gz` 可以从含有两个固定提交的 Git 对象库重建顺序表。它校验完整五卷原工程导入索引、909,822 条导入记录和候选五个文件的实际导入。解压后 JSON 的 SHA-256 为 `ce2a79489b32355592208b48188f41e57245eca7a4d745373b7a3513fe450a84`。在已安装固定 Lean 的 Linux 主机上，`python3 critline.py WORKDIR --target-artifacts-only` 只恢复 `EveryCharacter`、`RhOfRight`、`CritLine` 三个缓存文件，供内核级检验使用。

选择 `critline-kernel-replay` 时只恢复三个独立列入 MIT 清单的冻结对象，另从候选真实源码编译 `GammaFactor`。Lean 的 `Environment.replay` 从这三个目标常量的实际类型和完整证明项递归选出本工程常量，先核验原始证明项，再以候选的同名定理替换旧证明项重验。该过程以锁定的 Mathlib 外部声明为输入；`kernel-replay.jsonl` 保存两个环境的所有被重放工程常量及三个定理的类型、宇宙参数和传递公理。

主分支更改本工作流或核验脚本时，GitHub 自动运行 `critline-frozen-imports`，以固定的原始依赖分别处理两个版本的完整 CritLine 源文件。也可手动选择其他核验范围。
