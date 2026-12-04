# 原始 Lean 4.33.1 工程的 CritLine 局部核验

所比较的原始工程提交为基线 `b32465bf0a42b702d7834fbb5f983fe413fa5aa6` 与候选 `550ee3100e5b5460da2d373a80a5fffe2c2377f2`。编译器提交为 `819816b2e0a3bf405af45ae5c7af2491d8f5bee6`，Mathlib 提交为 `0df444a360eaa60ab8c11dca51a86af692955474`。

## 三份完整的旧编译对象

按固定缓存清单的 SHA-256 核验 LTAR，再用该版本自带的 `leantar` 解包。以下三个完整的 `.olean` 均与 MIT 单独公布的 `project-oleans.sha256` 逐字节相同。完整摘要见 `scope.json`。

| 模块 | 字节数 | SHA-256 前 16 位 |
|---|---:|---|
| `Development.AutomorphicArithmetic.CharacterBoxes.EveryCharacter` | 35,032 | `6061a1a6bd96759e` |
| `Formalism.GammaFactorNonvanishing.RhOfRight` | 284,824 | `cf24f82f3f241440` |
| `Formalism.GammaFactorNonvanishing.CritLine` | 133,232 | `10eb57ebfe01dffd` |

候选 `Formalism.GammaFactorNonvanishing.GammaFactor.olean` 来自真实候选源码的本机编译，SHA-256 为 `e9ab2558bc5a1fdc669b3400626218b3586e5e8bf30c2636a7640a6f5712b53e`。从该对象和旧 `CritLine.olean` 直接读取的同名定理 `Formalism.VW.gammaFactor_ne_zero`，其类型的完整 `Lean.Expr` 构造串逐字一致，长度为 2,568 个字符，宇宙参数均为空，证明项不同。详见 `frozen-and-new-gamma.json`。两个提交中从 `theorem Formalism.VW.critLine` 到 `CritLine.lean` 文件结尾的完整源码相同，SHA-256 为 `ea438dfb69f2ef99457924cdebb32fa67417a94e5bd10b066127489980e78d3e`。

## 实际内核重放

以固定 Mathlib 的 `Mathlib.NumberTheory.LSeries.DirichletContinuation` 为外部环境。程序从上述三个真实编译对象读取完整 `ConstantInfo`，从三个待验定理的类型和证明项递归收集工程声明。遇到无法解析的名字、工程公理、非安全或部分定义，验证会失败。收集得到 `UpperTheory.EveryCharacter`、`Formalism.VW.rh_of_right` 及其相关辅助证明等共八个工程声明。通过 `Lean.Environment.replay` 调用 Lean 内核检查；第二次检查时只更换 `Formalism.VW.gammaFactor_ne_zero` 的证明来源，使用新编译的候选模块。

两次检查均通过。三个公开定理在两次检查中的完整内核类型、宇宙参数和传递公理分别完全相同。每个定理使用的公理均为 `Classical.choice`、`Quot.sound`、`propext`。这次实际运行用时 117.956 秒，峰值常驻内存 4,561,200 KiB。完整类型和全部重放的声明名称在 `kernel-replay.jsonl`，编译器及输入摘要在 `kernel-replay-summary.json`。重放检查的是这两个冻结定理项在替换已编译 Gamma 因子证明后的有效性，且二者仍以 `UpperTheory.EveryCharacter` 为前提。此处没有重验该前提在整个原始工程中的证明。

## 源码重编范围

五卷原始依赖索引共有 909,822 条记录。对五个修改或新增的真实源文件更新直接导入后，`CritLine` 的本工程传递导入闭包从 14,301 个模块变为 14,302 个。候选的 8,336 个模块及其所有传递上游均未修改，5,966 个模块的源码或至少一个传递上游涉及修改。两处有改动的上游为 `ContinuousConstSMulQuotient` 与 `DirichletLZeroSymmetry`，候选还新增 `GammaFactor`。改动的 `ClaimStrip` 不在这条导入链上。

为测量本机完整保留这些文件所需的空间，对基线闭包作了确定性抽样。按 `derive-critline-plan.py` 的基线顺序，用 Python 的 `random.Random('critline-v1').sample(order,160)` 选择 160 项，逐个实际下载、验证和展开。其 LTAR 共 7,907,481 B，`.olean` 共 146,841,976 B。按样本均值外推，仅基线闭包的项目 `.olean` 约为 12.2 GiB。与 MIT 清单比较，90 项逐字节相同、70 项不同。MIT 说明在不同构建路径下保存的 linter 消息会改变某些文件字节，另有一个模块的构建受绑定变量名的非确定性影响。在实际抽样中，全部 70 个不同文件都含有自身源码路径及构建前缀 `/home/jackmccarthy/remark/lean/src/`，90 个相同文件都不含自身源码路径。未对这 70 个文件作消除路径影响后的规范化逐字节比较。样本逐项数据见 `sample.json`。

手动工作流的 `critline-frozen-imports` 模式可恢复这 14,301 个项目对象，对校验结果逐项留档，然后分别重新编译两份完整的 `CritLine.lean`，候选先编译新增的 `GammaFactor.lean`。该模式仍使用冻结版本的其余导入。完整候选集成还涉及 5,966 个受变更影响的模块。该工作流现已有成功的托管运行，见下方的完整源码重编记录。

本版按 PR 的全部 19,902 个源码变动路径重算。此前的 5,899 仅计五个证明改动的影响；加入导入清理后，候选 CritLine 涉及 5,966 个自身或传递依赖有变的项目模块。冻结导入的源码复验范围保持相同。[全项目范围与计算方法](../full-scope/README.md)

首次托管源码复验在标准 Rust 线程栈上恢复 576 个缓存后出现栈溢出。固定同一批第 577–768 个文件，在本机复现同一 SIGABRT，随后将栈设为 8 MiB 和 64 MiB，两种配置都可完整恢复 192 个文件。工作流对 leantar 子进程设置 64 MiB 的线程栈下限。[首次运行](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/47252512225)

第二次运行在读入依赖清单时检测到摘要不符。配置误将解压后 JSON 的摘要用于 gzip 文件。现分别检查压缩文件与解压后的 JSON，并用实际文件及两种错误摘要测试拒绝路径。[第二次运行](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/47253286255)

第三次运行完整恢复并逐件核对了 14,301 个基线缓存，然后在查找同一顶层命名空间下的依赖时停止。以 Lean 4.33.1 的两个真实小模块重现该问题后，改为在每个版本的独立输出目录链接全部冻结依赖，在重编目标前解除该目标的链接。回归测试验证了冻结对象的 SHA-256 保持不变。[缓存核验结果](frozen-closure.json) · [第三次运行](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/47253891014)

## 完整 CritLine 源码的两端重编

[工作流 47254597567](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/47254597567) 已通过。它恢复并核对全部 14,301 个基线项目缓存，在各自的导入根目录重新编译两个提交的完整 CritLine 源文件。候选先从源码编译新 GammaFactor，其余导入固定在基线版本。三条定理的原始类型表达式、宇宙参数和公理输出逐字节相同。归档的 [API 输出](common-critline-api.json) 是两个相同 JSON 的共用副本。[原始度量](critline-comparison.json) · [产物校验](hosted-receipt.json) · [基线编译日志](baseline-critline.log) · [候选编译日志](candidate-critline.log)
