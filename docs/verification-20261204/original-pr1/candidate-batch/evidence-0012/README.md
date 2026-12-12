# 原始 PR #1 候选第 0012 批

[第 1 次作业](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48924385562/job/150471265849)已通过。按[固定清单](../batch-0012.json)选取零基偏移 1536–1569，共 34 个只删除重复导入的目标和 74 个不同的未改前置。本批覆盖 108 个不同模块。与全部较小批号去重后新增 78 个模块。

## 输入与上传

- [工作流提交](https://github.com/liyiliuxingyu/riemann-lean-archive/commit/8dce2bd3df4cc96761661a01b86c7fbc50712c15)固定基线 `b32465bf0a42b702d7834fbb5f983fe413fa5aa6`、候选 `550ee3100e5b5460da2d373a80a5fffe2c2377f2`、Lean 4.33.1 和 9 个外部包。Mathlib 缓存重新散列通过。构建日志中有 8,312 个不同的 Mathlib 重放模块名。
- [原始附件](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48924385562/artifacts/16595586574)共 4,654,817 字节。上传日志、GitHub 记录和下载文件的 SHA-256 均为 `83173eaf0be433a36d687b949f6fbea6cf14e123f64a5fb935bf75e9df39e57a`，ZIP CRC 校验通过。附件有保存期限，仓库内另存了[作业摘录](job-events.log)和[验收记录](archive.json)。
- [命令日志](command-logs.tar.xz)保存 32 份作业命令日志和 3 份准备日志。解压正文共 13,898,912 字节，已与实际附件逐一对照。

## 原生构建和恢复

[编译收据](receipt.json)和[项目事件](project-events.log.gz)包含 108 条源码编译事件和 110 条冷恢复事件。3 个检查点在移开原产物和缓存后均以 3 退出，导入后复查均以 0 退出。按每个检查点需要的模块逐一比对恢复记录，共有 2 次重复恢复。

| 产物 | 核对份数 | 字节数 |
| --- | ---: | ---: |
| `.olean` | 110 | 39,902,744 |
| `.ilean` | 110 | 1,798,544 |
| C 文件 | 110 | 796,894 |

固定版 leantar 独立解包后，330 份产物的长度与摘要全部匹配。[trace 逐项记录](native-traces.jsonl.gz)中的 110 项依赖键及输出映射均相同，整份 trace 摘要与源编译记录相同的有 0 项。[原生解包收据](native-receipt.json)

[逐声明比较](interfaces.jsonl.gz)按模块去重后共 1,614 条声明，含 1,572 对可读的证明或定义值。与公开基线比较，名称、类别、宇宙参数、原始类型、可读值和导出公理记录均一致。此项不涵盖全树集成构建。

## 从检查点复验

在本目录运行以下命令。第二条命令可加 `--leantar /path/to/leantar`。使用方法见[全组说明](../README.md)。

```sh
sha256sum -c SHA256SUMS
python3 -B ../check_archived_batch.py --manifest ../batch-0012.json --evidence .
unzip checkpoint-1536.zip -d recovered-1536
(cd recovered-1536 && sha256sum -c SHA256SUMS)
```
