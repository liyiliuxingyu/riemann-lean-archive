# 原始基线 Main 压缩卷复验收据

2026 年 12 月 4 日北京时间 11:05，公开标准 Ubuntu 24.04 runner 完成了 `lake --no-build --rehash build Main`。Lean 4.33.1 所附 Lake 的日志记录 **All targets up-to-date (183893 jobs).** 监督器报告退出码 0，受监督过程历时 **1,712.59 秒**。这次执行核实了固定源树与已发布缓存对 Lake 的一致性；完整证明的从源码重编译仍是另一项核验。[GitHub 作业](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/47252893648/job/144772833616) · [原始收据](result.json) · [Lake 原始输出](rehash.log)

归档基线为 `b32465bf0a42b702d7834fbb5f983fe413fa5aa6`。工作流先核对原始模块与已固定 SHA-256 的缓存清单，再检出冻结缓存客户。Mathlib 缓存共解出 **8,690** 件，项目归档首轮下载 **175,187/175,187** 件，SHA-256 核验失败数为零。24 个 stock leantar 工作线程完成解包后，程序对每个项目模块逐一检查四种产物，共 **700,748 个普通非空文件，100,344,532,198 字节**。随后才执行 Main 的重散列并检查冻结源码。[产物计数和字节数](facets.json) · [该次执行的工作流](https://github.com/liyiliuxingyu/riemann-lean-archive/blob/61cf0cd622ae763b579538ad7b2b6de4e29f93bd/.github/workflows/original-compressed-rehash.yml)

| 磁盘指标 | 字节 |
| --- | ---: |
| 启动前宿主可用空间 | 90,964,963,328 |
| Btrfs 稀疏映像上限（72 GiB） | 77,309,411,328 |
| 115 次采样中映像在宿主上的最大分配量 | 48,077,914,112 |
| 115 次采样中宿主可用空间最低值 | 42,886,918,144 |
| 115 次采样中卷内可用空间最低值 | 29,219,627,008 |
| 卸载前 Btrfs 自报已用 | 47,145,639,936 |

采样间隔为 15 秒。映像分配量取自宿主文件的 `st_blocks × 512`。最终 Btrfs 已用量取自卷的分配统计。原始容量时间序列和逐阶段日志均在下载包内。[逐项指标、阶段时间和 Git 固定版本](evidence.json)

[原样 GitHub 下载包](run-47252893648.zip) 为 8,877 字节，共九个成员。其 SHA-256 为 `24132569220715034ad9bfea5e4d10fe1a4662881cce48a0ebd3994c25f9782b`，与 GitHub 记录的 artifact 摘要一致。在本目录运行下列命令可复核下载包和三个直接取出的原始成员。[远端 artifact 15803869640](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/47252893648/artifacts/15803869640)

```bash
printf '%s  %s\n' 24132569220715034ad9bfea5e4d10fe1a4662881cce48a0ebd3994c25f9782b run-47252893648.zip | sha256sum -c -
unzip -t run-47252893648.zip
for member in result.json facets.json rehash.log; do
  cmp "$member" <(unzip -p run-47252893648.zip "$member") || exit 1
done
```
