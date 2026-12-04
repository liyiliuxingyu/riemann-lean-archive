# PR #1 候选的十模块 Lake 检查点

本批次使用原始项目的 `lakefile.toml`、`lake-manifest.json`、`lean-toolchain`。候选提交为 `550ee3100e5b5460da2d373a80a5fffe2c2377f2`，对照基线为 `b32465bf0a42b702d7834fbb5f983fe413fa5aa6`。三个既有改动目标分别是 `ClaimStrip`、`DirichletLZeroSymmetry` 和 `ContinuousConstSMulQuotient`，候选源码中的三个项目闭包取并集，共十个模块，包括新增的 `GammaFactor`。各文件对象及外部依赖提交见[固定输入](slice-inputs.json)。

## 已完成的验证

公开托管作业在固定候选输入上执行了九次常规 Lake 源码编译，另一个模块 `GammaFactor` 从已核实的种子恢复。十个目标均产生原生模块归档。整份可导入检查点有 12 个文件，共 497,813 字节。在另一台机器的空项目目录中，首次 `--no-build` 返回 3。导入后再运行 `--no-build --rehash`，十个项目模块均显示 `Unpacked`，用时 11.846 秒，退出码为 0。恢复所得十份 `.olean`、十份 `.ilean` 和十份 `.c` 的 SHA-256 全部与托管收据一致。[托管作业](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/47258435441/job/144791572446) · [原始收据](checkpoint/receipt.json) · [跨机器复核](cross-machine/verified.json)

本机另行从候选源码重编了 `HalfPlane`。它与托管归档的 SHA-256 完全相同，两个完整 `.trace` JSON 经替换项目、依赖、工具链三处绝对路径前缀后也相同。托管作业通过后，停止本机后续的重复源码构建，再用官方 `Lean.Expr.equal` 将十个恢复模块与先前独立编译的候选组件逐项对照。全部 304 个声明的名称、完整类型、宇宙参数、定理身份相同，304 个完整证明项或定义体也严格相同。[两台机器的归档对照](cross-machine/local-prefix.json) · [304 项比较结果](cross-machine/olean-comparison.json)

候选 `Main` 的项目闭包有 175,188 个模块。这份检查点可供后续批次复用其中十个。整树的源编译与最终 `Main` 验证另行记录。

## 重建与导出

仅把固定的十个项目模块与三份原配置放入源码工作区。外部包来自对应的九个锁定 Git 提交，由原项目的 Lake 按完整 `Mathlib` 和各模块的真正导入关系解析。工作区有自己独立的项目构建目录和缓存。先用 `lake --no-build --rehash build +Mathlib` 核对外部输入，导入随附的 `GammaFactor` 种子，再用原生 `lake --rehash build +模块:ltar` 按依赖顺序构建另九个模块。各自的 `.trace`、Lake 输入哈希以及 `.olean`、`.ilean`、`.c` 的 SHA-256 写入收据。

所有目标就绪后，一次向 Lake 请求十个 `:ltar` 目标，得到完整 `full.jsonl`。`stage/` 保存可直接导入的 `outputs.jsonl`、十个原名 `.ltar` 和 Lake 记录的 ProofWidgets `package-lock.json` 通用 `.art`。完整 GitHub 工件另有按公共缓存服务 `.art` 文件名存储的相同字节，本目录按原生 Lake 文件名只保留一份。发布到该服务时，将每个原生文件按映射使用对应的 `.art` 名称。[可恢复检查点](checkpoint/stage/) · [传输名称与摘要](checkpoint/http-artifacts.json) · [原生文件校验表](checkpoint/SHA256SUMS)

原始托管 ZIP 为 1,804,374 字节，SHA-256 为 `67e2b009b7b1017debbefa19f7d1db1b86662c827d7d6e8ec248cd7f9f26ff46`。本目录原样保留托管生成的每份模块归档、映射、校验表、收据和 `.trace`。日志摘录保留源码编译、解包及命令结束行，可按清单核对完整版。[托管工件摘要](hosted.json) · [日志摘录索引](checkpoint/log-excerpts.json)

## 在后续批次恢复

在同一候选源树、原配置、锁定依赖和固定 Lean 4.33.1 环境中运行下列命令。`checkpoint` 指向含 `stage/` 与 `SHA256SUMS` 的检查点输出目录。为复核下一份目标可将其追加到常规 `lake --rehash build +目标:ltar -o 新映射` 命令中。

```bash
checkpoint=/absolute/path/to/checkpoint
(cd "$checkpoint/stage" && sha256sum -c ../SHA256SUMS)
export LAKE_CACHE_DIR="$PWD/.lake/next-job-cache" LAKE_RESTORE_ARTIFACTS=true
unset LAKE_ARTIFACT_CACHE
lake cache unstage "$checkpoint/stage"
lake --no-build --rehash build \
  +Development.AutomorphicArithmetic.CharacterBoxes.ClaimStrip \
  +Development.AbelianVarietyTheory.Proofs.IwasawaDecomposition.DirichletLZeroSymmetry \
  +ReciprocityTheory.GaloisValuations.ContinuousConstSMulQuotient
```

一次新的手动托管运行的固定输入准备、工作流及产物说明见[手动运行说明](CI.md)。从已准备好完整外部环境的本地固定候选项目复现，可运行下列命令。`--work` 和 `--output` 使用尚不存在的目录。

```bash
python3 slice.py --project /path/to/original --work /tmp/new-slice-job \
  --output /tmp/new-slice-evidence --seed seed
```

对已发布包重复全部恢复核验，可运行以下命令。

```bash
python3 verify_checkpoint.py --project /path/to/original --checkpoint checkpoint \
  --work /tmp/new-restore-job --output /tmp/restore-evidence
```
