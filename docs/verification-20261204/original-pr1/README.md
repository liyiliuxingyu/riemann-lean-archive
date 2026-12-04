# 原始 Lean 工程 PR #1 的逐文件独立复核

2026 年 12 月 4 日，对原始 Lean 4.33.1 工程的 [PR #1](https://github.com/liyiliuxingyu/riemann-lean-archive/pull/1) 重新运行了候选提交自带的核验器。19,897 对仅清理导入的文件，修改前后 SHA-256 全部与固定清单相符。将基线文件按清单删除指定的 20,058 行后，每一个结果都与候选提交的对应文件逐字节相同。两端读取量分别为 34,372,555 和 34,045,711 字节，差值为 326,844 字节。[原始日志](import-cleanup.log) · [核验器 JSON](import-cleanup.json)

基线为 `b32465bf0a42b702d7834fbb5f983fe413fa5aa6`，候选为 `550ee3100e5b5460da2d373a80a5fffe2c2377f2`。此次只取两份 Git 树、变化的源码对象和候选的审计文件。逐个核对候选工作文件的 Git 对象标识后，用固定版 Lean 官方函数 `Lean.parseImports'` 解析了全部 39,794 个文件头。含隐式导入在内，导入条目从 165,496 个变为 145,438 个。逐文件比较表明，每个模组都保留了各导入四元组的首次出现顺序，模块标志及两种隐式 Init 导入也一致。每条被删行都能对应到官方解析器识别出的重复导入。[固定提交的核验程序与原始清单](https://github.com/liyiliuxingyu/riemann-lean-archive/tree/550ee3100e5b5460da2d373a80a5fffe2c2377f2/audits/lean_simplification_20261125)

整个源码差异共 19,901 个修改和 1 个新增，恰由上述导入文件及另 5 个证明重构文件组成。4 个既有证明文件和 1 个新增证明文件的 9 个实际前后 Git 对象均经 SHA-256 复算，三份构建配置在两端的 Git 对象标识相同。[提交、文件与托管状态记录](source-scope.json)

另行编译了 PR 的两份 Init/Std 小样本。去重前后，小定理的输出相同，其证明不依赖公理。环境探针比较了 1,114 个实际导入模块，117,079 条声明的名称、类型、值及宇宙参数均相同。探针列出的环境内可用公理也记录在日志中。两个 Python 回归测试均通过，其中包含 89 个随机有向无环图的独立比较和块注释边界反例。[样本实测输出](import-environment-probe.log) · [回归日志](import-regressions.log)

## 实际改动模块与导入闭包

从基线依赖索引的 909,822 条记录出发，逐一核对索引内的项目目标与 Git 源码树，再根据修改前后的真实导入头更新候选图。下表只统计原项目中的 Lean 模块，目标自身计入。“整包 Mathlib”一列表示是否存在直接或传递的整包导入。[逐目标闭包、哈希与导入路径](module-closures.json)

| 改动模块 | 基线 | 候选 | 整包 Mathlib |
| --- | ---: | ---: | --- |
| `Formalism.GammaFactorNonvanishing.GammaFactor` | 新增 | 1 | 否 |
| `Formalism.GammaFactorNonvanishing.CritLine` | 14,301 | 14,302 | 是 |
| `Development.AutomorphicArithmetic.CharacterBoxes.ClaimStrip` | 2 | 3 | 是 |
| `Development.AbelianVarietyTheory.Proofs.IwasawaDecomposition.DirichletLZeroSymmetry` | 5 | 6 | 是 |
| `ReciprocityTheory.GaloisValuations.ContinuousConstSMulQuotient` | 2 | 2 | 是 |

使用工程锁定的 Mathlib 提交 `0df444a360eaa60ab8c11dca51a86af692955474` 和 Lean 4.33.1，按原工程选项实际编译了新增的 `GammaFactor.lean`，退出码为零。该模块引入 `Mathlib.NumberTheory.LSeries.DirichletContinuation`，官方哈希程序给出的外部缓存闭包为 3,550 个模块。四份原有独立证明测试文件也以实际 Lean 编译通过，覆盖三个 Gamma 因子声明和一个拓扑声明的基线、候选版本。[编译输出与外部缓存范围](component-compile.json)

对项目闭包不超过六个模块的三个既有改动模块，均以基线及候选的真实 Git 源码按原工程选项重编，此外还编译了候选新增模块。各相同项目依赖先在基线编译，候选端仅在源码及其传递依赖均一致时复用。三对真实目标产物中，逐项比较了 `ClaimStrip` 的 7 个、`DirichletLZeroSymmetry` 的 20 个、`ContinuousConstSMulQuotient` 的 74 个自有声明。使用 Lean 4.33.1 的 `Lean.readModuleData` 和计入绑定名及绑定标记的 `Lean.Expr.equal`，确认全部 101 个声明的名字、原始类型、宇宙参数和定理身份相同。101 个完整证明项或定义体中，只有 `Claim.gamma_ne_zero`、`GlobalTheory.Mem.An.zsym_gammaFactor_ne_zero`、`ReciprocityTheory.Gal.continuous_mkQ` 三项发生改变。在各端独立启动 Lean，导入全部对应的真实改动模块，执行标准命令 `#print axioms`。三条已修改定理和候选新增定理的传递公理都是 `propext`、`Classical.choice`、`Quot.sound`。[逐声明对照](module-interface-inventory.json) · [编译及定理读回记录](integrated-modules.json)

另从公开缓存取出这批小闭包中基线的九个项目模块，逐个核对压缩包哈希、解出 `.olean` 并与 MIT 公布的文件哈希比对。其中六个字节相同，三个字节不同。三个不同的产物均包含缓存构建机的绝对源码目录。分别读回外部缓存与本地重编的九组基线产物，所含 303 个自有声明的名称、完整类型、宇宙参数及定理身份全部相同，303 个完整证明项或定义体也都严格相同。本节的源码编译均未使用这九个外部项目产物。[九个模块的逐项摘要](external-cache-sample.json)

## 重复主检查

在已包含两个固定提交的仓库中，令 `candidate` 指向按上述候选提交检出的工作目录，其中应包含清单所列的 19,897 个候选源码和相邻的审计脚本。安装官方 Lean 4.33.1，并从仓库根目录执行以下命令。工作目录内原有证明源文件只读，输出写入当前目录。

```sh
candidate=/path/to/pr1-worktree
scripts="$candidate/audits/lean_simplification_20261125"
python3 "$scripts/verify_import_cleanup.py" \
  --repo "$candidate" --lean /path/to/lean-4.33.1/bin/lean \
  --output "$PWD/import-cleanup.json"
```

在得到两份目标 `.olean` 后，可用同一版 Lean 重复单个模块内全部声明的严格对照。[对照程序](CompareDeclarations.lean)

```sh
lean --run CompareDeclarations.lean baseline.olean candidate.olean
```

## 整棵工程的验证边界

- 原始归档基线有 MIT 发布的独立全量构建记录。其隔离构建使用 Lean 4.33.1，随后生成的解答导出为 61,570,595,788 字节。本次使用的本地工作卷总容量约 20 GiB，内存约 9.7 GiB。MIT 对已导出文件的完整 Comparator 回放给出的资源参考约为 70 GB 磁盘及 100 GB 内存。这是回放规模，不能直接当作单独运行 `lake build Main` 的精确最低需求。[MIT 原始工程验证与资源说明](https://math.mit.edu/~drew/grh/) · [隔离构建时间线](https://math.mit.edu/~drew/grh/sandbox-timeline.txt)
- 此次对基线及 PR 候选均未执行全树 `lake build Main`。候选头部解析只检查导入声明，未加载项目依赖或展开项目证明。四份独立测试的运行记录及真实项目模块的编译记录分别列于上文。此次托管状态快照中，该候选仍为开放草稿，候选提交的 Actions 运行数为零。仓库现有两个活动工作流分别用于紧凑版完整构建和交付完整性核验。[PR 既有局部测试](https://github.com/liyiliuxingyu/riemann-lean-archive/tree/550ee3100e5b5460da2d373a80a5fffe2c2377f2/audits/lean_simplification_20261125/proof_tests) · [本次状态快照](source-scope.json)

[全 PR 的源码影响范围](full-scope/README.md)包含全部导入清理和证明改写。候选 Main 的 175,188 个项目模块中，113,853 个的源码或传递导入含有改动。

已用原版 Lake 实测跨目录恢复新增的 GammaFactor 和两个未改动模块，并附上新增模块的实际归档、输入映射和复验命令。[候选工程的检查点](resume/README.md)

[十模块原生 Lake 工作流](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/47258435441)成功。下一批覆盖 128 个直接修改的候选模块及它们的 128 个不同项目依赖，并另选八对原始文件在两端重编。[批次与续作边界](candidate-batch/README.md) · [八对文件](import-sample/README.md)

八对真实的导入清理模块已经两端重编，十个声明的名称、类型、值、宇宙参数、声明种类与逐条公理记录均一致。所有八对的编译文件二进制哈希都不同。[选样、收据和逐项比较](import-sample/README.md)
