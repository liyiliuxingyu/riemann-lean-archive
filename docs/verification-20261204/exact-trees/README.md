# 在归档与 PR 的原样工程树上复验 Main

现有压缩卷工作流先恢复 Mathlib 和全部项目缓存，用缓存维护方的配置运行 Main，并写出独立收据。接着在同一卷建立归档的独立 Git 工作树，保留固定的 Lean 4.33.1 和实际解包的 `.lake`，分别对以下两种输入执行 `lake --no-build --rehash build Main`。

| 输入 | 固定提交 | 核对的 src 树 | Lean 文件数 |
| --- | --- | --- | ---: |
| 归档基线 | `b32465bf0a42b702d7834fbb5f983fe413fa5aa6` | `b41b516b1f7baee4d83ced235ecc71fd43c97695` | 175,187 |
| PR #1 候选 | `550ee3100e5b5460da2d373a80a5fffe2c2377f2` | `c23110c2fe6ed7f2f21dc8485f4f92843c25ddb0` | 175,188 |

两次都使用各自提交中 `project/lean/original` 路径的完整内容。工程只有 `src`、`lean-toolchain`、`lakefile.toml` 和 `lake-manifest.json` 四个 Git 条目。维护方的库声明、缓存入口与额外 `src/Challenge.lean` 没有进入这两棵工作树。程序在 Lake 命令前后各一次逐文件计算物理源码的 Git blob ID，核对模式、路径、总数和三个配置文件。对照源树的 Git 对象 ID 也须等于表中固定值。

缓存维护方的 Git 对象库提供归档既有源码，减少重复下载。完成并保存基线收据后，程序才读取候选 Git 树，通过一次批量 Git 获取 19,902 个不同的新源码对象，并与固定的候选树交叉核对。相对于基线有 19,901 个文件修改、1 个新增。候选复用基线检查过的产物。此次流程只请求 Lake 的 `Main` 目标；候选若过期，Lake 可在遇到首个必须重编的目标时退出。

| 每次命令的收据分类 | 读法 |
| --- | --- |
| `up_to_date` | 退出 0，且 Lake 的输出含 `All targets up-to-date`。 |
| `needs_rebuild` | 退出 3，且 Lake 明确报告有过期目标需要重编。源码正确性仍须另行检验。 |
| `unexpected_error` 或 `not_run` | 命令异常、前置核验或取数未完成。以退出码、失败阶段和日志为准。 |

GitHub artifact 根的 `result.json` 属于原有缓存维护版。新增的 `exact-trees/baseline.json`、`candidate.json`、各自的 Lake 日志及 `summary.json` 分别记录原样基线和候选。工作流成功要求原样基线为 `up_to_date`，且候选得到明确分类。候选的 `needs_rebuild` 表示检查已完成并发现缓存过期。监控结论时应读取两份独立收据。

[原样基线和候选的实际运行收据及完整 Lake 日志](evidence/README.md)已归档。两端实际退出码分别为 0 和 3。
