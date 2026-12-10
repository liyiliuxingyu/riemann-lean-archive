# 紧凑工程第一次 Comparator 运行的实测结果

2026 年 12 月 4 日，提交 `14194eedb05e0d3d8427b7dbbd79620113aba2a7` 在 GitHub Actions 上从源码构建了 `Challenge` 和 `Main`，分别有 9,049 和 9,841 项构建作业。Lake 对两份导出执行了题面匹配与公理筛查，随后四种不同的内核接受了解答。作业在 con-ron 阶段达到六小时上限，GitHub 将终态记为 `cancelled`。[运行记录](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/47248481275) · [GitHub 超时诊断](https://api.github.com/repos/liyiliuxingyu/riemann-lean-archive/check-runs/144757744708/annotations)

| 核验环节 | 日志证据 |
| --- | --- |
| 源码构建与两份导出 | 两次 `Build completed successfully`；两次 `Exporting` 后进入内核检查。 |
| 题面和公理 | 固定版本的 `verifyMatch` 先调用 `compareAt` 和 `checkAxioms`，成功后才调用 `runKernels`。[Lake v4.35.0 源码](https://github.com/leanprover/lean4/blob/eb6cafb7290e8bd5f2937522d8d804f58f02bafc/src/lake/Lake/CLI/Check.lean) |
| 已接受的内核 | nanoda 两次（项目配置启用一次，paranoid 模式再启用一次），Lean paranoid、lean4lean、con-leche 各一次。lean4lean 报告检查了 204,580 个声明，con-leche 报告接受了 204,583 个声明。 |
| 中断位置 | 07:58:14 UTC 启动 con-ron。08:02:48 UTC 作业被取消。con-ron 的判定、Lean default 的判定、Comparator 的总接受行和独立导出哈希均无记录。 |

`Challenge.lean` 中五个 `sorry` 对应题面留空。程序检验的是另一份 `Main` 解答导出。另一次对 MIT 解答导出进行的 con-ron 检验有[单独记录](../../verification-20261203/README.md)。

## 下载核验与日志

[Actions 附件 15821600957](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/47248481275/artifacts/15821600957) 的 ZIP 实测为 70,477 字节，SHA-256 为 `aa4ac11fca540d94a4b787de83e1269987f57df0bd77ea06de51d7195e88e20c`，与 GitHub 的附件摘要一致。ZIP 含以下两个成员。`comparator.log` 的全部原始字节就是 [run.log](run.log) 从偏移 10,744（从零起算）直到结尾的内容。[带 UTC 时间的作业日志摘录](job-events.log)保留了取消时刻。

| 附件成员 | 字节数 | SHA-256 |
| --- | ---: | --- |
| run.log | 219329 | `c783e53a0f4c85e1b45683a829f3308e4f2c5399568cfbe1539bbb014851d69e` |
| comparator.log | 208585 | `455317c954b7d510ab91861ca2c4e41f2cfb15abab757e9d260b0fd1f3c2ce0e` |

同目录下可分别执行 `sha256sum run.log` 和 `tail -c +10745 run.log | sha256sum` 复核。
