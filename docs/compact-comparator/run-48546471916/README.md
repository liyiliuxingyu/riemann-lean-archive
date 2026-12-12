# 紧凑 Comparator 完整验收

固定源码提交：`a8065bb75e8aa3830094518a1783f4e9fb394ab5`。GitHub Actions [运行 48546471916](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48546471916) 的导出作业 `149151834451` 与核验作业 `149292918819` 均成功。

## 本仓生成的导出

| 导出 | 字节数 | SHA-256 |
| --- | ---: | --- |
| Challenge | 354,827,875 | `20eb99a04b40f6afe1b44931e7ee82b15208542517dc588ace9634acffc41694` |
| Main | 5,172,274,528 | `ab7b4223b9bd748a1aa68bdb63afb6d6264121fc834aadba7ba3d3796c32115b` |

导出作业完成 9,843 个构建任务。核验作业下载导出附件后重新计算长度和摘要，结果与导出作业写入的 [`exports.txt`](exports.txt) 逐字节相同。

## Comparator 结论

固定版本的 [Lake 比较逻辑](https://github.com/leanprover/lean4/blob/eb6cafb7290e8bd5f2937522d8d804f58f02bafc/src/lake/Lake/CLI/Check.lean#L515-L538) 先比较题面并筛查公理，成功后才调用内核。由执行次序和最终接受行可知这两步通过。[配置](../../../project/lean/compact/comparator.json)列出五项目标及允许的公理 `propext`、`Quot.sound`、`Classical.choice`。

| [Comparator 原始输出](comparator.log)行号 | 校验器 | 结论 |
| ---: | --- | --- |
| 2 | nanoda（项目配置） | 接受 |
| 4 | Lean paranoid | 接受 |
| 248–249 | lean4lean | 检查 204,580 个声明，接受 |
| 251 | nanoda（paranoid 附带） | 接受 |
| 253–254 | con-leche | 接受 204,583 个声明，`--verified` |
| 256–257 | con-ron | 接受 204,583 个声明，`--verified` |
| 259 | Lean default | 接受 |
| 260 | Comparator | `Your solution is okay!` |

两次 `run.sh` 的完整输出保存为 [`export-run.log`](export-run.log) 和 [`verify-run.log`](verify-run.log)。两份小型原始附件 [`export-evidence.zip`](export-evidence.zip) 与 [`verify-evidence.zip`](verify-evidence.zip) 已重新下载、核对 SHA-256 并通过 ZIP CRC 检查。汇总脚本会用 `grep` 再打印接受行，表中的次数只按 `comparator.log` 计算。

## 附件摘要边界

| GitHub 附件 | ID | GitHub 报告的 SHA-256 | 复核范围 |
| --- | ---: | --- | --- |
| compact-comparator-export-evidence | 16423264288 | `2edc8feeb59baf82abb1f73140465586b0231652aea77211c978e708bb553c52` | 外层 ZIP 摘要及 CRC 均已核对 |
| compact-comparator-evidence | 16444723135 | `919c1d803540c638f81a94411e0f79478ba45b2c657cc487106dd8002018dfa4` | 外层 ZIP 摘要及 CRC 均已核对 |
| compact-comparator-exports | 16425105020 | `e9ffb44348049802eb119a39b9e103da721fbb2e0f3021c23abf55059462d58f` | 896,965,781 字节。上传作业、下载作业各自计算的外层 ZIP 摘要与 GitHub 记录相同。未在本地重新下载此 ZIP，也未将它收入 Git |

2026-12-12 复核了[导出作业](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48546471916/job/149151834451)和[核验作业](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48546471916/job/149292918819)的[传输日志摘录](transfer.log)。下载阶段设置 `digest-mismatch: error`，记录预期值、下载实测值与成功终态。摘录按作业先后拼接，保留时间戳，原作业日志的行号范围从 1 起计，见[收据](receipt.json)的 `transfer_log`。

## 附件过期后的复核与恢复

在仓库根目录执行 `python3 docs/compact-comparator/verify_evidence.py`，即可核对 HEAD 的八个输入对象、两个证据 ZIP 与对应文件、跨作业传输记录、两个导出摘要及七次内核接受。该命令不重新调用 Lean。

2026-12-12 从 MIT 重新取得[公开副本](../../verification-20261203/evidence.json)。两个压缩文件的长度与 SHA-256 均匹配此前记录。流式解压后，题面与解答各自的长度和 SHA-256 也都匹配本仓导出。以下命令在新目录中取回相同内容的核验输入，保留仓库生成的导出与公开副本各自的来源。公开副本不会重建 Actions 的外层 ZIP。

```bash
inputs=$(mktemp -d)
curl -fL https://math.mit.edu/~drew/shortgrh/challenge.ndjson.zst -o "$inputs/challenge.ndjson.zst"
curl -fL https://math.mit.edu/~drew/shortgrh/compact-solution.ndjson.zst -o "$inputs/compact-solution.ndjson.zst"
python3 docs/compact-comparator/verify_evidence.py --public-dir "$inputs"
```

核验成功后，若需重新执行全部内核，在满足[运行脚本](../run.sh)依赖的干净 Ubuntu 工作副本上，将两份文件依次命名为 `Challenge.ndjson.zst` 和 `Main.ndjson.zst`，运行 `bash docs/compact-comparator/run.sh verify "$inputs"`。本次只复核公开副本及原始日志，未重复运行内核。
