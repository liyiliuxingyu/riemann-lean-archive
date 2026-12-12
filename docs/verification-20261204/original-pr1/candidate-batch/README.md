# 原 PR 1 的候选模块分批编译与冷恢复

各批次使用固定候选提交 `550ee3100e5b5460da2d373a80a5fffe2c2377f2` 和基线 `b32465bf0a42b702d7834fbb5f983fe413fa5aa6`。每批最多选 128 个只删除重复导入的项目模块，连同它们的项目依赖从源码编译并在另一条路径恢复。实际完成数量由运行工件中的 `receipt.json` 给出。[preflight.json](preflight.json) 记录首次提交前的检查，其中两个测试用小模块只验证驱动程序的编译、打包和冷恢复路径。

## 输入如何选定

沿用八对样本的筛选函数。它核对 19,897 个改动文件的清单及五卷依赖索引，排除十模块切片，并要求每个目标在项目内的传递前置至多有三个，且均不在改动文件及该切片中。符合条件的有 1,570 项。先排未收入八对样本的项，再按传递前置数、UTF-8 模块名的 SHA-256、模块名本身排序。完整顺序（每行一个模块名，末尾有换行）的 SHA-256 为 `982d263f509de71de9b308275b671b832faea80c02f45a2f6ffa4bada095d337`。

首批为零基偏移 0–127，均在 `Development` 下。每个目标恰好删除一行仍在同文件其余位置出现的导入，并各有一个互不重合的未改项目直接依赖。未改依赖本身没有其他项目内依赖。选样偏向小闭包。完整对象见 [batch.json](batch.json)，SHA-256 为 `53b901a2b4e017b83566b2036964057823ca60db01be0ab15e410df3887303cb`。

在含两个固定提交的 Git 对象库上，可以重算第 0000 批。将 `--start` 分别改为 128、256 可重算第 0001、0002 批。每次至多选 128 项。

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

## 已验收批次与续编

第 0000 批的 128 个改动目标、128 个未改动前置均已实编和冷恢复。[按组保存的原生检查点与原始收据](evidence-0000/README.md)

第 0001 批取排序表的零基偏移 128–255，另有 128 个未改动项目模块作为前置。两批的改动目标互不重合。固定清单已按前述选样规则重算，并核对两端的 512 个源对象引用与六个配置对象引用。[第 0001 批输入](batch-0001.json)

手动运行可用 `batch` 选择 0000、0001 或 0002。每个批次的 `resume_at` 都从本批的 0 计起。第 0001、0002 批只运行自身的构建与冷恢复，首个归档分别为 `checkpoint-0128` 和 `checkpoint-0256`。

[第 0002 批输入](batch-0002.json)取偏移 256–383，清单 SHA-256 为 `481a7a80c0870ce2dee4b094d2d62c82a5924bccac5a6b43624e23509eff6466`。基线、候选两端的 518 个 Git 对象引用已逐一核对。128 个目标分别只删除一行重复导入，128 个前置保持不变。这 256 个模块与前两批均不重合。用上文命令指定 `--start 256 --count 128` 可重算输入。编译、冷恢复结论另据实际日志记录。

## 核验下载的 Actions 工件

将 GitHub 所列的工件 SHA-256 和运行所用的固定清单分别传给 [verify_artifact.py](verify_artifact.py)。脚本只读 ZIP，核对编译和冷恢复日志中的逐个模块名、各组归档哈希、阶段终态、Lake 映射及产物表。下例已用完整第 0000 批工件实测，得到 128 个改动目标、256 个源码编译模块、256 个恢复模块及 8 个检查点。它读取产物表中记录的三个分面摘要；原生冷恢复由托管 Lake 执行。

```sh
python3 verify_artifact.py --artifact downloaded-actions.zip \
  --sha256 f5d58676b8c247b336c0c69b969afe865425e03835938b8611d03ab8ef838e70 \
  --manifest batch.json
```

对第 0001 批，换用 `batch-0001.json` 和对应工件在 GitHub 上的摘要。默认验收完整批次。仅验收续编的后缀时传入与运行一致的 `--resume-at`，输出给出实际覆盖的偏移区间。任一项目未通过均返回非零。

第 0000 批又使用官方 leantar 在空目录解包了 256 个模块，独立读回并核对了全部 768 个编译产物。恢复 trace 的依赖键和产物映射逐模块匹配原编译收据，恢复后的 trace 文件有各自的字节摘要。[实际解包、差异和复验命令](unpacked-0000.md)

第 0001 批已在固定候选上完成。256 个模块的编译和恢复事件逐名相同，独立解包的 768 个编译产物也均匹配原编译收据。与第 0000 批合计覆盖 512 个不同模块。[本批检查点与证据](evidence-0001/README.md)

第 0002 批已[通过验收](evidence-0002/README.md)。128 个目标和 128 个未改前置共 256 个模块，编译与冷恢复逐名对应，另行解包的 768 个编译产物与原编译记录一致。三批累计 768 个不同项目模块和 24 组原生检查点，下一处零基偏移为 384。

## 保存与复核原生检查点

在本目录运行 [pack_batch.py](pack_batch.py) 可从下载的原始附件建立新证据目录。用 GitHub 返回的 ZIP 摘要及对应的固定清单执行，脚本会在归档前核验附件，逐命令核对项目事件名称和出现次数，再读回每组 ZIP 与命令日志。日志保留解压正文，`LOGS.json` 同时记录原成员与正文的摘要。原生解包复核另用 [verify_unpacked.py](verify_unpacked.py)，其标准输出为 `native-receipt.json` 的内容。

```sh
python3 pack_batch.py --artifact "$zip" --sha256 "$digest" --manifest "$plan" --out "$new_dir"
python3 verify_unpacked.py --artifact "$zip" --sha256 "$digest" --manifest "$plan" \
  --leantar "$leantar" --traces "$new_dir/native-traces.jsonl.gz" > "$new_dir/native-receipt.json"
```

附件过期后，可用 [check_archived_batch.py](check_archived_batch.py) 复核已完整归档的批次。它会核对固定源码及外部依赖的版本、命令与退出码、实际日志中逐名出现的编译和冷恢复事件、检查点的 CRC 与 SHA-256、Lake 映射、原始收据和 trace 记录。第 0002 批另存了 GitHub 作业摘录 `job-events.log` 和 `archive.json`，脚本会一并核对这两个来自附件外部的记录。第 0000 批只保存事件摘录，沿用其独立核验入口。

```sh
python3 check_archived_batch.py --manifest batch-0002.json --evidence evidence-0002
python3 check_archived_batch.py --manifest batch-0002.json --evidence evidence-0002 --leantar "$leantar"
```

第二条命令使用 [Lean 4.33.1 Linux 发行包的 leantar](unpacked-0000.md)，重新解包每个原生归档并散列三个编译产物。第一条命令仅核对已存证据，输出 `facets_rehashed=0`。两条命令均不需要原始 Actions ZIP。若要复算该 ZIP 本身的摘要，需保留最初下载的文件。
