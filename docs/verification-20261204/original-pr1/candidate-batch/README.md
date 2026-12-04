# 原 PR 1 的候选模块编译批次 0000

本批次在固定候选提交 `550ee3100e5b5460da2d373a80a5fffe2c2377f2` 上安排从源码编译 128 个只删除重复导入的项目模块及其 128 个未改动的项目依赖，并计划在另一条路径恢复全部 256 个模块。基线为 `b32465bf0a42b702d7834fbb5f983fe413fa5aa6`。实际完成数量由运行工件中的 `receipt.json` 给出。本目录的 [preflight.json](preflight.json) 记录提交前的检查；其中两个测试用小模块只验证驱动程序的编译、打包和冷恢复路径。

## 输入如何选定

沿用八对样本的筛选函数。它核对 19,897 个改动文件的清单及五卷依赖索引，排除十模块切片，并要求每个目标在项目内的传递前置至多有三个，且均不在改动文件及该切片中。符合条件的有 1,570 项。先排未收入八对样本的项，再按传递前置数、UTF-8 模块名的 SHA-256、模块名本身排序。完整顺序（每行一个模块名，末尾有换行）的 SHA-256 为 `982d263f509de71de9b308275b671b832faea80c02f45a2f6ffa4bada095d337`。

本批次为零基偏移 0–127，均在 `Development` 下。每个目标恰好删除一行仍在同文件其余位置出现的导入，并各有一个互不重合的未改项目直接依赖。未改依赖本身没有其他项目内依赖。选样偏向小闭包。完整对象见 [batch.json](batch.json)，SHA-256 为 `53b901a2b4e017b83566b2036964057823ca60db01be0ab15e410df3887303cb`。

在含两个固定提交的 Git 对象库上，可以重算当前批次，也可以把 `--start` 改为 128 生成下一批。每次至多选 128 项。

```bash
python3 freeze.py "$git_dir" ../import-sample/select_sample.py fresh.json --start 0 --count 128
cmp batch.json fresh.json
```

## CI 与验收

工作流位于交付仓库的 `.github/workflows/original-pr1-candidate-batch.yml`。一次标准 GitHub 托管 Ubuntu 24.04 x64 作业先核对 256 份源码及三份原工程配置在两个提交上的 Git blob，共 518 个固定对象引用；确认九个外部包的固定提交和官方 Lean 4.33.1 工具链，取得 Mathlib 官方缓存并执行 `lake --no-build --rehash build +Mathlib`。随后在独立步骤中先运行八对基线／候选比较，再运行本批次。两项产生不同工件，八对的候选不会计入这 128 项。八对步骤需要清单及入选的少数前置归档；128 项步骤完全从原项目源码构造项目内前置。全树项目缓存不是本批次的输入。

每 16 个目标形成一个独立检查点。每轮由 Lake 实际编译两个目标及它们的前置，逐模块核对 `Built` 事件。检查点用原生 `lake ... build +模块:ltar -o full.jsonl` 生成映射，保存原生 `.ltar` 归档，并将该映射涉及的 ProofWidgets 通用工件纳入 `lake cache stage`。恢复试验期间暂时移开源编译路径的构建目录和项目缓存，在只有源码及锁定外部包的新路径先执行 `--no-build --rehash`，应以 3 退出。然后 `lake cache unstage` 并重新运行，逐个要求 `Unpacked`，核对两端的 `.olean`、`.ilean`、生成的 C 文件及 Lake trace 所记的输入和输出哈希。

- `receipt.json` 的 `passed` 和 `counts` 分别记录本次范围的最终结论和计数。首次检查只计入确实报告源码编译的目标、前置，冷恢复另计。对 Mathlib 的计数只统计详细日志中见到的不同 `Replayed Mathlib.*` 模块名。
- 每个 `checkpoint-*/stage/` 含原生归档与映射，`SHA256SUMS` 可在相应检查点目录用 `sha256sum -c SHA256SUMS` 核验。`products.json` 记录 Git blob、归档名、原始 trace 校验值及三个编译产物的字节数、校验值。
- 作业中断时查看最后一个已验收检查点，再手动启动并用 `resume_at` 指定首个未完成检查点的偏移。续跑只计入本次选定的后缀，各次工件以不同运行编号保存。首轮默认偏移为 0。
