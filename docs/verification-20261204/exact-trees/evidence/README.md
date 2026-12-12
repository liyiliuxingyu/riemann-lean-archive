# 原始归档和 PR #1 的实际全树缓存结果

2026 年 12 月 4 日，同一组恢复的编译产物依次接受原始两棵工程树的 `lake --no-build --rehash build Main` 检查。12 月 10 日取回第 1 次尝试的原始工件，重新核对 ZIP 的 SHA-256、内部 CRC、两份 Lake 日志的 SHA-256，以及各端独立收据与合并收据的一致性。[托管运行 47259571987](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/47259571987) · [原始合并收据](summary.json)

| 源树 | 前后核对的工程模块 | Lake 实际结果 |
|---|---:|---|
| 基线 `b32465bf` | 175,187 | 退出 0。183,893 项作业均为最新。[完整日志](baseline.log) |
| 候选 `550ee310` | 175,188 | 退出 3。共有 4,436 个不同目标明确报告过期。[完整日志，gzip](candidate.log.gz) |

计数时逐项匹配 `Building <模块>` 后紧邻的过期错误，并与日志末尾的失败列表交叉核对。4,436 个名称各出现一次，两个集合相等。按两个固定提交的源树比较，4,435 个模块改过原有文件，1 个是新增的 GammaFactor。[批次 0000–0012](../../original-pr1/candidate-batch/README.md)的 1,570 个改动目标均在名单内，1,840 个不同的未改前置均不在名单中。十模块切片另覆盖两个过期目标，差集仍有 2,864 项。[对照计算](../../original-pr1/candidate-batch/stale-frontier.json)

上游模块重新编译后，下游的 Lake 输入可能随之变化，因此该名单不能给出最终需要重编的总数。两次命令均禁用了源码构建。

托管工件编号为 `15807078472`，原 ZIP 共 159,487 字节，SHA-256 为 `f1bb0e8eca58e66b9658062ff839af1387fddb07eee8a92469e50e1ffb423fb6`。本目录的 `candidate.log.gz` 解压后即原工件中的 `exact-trees/candidate.log`。可在本目录复查以下两条命令的输出，与收据的 `log_sha256` 字段比对。

```bash
sha256sum baseline.log
gzip -dc candidate.log.gz | sha256sum
```
