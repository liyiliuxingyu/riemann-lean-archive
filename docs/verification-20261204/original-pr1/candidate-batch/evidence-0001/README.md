# 候选批次 0001 的源码编译与冷恢复

2026 年 12 月 10 日，GitHub Actions 在 PR #1 固定候选 `550ee310` 的源码上完成了第 128–255 号改动目标的编译。128 个目标与 128 个未改动的工程前置均记录为从源码编译。随后在各自独立的冷恢复工程中全部通过 Lake 验收。按名称与批次 0000 对照，两个批次共覆盖 512 个不同的工程模块，其中 256 个有源码变动，256 个是前置。[托管作业](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48546471903/job/149151834560) · [候选固定输入](../batch-0001.json) · [托管原始收据](receipt.json)

每组 16 个改动目标及 16 个前置，共 8 组。下载工件后，重新核对归档与固定清单的 SHA-256、每组源码对象与 Lake 映射、每次命令退出码、256 个独立 `Built` 事件和 256 个独立 `Unpacked` 事件。随后用固定发行版的 leantar 逐个解包 256 份原生归档，768 份 `.olean`、`.ilean`、C 文件的大小及 SHA-256 与托管的源编译记录一致。256 份 trace 的输入哈希与输出字段一致，解包所得完整 trace 字节与源编译 trace 的摘要各有差异。收据分别记录三个编译产物的核对结果、已核对的 trace 字段及完整 trace 的摘要差异。[独立解包收据](native-receipt.json) · [256 项 trace 逐项表](native-traces.jsonl.gz) · [日志事件摘录](project-events.log.gz)

工件 `16407681717` 来自默认分支提交 `a8065bb75e8aa3830094518a1783f4e9fb394ab5` 的第 1 次运行，ZIP 共 10,660,799 字节，SHA-256 为 `ffcb1f163cfa9065cae48c21f8d3d8a19939aa5b22b2bc2460547e00d36d1c2d`。本目录按组保留工件的原始映射、原生归档、逐产品记录与校验清单。可在本目录执行以下命令核对全部八组，并独立展开第一组。后续检索其余七组时替换文件名中的偏移即可。

```bash
sha256sum -c SHA256SUMS
unzip checkpoint-0128.zip -d recovered-0128
(cd recovered-0128 && sha256sum -c SHA256SUMS)
```

从同一候选工程和锁定依赖环境执行 `lake cache unstage /absolute/path/to/recovered-0128/stage` 可以导入这组检查点。排序表的下一处零基偏移为 256。两批的覆盖数均按模块去重，候选全工程仍有 175,188 个模块，整体 Main 的逐源重编另行验收。

[完整命令日志](command-logs.tar.xz)含运行工件的 104 份批次日志及 3 份环境准备日志，按原路径保留。原 gzip 成员展开为日志正文，所有 107 份正文均已重新读回，与工件对应成员的解压字节逐一比较。包内的 `LOGS.json` 同时列出原成员 SHA-256、正文长度与 SHA-256。只查看某次调用可使用 `tar -xOf command-logs.tar.xz candidate-batch-evidence/logs/checkpoint-0128-00-compile.log`。

## 2026 年 12 月 12 日补充复核

重新取得原始附件并核对上传摘要、字节数和 ZIP 校验值。保存了[作业摘录](job-events.log)、[归档记录](archive.json)及[完整命令日志](command-logs.tar.xz)。[逐项比较](interfaces.jsonl.gz)覆盖全部 256 个模块的 902 条声明。比较使用公开基线和本批实际解包的候选编译产物，方法见[全组说明](../README.md)。
