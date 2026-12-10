# 紧凑 Comparator 完整验收

固定源码提交：`a8065bb75e8aa3830094518a1783f4e9fb394ab5`。GitHub Actions [运行 48546471916](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48546471916) 的导出作业 `149151834451` 与核验作业 `149292918819` 均成功。

## 本仓生成的导出

| 导出 | 字节数 | SHA-256 |
| --- | ---: | --- |
| Challenge | 354,827,875 | `20eb99a04b40f6afe1b44931e7ee82b15208542517dc588ace9634acffc41694` |
| Main | 5,172,274,528 | `ab7b4223b9bd748a1aa68bdb63afb6d6264121fc834aadba7ba3d3796c32115b` |

导出作业完成 9,843 个构建任务。核验作业下载导出附件后重新计算长度和摘要，结果与导出作业写入的 [`exports.txt`](exports.txt) 逐字节相同。

## Comparator 结论

正式日志 [`comparator.log`](comparator.log) 记录：题面匹配与公理检查通过；nanoda（普通及 paranoid）、Lean paranoid、lean4lean、con-leche、con-ron、Lean default 均接受解答。最终接受行是 `Your solution is okay!`。其中 lean4lean 检查 204,580 个声明；con-leche 与 con-ron 各接受 204,583 个声明。

完整作业输出保存为 [`export-run.log`](export-run.log) 和 [`verify-run.log`](verify-run.log)。两份小型原始附件 [`export-evidence.zip`](export-evidence.zip) 与 [`verify-evidence.zip`](verify-evidence.zip) 已重新下载、核对 SHA-256 并通过 ZIP CRC 检查。

## 附件摘要边界

| GitHub 附件 | ID | GitHub 报告的 SHA-256 | 本地复核 |
| --- | ---: | --- | --- |
| compact-comparator-export-evidence | 16423264288 | `2edc8feeb59baf82abb1f73140465586b0231652aea77211c978e708bb553c52` | 外层 ZIP 摘要及 CRC 均已核对 |
| compact-comparator-evidence | 16444723135 | `919c1d803540c638f81a94411e0f79478ba45b2c657cc487106dd8002018dfa4` | 外层 ZIP 摘要及 CRC 均已核对 |
| compact-comparator-exports | 16425105020 | `e9ffb44348049802eb119a39b9e103da721fbb2e0f3021c23abf55059462d58f` | 896,965,781 字节的外层 ZIP 未收入 Git；该值为 GitHub 服务端摘要。核验作业已对其解压后的两份导出重新散列并与上表一致 |

机器可读固定收据见 [`receipt.json`](receipt.json)。
