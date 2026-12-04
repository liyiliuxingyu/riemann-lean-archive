# PR #1 候选的十模块 Lake 检查点

本批次使用原始项目的 `lakefile.toml`、`lake-manifest.json`、`lean-toolchain`。候选提交为 `550ee3100e5b5460da2d373a80a5fffe2c2377f2`，对照基线为 `b32465bf0a42b702d7834fbb5f983fe413fa5aa6`。三个既有改动目标分别是 `ClaimStrip`、`DirichletLZeroSymmetry` 和 `ContinuousConstSMulQuotient`，候选源码中的三个项目闭包取并集，共十个模块，包括新增的 `GammaFactor`。各文件对象及外部依赖提交见[固定输入](slice-inputs.json)。

## 重建与导出

仅把固定的十个项目模块与三份原配置放入源码工作区。外部包来自对应的九个锁定 Git 提交，由原项目的 Lake 按完整 `Mathlib` 和各模块的真正导入关系解析。工作区有自己独立的项目构建目录和缓存。先用 `lake --no-build --rehash build +Mathlib` 核对外部输入，导入随附的 `GammaFactor` 种子，再用原生 `lake --rehash build +模块:ltar` 按依赖顺序构建另九个模块。各自的 `.trace`、Lake 输入哈希以及 `.olean`、`.ilean`、`.c` 的 SHA-256 写入收据。

所有目标就绪后，一次向 Lake 请求十个 `:ltar` 目标，得到完整 `full.jsonl`。`stage/` 保存可直接导入的 `outputs.jsonl`、十个原名 `.ltar` 和 Lake 记录的 ProofWidgets `package-lock.json` 通用 `.art`。`http-artifacts/` 另按公共缓存服务的文件名约定提供相同字节，原生名称与传输名称的对应关系见 `http-artifacts.json`。`SHA256SUMS` 对应 `stage/` 的完整文件清单。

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

托管运行的固定输入准备、工作流及产物说明见[手动运行说明](CI.md)。从已准备好完整外部环境的本地固定候选项目复现，可运行下列命令。`--work` 和 `--output` 使用尚不存在的目录。

```bash
python3 slice.py --project /path/to/original --work /tmp/new-slice-job \
  --output /tmp/new-slice-evidence --seed seed
```
