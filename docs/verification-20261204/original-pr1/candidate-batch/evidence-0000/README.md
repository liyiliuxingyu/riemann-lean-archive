# 候选批次 0000 的已验收检查点

固定候选 `550ee3100e5b5460da2d373a80a5fffe2c2377f2` 的第 0–127 号改动目标及其 128 个不同的工程前置均已从源码编译。托管作业按每组 16 个改动目标和 16 个前置，在独立目录先做冷启动反例，再导入原生检查点。8 组共 256 个项目模块均通过冷恢复。[原始作业 47259444113](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/47259444113/job/144794980290) · [原始收据](receipt.json) · [固定输入](../batch.json)

2026 年 12 月 10 日，从 GitHub 取回工件 `15808071524`，大小 10,591,345 字节，SHA-256 为 `f5d58676b8c247b336c0c69b969afe865425e03835938b8611d03ab8ef838e70`。重新核对 ZIP CRC、运行清单与仓库固定清单的字节、8 组检查点逐文件 SHA-256、Lake 输入与归档映射，以及每一条运行命令的退出码。原编译日志中出现 `Built` 的项目模块集合与恢复日志中出现 `Unpacked` 的集合逐名相等，各有 256 项。恢复日志中未出现这些模块的 `Built` 事件。[日志的项目编译与恢复事件摘录](project-events.log.gz)

各 ZIP 中的 `stage/`、`products.json`、`full.jsonl` 和 `SHA256SUMS` 成员均逐字节取自该组原始工件。每组保留自己的完整映射，因此可独立导入。以第 0–15 号目标为例，在包含本目录全部 ZIP 的工作目录运行以下命令。解包目的目录使用新路径。最后一条命令需在匹配的候选 Lean 4.33.1 工程与九个锁定依赖准备妥当后执行，其中路径改为实际解包目录。

```bash
sha256sum -c SHA256SUMS
unzip checkpoint-0000.zip -d recovered-0000
(cd recovered-0000 && sha256sum -c SHA256SUMS)
lake cache unstage /absolute/path/to/recovered-0000/stage
```

`products.json` 逐模块保存源码对象、归档名、三个产物摘要及原始 trace 摘要。托管收据给出这些产物在冷恢复前后的一致性。本次复核读取已生成的日志及归档，保留源码重编与冷恢复各自的证据。复核范围为这 256 个项目模块。原始基线和候选全树的独立源码重编均另行验收。

## 2026 年 12 月 12 日补充复核

重新取得原始附件并核对上传摘要、字节数和 ZIP 校验值。保存了[作业摘录](job-events.log)、[归档记录](archive.json)及[完整命令日志](command-logs.tar.xz)。[逐项比较](interfaces.jsonl.gz)覆盖全部 256 个模块的 736 条声明。比较使用公开基线和本批实际解包的候选编译产物，方法见[全组说明](../README.md)。
