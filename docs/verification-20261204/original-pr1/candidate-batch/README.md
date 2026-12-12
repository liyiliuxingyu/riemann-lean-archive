# 原始 PR #1 的小依赖闭包验收

2026 年 12 月 12 日，固定筛选条件下的 **1,570 个目标**均已从候选源码编译并冷恢复。另有 1,840 个不同的未改前置，两者合计 3,410 个不同项目模块。全组涉及 19,897 项重复导入清理中的一个子集。原始候选的 `Main` 包含 175,188 个项目模块，全树集成构建仍待完成。

[第 0003–0012 批作业](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48924385562)使用[提交 8dce2bd](https://github.com/liyiliuxingyu/riemann-lean-archive/commit/8dce2bd3df4cc96761661a01b86c7fbc50712c15)。选批步骤核对已有收据，跳过已成功的 0000–0002，新增 1,186 个目标。下载的每个附件都核对了 SHA-256、长度、ZIP CRC、固定清单和作业日志。前三批仍使用原有检查点，本轮重新下载其原始附件并补齐上传和日志记录。

| 批号 | 零基偏移 | 修改目标 | 源码编译 | 冷恢复 | 新增模块 | 检查点 | 作业 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [0000](evidence-0000/README.md) | 0–127 | 128 | 256 | 256 | 256 | 8 | [通过](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/47259444113/job/144794980290) |
| [0001](evidence-0001/README.md) | 128–255 | 128 | 256 | 256 | 256 | 8 | [通过](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48546471903/job/149151834560) |
| [0002](evidence-0002/README.md) | 256–383 | 128 | 256 | 256 | 256 | 8 | [通过](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48912166590/job/150430034146) |
| [0003](evidence-0003/README.md) | 384–511 | 128 | 256 | 256 | 256 | 8 | [通过](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48924385562/job/150471265856) |
| [0004](evidence-0004/README.md) | 512–639 | 128 | 256 | 256 | 256 | 8 | [通过](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48924385562/job/150471265803) |
| [0005](evidence-0005/README.md) | 640–767 | 128 | 256 | 256 | 256 | 8 | [通过](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48924385562/job/150471265806) |
| [0006](evidence-0006/README.md) | 768–895 | 128 | 256 | 256 | 256 | 8 | [通过](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48924385562/job/150471265816) |
| [0007](evidence-0007/README.md) | 896–1023 | 128 | 256 | 256 | 256 | 8 | [通过](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48924385562/job/150471265804) |
| [0008](evidence-0008/README.md) | 1024–1151 | 128 | 339 | 371 | 334 | 8 | [通过](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48924385562/job/150471265888) |
| [0009](evidence-0009/README.md) | 1152–1279 | 128 | 340 | 372 | 309 | 8 | [通过](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48924385562/job/150471265801) |
| [0010](evidence-0010/README.md) | 1280–1407 | 128 | 377 | 415 | 334 | 8 | [通过](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48924385562/job/150471265877) |
| [0011](evidence-0011/README.md) | 1408–1535 | 128 | 363 | 463 | 307 | 8 | [通过](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48924385562/job/150471265813) |
| [0012](evidence-0012/README.md) | 1536–1569 | 34 | 108 | 110 | 78 | 3 | [通过](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/48924385562/job/150471265849) |
| 合计 | 0–1569 | 1,570 | 3,575 | 3,779 | 3,410 | 99 | |

每批的源码编译列按该批内不同模块计数。冷恢复列按每个检查点实际发生的 `Unpacked` 事件计数。新增模块列剔除了更早批次出现的前置。表中顺序按批号排列，作业完成时间可以不同。[逐批统计与摘要](series.json)

- 99 组冷恢复均先在无缓存状态下确认无法直接构建，再导入检查点，在禁止编译的模式下恢复。1,319 份命令和环境日志已归档。独立解包检查了 11,337 份产物的长度和 SHA-256。每份恢复 trace 的依赖键和输出映射都与编译记录相符，整份 trace 摘要相同的有 0 份。
- 用官方 Lean 读回去重后的 3,410 对模块，核对 18,313 条声明，其中修改目标自身有 1,579 条。两端均可读值的 18,094 对证明或定义体全部相同。比较的名称、类别、原始类型、宇宙参数、定理身份和导出公理表均无差异，记录中只出现 `propext`、`Classical.choice` 和 `Quot.sound` 的子集。
- 公开基线与 MIT 清单的 `.olean` 完整摘要有 1,026 项匹配。按批号、检查点顺序选取第一次出现的候选产物，与公开基线有 1,026 项匹配，与 MIT 清单有 1,026 项匹配。逐声明复核使用公开基线归档中的真实文件，未把摘要不同的项当作与 MIT 文件逐字节相同。
- 合并全组和另外十个模块的原生检查点，得到 3,420 个不同项目模块及一个共用工件。在独立缓存中实际执行了 Lake 导入和导出，重导出的 3,422 个文件共 47,256,504 字节，与合并输入逐一相同。[合并与往返摘要](roundtrip.json)

各批次使用固定候选提交 `550ee3100e5b5460da2d373a80a5fffe2c2377f2` 和基线 `b32465bf0a42b702d7834fbb5f983fe413fa5aa6`。每批最多选 128 个只删除重复导入的项目模块，连同它们的项目依赖从源码编译并在另一条路径恢复。实际完成数量由运行工件中的 `receipt.json` 给出。[preflight.json](preflight.json) 记录首次提交前的检查，其中两个测试用小模块只验证驱动程序的编译、打包和冷恢复路径。

## 输入如何选定

沿用八对样本的筛选函数。它核对 19,897 个改动文件的清单及五卷依赖索引，排除十模块切片，并要求每个目标在项目内的传递前置至多有三个，且均不在改动文件及该切片中。符合条件的有 1,570 项。先排未收入八对样本的项，再按传递前置数、UTF-8 模块名的 SHA-256、模块名本身排序。完整顺序（每行一个模块名，末尾有换行）的 SHA-256 为 `982d263f509de71de9b308275b671b832faea80c02f45a2f6ffa4bada095d337`。

首批为零基偏移 0–127，均在 `Development` 下。每个目标恰好删除一行仍在同文件其余位置出现的导入，并各有一个互不重合的未改项目直接依赖。未改依赖本身没有其他项目内依赖。选样偏向小闭包。完整对象见 [batch.json](batch.json)，SHA-256 为 `53b901a2b4e017b83566b2036964057823ca60db01be0ab15e410df3887303cb`。

在含两个固定提交的 Git 对象库上，可以重算第 0000 批。第 i 批从偏移 128i 开始，取至多 128 项。第 0012 批从 1536 开始，只有 34 项。

```bash
python3 freeze.py "$git_dir" ../import-sample/select_sample.py fresh.json --start 0 --count 128
cmp batch.json fresh.json
```

## CI 与验收

工作流位于交付仓库的 `.github/workflows/original-pr1-candidate-batch.yml`。前 3 批每批在 GitHub 托管 Ubuntu 24.04 x64 作业中核对两端各 256 份源码和三份配置，共 518 个固定对象引用。作业确认九个外部包的固定提交和官方 Lean 4.33.1 工具链，取得 Mathlib 官方缓存并执行 `lake --no-build --rehash build +Mathlib`。仅第 0000 批另做八对基线与候选比较，比较结果作为独立工件保存。各批均从源码构造项目内前置。

每 16 个目标形成一个独立检查点。每轮由 Lake 实际编译两个目标及它们的前置，逐模块核对 `Built` 事件。检查点用原生 `lake ... build +模块:ltar -o full.jsonl` 生成映射，保存原生 `.ltar` 归档，并将该映射涉及的 ProofWidgets 通用工件纳入 `lake cache stage`。恢复试验期间暂时移开源编译路径的构建目录和项目缓存，在只有源码及锁定外部包的新路径先执行 `--no-build --rehash`，应以 3 退出。然后 `lake cache unstage` 并重新运行，逐个要求 `Unpacked`，核对两端的 `.olean`、`.ilean`、生成的 C 文件及 Lake trace 所记的输入和输出哈希。

- `receipt.json` 的 `passed` 和 `counts` 分别记录本次范围的最终结论和计数。首次检查只计入确实报告源码编译的目标、前置，冷恢复另计。对 Mathlib 的计数只统计详细日志中见到的不同 `Replayed Mathlib.*` 模块名。
- 每个 `checkpoint-*/stage/` 含原生归档与映射，`SHA256SUMS` 可在相应检查点目录用 `sha256sum -c SHA256SUMS` 核验。`products.json` 记录 Git blob、归档名、原始 trace 校验值及三个编译产物的字节数、校验值。
- 作业中断时查看最后一个已验收检查点，再手动启动并用 `resume_at` 指定首个未完成检查点的偏移。续跑只计入本次选定的后缀，各次工件以不同运行编号保存。首轮默认偏移为 0。


手动运行可选 0000–0012 中的一个批号和批内起始偏移。第 0012 批的起始偏移只可取 0、16、32。

## 核验下载的 Actions 工件

将 GitHub 所列的工件 SHA-256 和运行所用的固定清单分别传给 [verify_artifact.py](verify_artifact.py)。脚本只读 ZIP，核对编译和冷恢复日志中的逐个模块名、各组归档哈希、阶段终态、Lake 映射及产物表。下例已用完整第 0000 批工件实测，得到 128 个改动目标、256 个源码编译模块、256 个恢复模块及 8 个检查点。它读取产物表中记录的三个分面摘要；原生冷恢复由托管 Lake 执行。

```sh
python3 verify_artifact.py --artifact downloaded-actions.zip \
  --sha256 f5d58676b8c247b336c0c69b969afe865425e03835938b8611d03ab8ef838e70 \
  --manifest batch.json
```

对第 0001 批，换用 `batch-0001.json` 和对应工件在 GitHub 上的摘要。默认验收完整批次。仅验收续编的后缀时传入与运行一致的 `--resume-at`，输出给出实际覆盖的偏移区间。任一项目未通过均返回非零。

第 0000 批又使用官方 leantar 在空目录解包了 256 个模块，独立读回并核对了全部 768 个编译产物。恢复 trace 的依赖键和产物映射逐模块匹配原编译收据，恢复后的 trace 文件有各自的字节摘要。[实际解包、差异和复验命令](unpacked-0000.md)

## 保存与复核原生检查点

在本目录运行 [pack_batch.py](pack_batch.py) 可从下载的原始附件建立新证据目录。用 GitHub 返回的 ZIP 摘要及对应的固定清单执行，脚本会在归档前核验附件，逐命令核对项目事件名称和出现次数，再读回每组 ZIP 与命令日志。日志保留解压正文，`LOGS.json` 同时记录原成员与正文的摘要。原生解包复核另用 [verify_unpacked.py](verify_unpacked.py)，其标准输出为 `native-receipt.json` 的内容。

```sh
python3 pack_batch.py --artifact "$zip" --sha256 "$digest" --manifest "$plan" --out "$new_dir"
python3 verify_unpacked.py --artifact "$zip" --sha256 "$digest" --manifest "$plan" \
  --leantar "$leantar" --traces "$new_dir/native-traces.jsonl.gz" > "$new_dir/native-receipt.json"
```

附件过期后，可用 [check_archived_batch.py](check_archived_batch.py) 复核已完整归档的批次。它会核对固定源码及外部依赖的版本、命令与退出码、实际日志中逐名出现的编译和冷恢复事件、检查点的 CRC 与 SHA-256、Lake 映射、原始收据和 trace 记录。每批必须同时包含作业摘录 `job-events.log` 和上传记录 `archive.json`。第 0000 批沿用原版原生收据与 trace 表路径，且当时的工作流尚未设置批次环境变量。

```sh
python3 check_archived_batch.py --manifest batch-0002.json --evidence evidence-0002
python3 check_archived_batch.py --manifest batch-0002.json --evidence evidence-0002 --leantar "$leantar"
```

第二条命令使用 [Lean 4.33.1 Linux 发行包的 leantar](unpacked-0000.md)，重新解包每个原生归档并散列三个编译产物。第一条命令仅核对已存证据，输出 `facets_rehashed=0`。两条命令均不需要原始 Actions ZIP。若要复算该 ZIP 本身的摘要，需保留最初下载的文件。

## 复核声明与公理

每批的 `interfaces.jsonl.gz` 按检查点和模块名记录一次比较。每一行对应一份实际解包的候选 `.olean`。基线比较端来自[公开编译缓存](../../original-cache/README.md)。[比较程序](compare_cache.py)先核对两份固定清单和基线归档的 SHA-256，再以 Lean 4.33.1 的 `readModuleData` 读回两端的模块数据。它复用[八对样本的 Lean 程序](../import-sample/Compare.lean)，将单对入口封装成循环，逐对保持相同的比较规则。MIT 清单只提供文件 SHA-256，不能用它直接比对声明。

- 逐名检查声明增删、种类、宇宙参数、定理身份和未经改写的类型。两端都能读到值时，对证明项或定义体使用 `Expr.equal`。一端有值而另一端无值会记为差异。
- 读取 Lean 4.33.1 的导出公理表，逐项核对是否缺失及其内容、顺序。导出记录依赖这个版本的内部表示。检查内容不包括重新推导每一条证明项或重放整个导入环境。
- 文件摘要按完整字节计算，声明比较只涉及明确列出的字段。两种结果分别记录。多个检查点包含相同前置时，每份都与基线比较。汇总声明数量时只计入第一次出现的模块。

在本目录中可以复现任一批的逐声明比较。将 `bin` 指向已核对摘要的 Lean 4.33.1 Linux 发行包的 `bin` 目录。首次运行会按需下载公开基线归档，之后复用已核对的文件。

```bash
b=0003
cache=$(mktemp -d)
curl -fLsS -o "$cache/modules.jsonl.gz" https://rh-cache.taucetiproject.org/bootstrap/e50d09817ad81469f737e8f637561e6ccf86c670/modules.jsonl.gz
curl -fLsS -o "$cache/project-oleans.sha256" https://math.mit.edu/~drew/grh/project-oleans.sha256
python3 -B compare_cache.py --batch "$b" --bin "$bin" --cache "$cache" --out "$cache/replay.gz"
cmp <(gzip -dc "$cache/replay.gz") <(gzip -dc "evidence-$b/interfaces.jsonl.gz")
```

## 一次核对全组并导出合并缓存

[汇总脚本](check_series.py)按固定顺序核对 13 批的清单、逐名事件、检查点、附件上传记录、原生解包与声明比较的收据，并对跨检查点和跨批次的前置取并集。CI 在离线模式下核对记录。传入 `--leantar` 时会实际重解包和散列每份编译产物。两种模式都不下载原始大附件，不会再次运行 Lean 比较器。

```bash
python3 -B test_archived_batch.py -v
python3 -B check_series.py --check series.json
python3 -B check_series.py --leantar "$bin/leantar" --check series.json
```

用[合并脚本](join_stage.py)把 13 批和[另存的十模块切片](../candidate-slice/README.md)合成可直接导入的 Lake 目录。程序会核对输入映射及文件内容。若遇到同一模块的源码或依赖键不一致、同一键指向不同文件、同名文件字节不同等情况，程序会退出并报告冲突。下列操作使用全新目录，不覆盖原有缓存。

```bash
work=$(mktemp -d)
python3 -B join_stage.py --lake "$bin/lake" --out "$work/stage" > "$work/roundtrip.json"
cmp "$work/roundtrip.json" roundtrip.json
```

传入 `--lake` 后，程序在名为 `tree` 的临时空包中执行 `lake cache unstage`，核对落盘映射，再执行 `lake cache stage` 并逐文件核对原始和导出目录。这个往返试验只检查缓存传输。每组独立恢复后的 `--no-build --rehash` 结果见各批命令日志。使用合并目录续编时，须在固定候选、配置和依赖环境中执行 `lake cache unstage "$work/stage"`，再由 Lake 核对具体目标的依赖。候选 `Main` 的整树集成验收仍需另行运行。

## 第 0012 批之后的范围

[初次全树日志](../../exact-trees/evidence/README.md)中的 4,436 个过期名称，和已保存的检查点分开统计。对照 13 批与[十模块切片](../candidate-slice/README.md)，13 批覆盖 1,570 个过期目标，切片再覆盖 `GammaFactor` 和 `ContinuousConstSMulQuotient`。余下 2,864 个均为仅删重复导入的目标。重编前置后，Lake 仍可能发现新的下游过期项。

| 以这 2,864 个目标为起点 | 不同项目模块数 |
| --- | ---: |
| 目标及全部项目内传递前置 | 20,228 |
| 其中已列入前述检查点的前置 | 172 |
| 其余未改前置 | 17,192 |
| 检查点以外的目标和前置合计 | 20,056 |

[复算脚本](stale_frontier.py)核对日志中的逐条报错和末尾失败名单、两棵 Git 树、五卷依赖索引及选样顺序。它仍需含两个固定提交的 Git 对象库。以下命令在仓库根目录运行，第二个输出路径应当尚不存在。

```bash
d=docs/verification-20261204/original-pr1/candidate-batch
python3 -B "$d/stale_frontier.py" .git --verify-next-sources --next-manifest /tmp/next.json > /tmp/stale.json
cmp /tmp/stale.json "$d/stale-frontier.json"
sha256sum /tmp/next.json
```

[核算结果](stale-frontier.json)另列出 556 个项目闭包与现有检查点完全不重叠的目标。按项目内前置数、模块名的 SHA-256、模块名排序，先取 128 个目标及其 270 个不同前置，便可从空项目缓存继续编译。新清单使用独立顺序 `stale-disjoint-v1`，从偏移 0 开始。已核对两版源码、删除行和配置共 802 项 Git 对象引用。清单 SHA-256 为 `b858e61927c0ec6cdf2053e8799f37c5075c3c2ae77659b3732a07c17c30bccb`。新清单尚未接入工作流，未进行这一组的编译与恢复。
