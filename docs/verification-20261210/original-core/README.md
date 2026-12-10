# 原始工程中仅导入 Lean 自带库的七个模块

2026 年 12 月 10 日，分别在基线 `b32465bf` 与 PR #1 候选 `550ee310` 的全新项目目录中，用原配置和固定的 Lean 4.33.1 从源文件编译了同一组七个模块。每端先执行禁用构建的检查，七个目标均被报告为过期。随后实际调用 Lake 完成源编译。再次检查时所有目标均为最新。[两端的完整命令、退出码、输入与产物摘要](receipt.json)

| 模块 | 该模块的直接导入 |
|---|---|
| `BuildAid.D1` 至 `BuildAid.D5` | `Lean.Elab.Command`、`Lean.LibrarySuggestions.Basic` |
| `Formalism.LocalToGlobal.IndefiniteReal.HeckeNonvanishing.Imports` | `Lean` |
| `Formalism.LocalToGlobal.NumberFieldFamilies.OwnStruct` | `Lean` |

按冻结的五卷工程导入索引，先排除直接导入 Lean、Init、Std 以外外部模块的条目，再按项目内依赖作拓扑筛选，得到上述七项。它们没有项目内前置模块。对照两棵 Git 树后确认七个源文件在两个版本逐个相同。该组的结论只覆盖这些源文件及其编译产物。

两端共用同一套 Lean 发布包及九个依赖包的锁定 Git 修订。工具链压缩包经完整 SHA-256 校验后解包。每端采用对应提交中的原始 `lakefile.toml`、`lake-manifest.json` 与 `lean-toolchain`，另设独立的工程源码树、`.lake/build` 以及私有缓存目录，关闭项目产物缓存与恢复。Lean 输出的七份 `.olean`、七份 `.ilean` 以及七份生成的 C 文件，在两端分别逐字节一致。OwnStruct 的原源码在两端均产生一条有关 `String.mk` 的弃用警告。各原始日志解压后的 SHA-256 见收据。

| 命令阶段 | 基线 | 候选 |
|---|---|---|
| 冷启动禁用构建，退出 3 | [日志](baseline-cold.log.gz) | [日志](candidate-cold.log.gz) |
| 实际源码编译，七个目标均记录 Built，退出 0 | [日志](baseline-build.log.gz) | [日志](candidate-build.log.gz) |
| 强制重新散列并禁用构建，退出 0 | [日志](baseline-rehash.log.gz) | [日志](candidate-rehash.log.gz) |

## 复验命令

在匹配的基线或候选工程目录、固定工具链及依据锁文件检出的九个依赖包上运行。若要重现首次退出 3，使用没有工程编译产物的全新工作目录。

```bash
export LEAN_NUM_THREADS=2 RUST_MIN_STACK=67108864
export LAKE_CACHE_DIR="$PWD/.lake/core-only-cache"
export LAKE_ARTIFACT_CACHE=false LAKE_RESTORE_ARTIFACTS=false
targets=(+BuildAid.D1 +BuildAid.D2 +BuildAid.D3 +BuildAid.D4 +BuildAid.D5
         +Formalism.LocalToGlobal.IndefiniteReal.HeckeNonvanishing.Imports
         +Formalism.LocalToGlobal.NumberFieldFamilies.OwnStruct)
lake --no-build --rehash build "${targets[@]}"
lake --rehash -v build "${targets[@]}"
lake --no-build --rehash build "${targets[@]}"
```
