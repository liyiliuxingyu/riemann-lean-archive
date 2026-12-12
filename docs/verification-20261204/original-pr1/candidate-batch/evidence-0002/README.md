# PR #1 候选第 0002 批验收

2026-12-12，[运行 48912166590](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48912166590/job/150430034146) 第一次尝试成功。范围为[固定顺序的第 256–383 项](../batch-0002.json)，含 128 个只删除重复导入的目标与 128 个未改动的前置模块。本批与前两批没有重名模块。三批累计 384 个改动目标和 384 个前置模块。候选全树的 `Main` 集成构建仍待验收。

## 来源与实测结果

| 项目 | 固定值或核对结果 |
| --- | --- |
| 工作流提交 | [`960228134ef52b22949bc60d56bfb9cb71c8c0e0`](https://github.com/liyiliuxingyu/riemann-lean-archive/commit/960228134ef52b22949bc60d56bfb9cb71c8c0e0) |
| 基线 | `b32465bf0a42b702d7834fbb5f983fe413fa5aa6` |
| 候选 | `550ee3100e5b5460da2d373a80a5fffe2c2377f2` |
| 运行环境 | Lean 4.33.1，固定 9 项外部包，Mathlib 缓存复验通过 |
| [原始附件](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48912166590/artifacts/16590620947) | 10,860,786 字节，SHA-256 为 `e7f43441b0d302b489051da814a128fc997f218916c1fdeb19b9df48b82d5f2f`。上传日志、GitHub 记录与本地下载实测一致，ZIP CRC 通过 |
| 从源码构建 | 256 条项目模块 `Built`，无仅靠缓存取得的项目模块。另有 8,312 个不同的 Mathlib 模块名出现于重放日志 |
| 八组冷恢复 | 各组移开原构建和缓存后首次检查均以 3 退出。导入检查点后八组均以 0 退出，共 256 条 `Unpacked`，逐名与编译事件一一对应 |
| 原生独立解包 | 256 个 .olean 共 53,084,336 字节，256 个 .ilean 共 2,546,478 字节，256 个 C 文件共 449,212 字节。768 份产物的长度和 SHA-256 全部匹配 |
| trace | 256 个依赖键与输出映射均匹配。256 份恢复 trace 的整文件摘要均不同于源编译收据所记值 |

[作业日志摘录](job-events.log)保留提交、环境、104 条命令退出码及附件摘要。[命令日志包](command-logs.tar.xz)含 104 份批次日志、3 份环境日志和 `LOGS.json`。107 份正文共 47,641,009 字节，已与原始附件逐份读回比较。[项目事件](project-events.log.gz)只列项目模块，排除了 `:ltar` 等分面事件。模块名按字典序排序，每项用 UTF-8 编码并追加一个 LF，摘要见[归档记录](archive.json)。

## 独立复核与续用

原始[编译收据](receipt.json)、[原生解包收据](native-receipt.json)及[逐模块 trace 记录](native-traces.jsonl.gz)分开保存。[八份检查点 ZIP 的摘要](SHA256SUMS)对应各自重打包后的字节。每组内部的 Lake 归档、映射、产品表与校验清单均逐字节取自原工件。可在本目录执行以下命令。第二条可加 `--leantar /path/to/leantar` 重新核对 768 份产物，工具版本和来源见[复现说明](../unpacked-0000.md)。

```sh
sha256sum -c SHA256SUMS
python3 ../check_archived_batch.py --manifest ../batch-0002.json --evidence .
unzip checkpoint-0256.zip -d recovered-0256
(cd recovered-0256 && sha256sum -c SHA256SUMS)
```

在相同候选工程和锁定依赖环境中执行 `lake cache unstage /absolute/path/to/recovered-0256/stage` 可导入首组。其余各组的起点为 272、288、304、320、336、352、368。下一批从零基偏移 384 开始。

## 2026 年 12 月 12 日补充复核

重新取得原始附件并核对上传摘要、字节数和 ZIP 校验值。保存了[作业摘录](job-events.log)、[归档记录](archive.json)及[完整命令日志](command-logs.tar.xz)。[逐项比较](interfaces.jsonl.gz)覆盖全部 256 个模块的 921 条声明。比较使用公开基线和本批实际解包的候选编译产物，方法见[全组说明](../README.md)。
