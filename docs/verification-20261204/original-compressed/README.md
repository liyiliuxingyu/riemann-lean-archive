# 在压缩卷上复验原始 Main 的冻结缓存

手动工作流 `Rehash original Main on compressed storage` 使用公开仓库的标准 `ubuntu-24.04` 托管 runner，只接受默认分支。它恢复原始工程的 175,187 个模块，逐项确认落盘的四种文件，再调用固定 Lake 检查 `Main` 在重新计算文件哈希后是否仍为最新。成功所依赖的证明产物来自发布者记录的构建。若要独立确认源码能够生成这些产物，仍须重新编译证明。[固定缓存客户](https://github.com/homeowmorphism/riemann-hypothesis-original/blob/dfb571ff830b527224f1af09b00c7cccfc3b7ab3/verification/CACHE.md)

2026 年 12 月 4 日全树恢复与重新散列成功。Lake 报告全部 183,893 项作业均为最新。[数字、收据与原始日志](evidence/README.md)

## 容量与临时目录

标准公开 Linux runner 的公开规格为 4 vCPU、16 GB 内存和 14 GB SSD，单个托管任务最长 6 小时。不同镜像中可实际使用、可由 SDK 清理释放的物理空间会变化。抽样推算项目与依赖的数据块合计约 37.51 GB，再加项目及依赖下载缓存约 5.38 GB、Lean 发布压缩包 570,405,234 字节、展开工具链约 3.04 GB、源码、Git 对象、目录树及写时复制峰值。预留值用于决定能否开始运行，最终空间和用时取自该次运行的证据。[容量实测](STORAGE-SAMPLE.md) · [runner 规格](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) · [任务时限](https://docs.github.com/en/actions/reference/limits)

1. 比较 `RUNNER_TEMP`、`/var/tmp`、`/mnt` 中可写的磁盘文件系统。如果可用空间不足，手动选项 `reclaim_sdk_space` 允许在这台一次性 VM 中按清单移除非本任务所需的 SDK。这项选择默认打开。关闭它可以保留全部 SDK。同一块宿主盘须实测至少 **61 GiB** 可用，否则在建卷前退出。
2. 在新建私有目录内生成单一稀疏普通文件，容量为宿主剩余量向下取整后减 7 GiB，上限 72 GiB，下限 54 GiB。只格式化该新文件，再经 loop 挂载。数据为 SINGLE，元数据为 DUP，以 `compress-force=zstd:3` 写入。工具链、两个 Git 检出、项目的 `.lake/build` 和 `.lake/cache`、Mathlib 的下载目录以及 `TMPDIR` 均在卷内。运行日志放在卷外的 `RUNNER_TEMP/original-compressed-evidence`。
3. 监督器每 15 秒记录宿主空间、卷空间和映像实际分配的字节数。宿主可用空间低于 3 GiB 或卷低于 1 GiB 时，中止整个子进程组并以非零状态结束。正常结束和可捕获的失败都会尝试卸载并移除映像。若卸载失败，保留映像到 VM 销毁，以免删除仍在使用的后端文件。

## 恢复与成功条件

- 从发布资产下载并校验 elan 4.2.3 和 Lean 4.33.1 的 Linux x64 压缩包。把工具链注册为 `leanprover/lean4:v4.33.1`，另核对 Lean 报告的 Git 提交。
- 先用本仓已有的清单检查器将归档基线 `b32465bf0a42b702d7834fbb5f983fe413fa5aa6` 的原始模块逐一对应到缓存清单，再检出缓存客户 `dfb571ff830b527224f1af09b00c7cccfc3b7ab3` 并核对来源树、依赖及配置。缓存客户有额外的 Challenge 和缓存基础设施，原始模块统计来自归档基线。
- 运行客户的 `lake exe cache get`。客户依次取得 Mathlib 缓存，按冻结清单逐件校验项目归档，注册 Lake 映射并以 stock leantar 解包。只对这一个项目下载器的 500 路 curl 配置施加 **64 路并发上限**。保留上游逐件 SHA-256、已完成归档复用、curl 重试、三轮检查与原子移动。这里限制同时传输数，每秒请求数由网络和服务端决定。全新的托管任务从冷缓存开始。项目归档的 175,187 次请求若要在 4 小时内完成，平均至少需要约 12.2 个成功响应/秒。[客户端入口](https://github.com/homeowmorphism/riemann-hypothesis-original/blob/dfb571ff830b527224f1af09b00c7cccfc3b7ab3/scripts/lake-cache-get.sh) · [原生下载器](https://github.com/homeowmorphism/riemann-hypothesis-original/blob/dfb571ff830b527224f1af09b00c7cccfc3b7ab3/scripts/rh-buildq/fetch-artifacts.py)
- 再验证冻结清单 SHA-256，检查每个模块的 `.olean`、`.ilean`、`.c`、`.trace` 均为非空普通文件，合计 700,748 个。最后执行 **`lake --no-build --rehash build Main`**。命令须退出 0，日志须含 Lake 的 `All targets up-to-date`，源码工作树须仍与固定提交匹配。直接命令失败或任何阶段中断均使任务失败。

证据包括 `runner.log`、退出阶段、容量时间序列、Lean/Lake 版本、四类文件的数量与字节总数以及原始 `rehash.log`。只有成功通过所有检查，监督器才会在 `result.json` 中给出 `lake_no_build_rehash_main_passed: true`。早期失败、平台强制取消、上传被中断时可能只有部分日志。工作流不包含自动定时、推送触发或缓存发布。

## 本地验证边界

已用 Lean 4.33.1 检查小项目的三种状态。缺少产物及源码改变均返回 3，匹配的既有产物返回 0，并输出 `All targets up-to-date`。已用相同 elan 版本测试工具链名称注册与执行。已检查监督器的成功、假零退出、子进程失败及容量止损，检查产物重复、缺失和符号链接拒绝路径，并以本地 HTTP 服务检验并发包装器保留调用者的 User-Agent。Btrfs 实样做过数据校验和复核，SquashFS 抽取五个模块的全部 20 个文件与重新解包的原件逐字节匹配。本地环境无法挂载 loop 设备。标准 GitHub runner 上的全量挂载、175,187 模块恢复和最终 rehash，须查看该工作流实际执行后的收据。

主分支更改上述工作流或其执行脚本时自动启动；也可通过工作流页面手动启动。
