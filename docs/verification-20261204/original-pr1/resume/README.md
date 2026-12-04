# PR #1 候选的 Lake 分段构建与恢复

Lean 4.33.1 的 Lake 可以为一批已完成的目标生成可移植的检查点。下一作业能够在新的绝对路径上，用相同源码、外部依赖和原项目配置恢复目标。这里在本机测试了三个项目模块。全树运行所需的磁盘、传输量及总时长仍待实测。

## 固定输入与实测

原始仓库为 `liyiliuxingyu/riemann-lean-archive`，工程位于 `project/lean/original`。基线是 `b32465bf0a42b702d7834fbb5f983fe413fa5aa6`，候选是 `550ee3100e5b5460da2d373a80a5fffe2c2377f2`。Linux 版 Lean 4.33.1 的 `lean --githash` 是 `819816b2e0a3bf405af45ae5c7af2491d8f5bee6`，Mathlib 是 `0df444a360eaa60ab8c11dca51a86af692955474`。两项探针逐项核对原 `lakefile.toml`、`lake-manifest.json`、`lean-toolchain`、测试源码的 Git blob，以及清单中九个依赖仓库的提交。

| 模块 | PR 对该文件的改动 | 实测 |
|---|---|---|
| `Formalism.GammaFactorNonvanishing.GammaFactor` | 新增 | 正式源码经 Lean 展开，得到 2,731 字节的归档，随后删除原构建目录与私有缓存。在另一目录，冷运行返回 3，导入检查点后返回 0。 |
| `Formalism.LocalToGlobal.NumberFieldFamilies.OwnStruct` | 无 | 首批归档 48,648 字节。修改新工作目录中的源码后，原检查点无法满足修改后的输入，`--no-build` 返回 3。 |
| `BuildAid.D1` | 无 | 第二批再次请求前一目标和本目标，只增加一个 1,161 字节的归档。第三个目录依次导入两层后，两目标在 `--no-build --rehash` 下均通过。 |

`gamma.json` 与 `observed.json` 记录每条命令的退出码、Lake 输入哈希、检查点 SHA-256，以及恢复前后的 `.olean`、`.ilean`、`.c` 三项 SHA-256。每个模块三项均逐字节一致。PR 新增模块的唯一直接导入是 `Mathlib.NumberTheory.LSeries.DirichletContinuation`，本机补齐其 3,550 个外部模块的正式缓存，先以 `--no-build --rehash` 验证该导入再编译候选。两个工作目录共享这批外部输出。

新模块探针采用 Lake 默认的只读缓存模式保护共享的外部构建物，将 Lake 刚生成的根模块 `.ltar` 按 Lake 输出映射中的原名复制到私有缓存，再调用 `lake cache stage`。完整 `-o` 文件另含 ProofWidgets `package-lock.json` 的一个 `.art`，它和外部包一起供应。实测层只选取根模块的一条映射，完整表和所取子表均见 `gamma.json`。前两层的独立探针则在开启写缓存的普通模式直接调用 `stage`。

## 重复两项探针

在一份固定候选的本地检出中执行下列命令。`here` 指向本说明所在目录，临时工作目录须预先不存在。`lake exe cache get` 用于准备普通检出所需的外部构建物，保留 Lake 下载的完整输出（包括 `.ilean` 和 `.c`）。

```bash
set -euo pipefail
project=$(pwd)/project/lean/original
here=$(pwd)/docs/verification-20261204/original-pr1/resume
cd "$project"
export RUST_MIN_STACK=67108864 LEAN_NUM_THREADS=2
lake exe cache get Mathlib.NumberTheory.LSeries.DirichletContinuation
python3 "$here/probe.py" "$project" /tmp/lake-two-job /tmp/lake-two-job-observed.json
python3 "$here/changed_probe.py" "$project" /tmp/lake-gamma-job /tmp/lake-gamma-observed.json
```

## 直接使用这份实际候选检查点

`seed/` 是上述 `GammaFactor` 实测生成的原始两文件目录，仅提供候选新增模块 `Formalism.GammaFactorNonvanishing.GammaFactor`。固定候选源树及其外部依赖就绪后，在原始项目根目录使用下列命令。若要亲自观察 `Unpacked`，从没有该项目构建物、且该目标未写入缓存的干净目录开始。

```bash
(cd "$here/seed" && sha256sum -c - <<'SUMS'
00ba4b88d7247733abb2bfa622a8550994bd7d23ab1840292b3ab6e2abc83cef  de5e2088f5ced408.ltar
5e22ceb89989b1dc93c76297f403a59caf2542867c8bb2f9de9e4644d1e09b01  outputs.jsonl
SUMS
)
export LAKE_CACHE_DIR="$PWD/.lake/checkpoint-cache" LAKE_RESTORE_ARTIFACTS=true
unset LAKE_ARTIFACT_CACHE
lake --no-build --rehash build +Mathlib.NumberTheory.LSeries.DirichletContinuation
lake cache unstage "$here/seed"
lake --no-build --rehash -v build +Formalism.GammaFactorNonvanishing.GammaFactor
```

`seed/outputs.jsonl` 把目标实际输入哈希 `14ed009112cc407b` 对应到归档 `de5e2088f5ced408.ltar`。下一批可把此目录作为已验证的首层，并将 `"$here/seed/outputs.jsonl"` 作为下节 `delta.py` 的一个旧层参数。由本轮源码重新打包和复核此文件的完整步骤在 `changed_probe.py` 中。

## 继续候选源码构建

在标准 runner 上准备固定候选的真实源树、相同的工具链及平台、经核验的外部构建物。已有基线产物须保留发布者的输入哈希与归档对应关系，由 Lake 对候选输入计算哈希。按依赖先后只选一批适合本轮剩余时间的目标。以下命令以新增的 `GammaFactor` 作首批目标。`job_dir` 应位于空间充足的卷上，每批取一个新目录。在正常的可写检出中可以启用 Lake 写缓存。

```bash
set -euo pipefail
export LAKE_RESTORE_ARTIFACTS=true LAKE_ARTIFACT_CACHE=true RUST_MIN_STACK=67108864
export LAKE_CACHE_DIR="$PWD/.lake/checkpoint-cache"
module=Formalism.GammaFactorNonvanishing.GammaFactor
job_dir=$(mktemp -d)
lake --rehash build "+$module:ltar" -o "$job_dir/full.jsonl"
# 后续批次在命令末尾追加所有已验证旧层的 outputs.jsonl，首批没有旧层。
python3 "$here/delta.py" "$job_dir/full.jsonl" "$job_dir/delta.jsonl"
lake cache stage "$job_dir/delta.jsonl" "$job_dir/stage"
(cd "$job_dir/stage" && find . -maxdepth 1 -type f -print0 | sort -z | xargs -0 -r sha256sum > ../SHA256SUMS)
```

前一作业上传 `stage/`、`SHA256SUMS` 和收据，收据应包含源码提交、平台、Lean 版本、依赖清单、目标、`full.jsonl`、构建退出码、前层的工作流 ID 与摘要。下一作业从这些 ID 下载各层，逐层核对摘要并导入。在新的绝对路径下运行下列命令。最后一个目标可替换成实际检查点中的目标。

```bash
# checkpoint_dirs 是按创建顺序排列的已下载目录数组。
for layer in "${checkpoint_dirs[@]}"; do
  (cd "$layer/stage" && sha256sum -c ../SHA256SUMS)
  lake cache unstage "$layer/stage"
done
lake --no-build --rehash build "+$module"
```

每批应在有时间写出、校验和上传检查点时结束。`-o` 在构建结束时写表，也会收录本次访问的已缓存项目模块及个别外部通用产物，行数不能用作新编译模块数。应只发布确定退出成功的批次，按已验证的旧层逐对扣除相同的输入哈希与归档描述。`delta.py` 遇到同输入对应不同产物时会报错，便于追查来源。大型目标会展开其传递闭包，首次生成 `-o` 表仍可能重打包许多可复用依赖；分拆目标、共享经过验证的基线卷并预留上传时间均需实际测量。GitHub 每个托管作业限时六小时，跨作业要显式保存和下载产物。[时限](https://docs.github.com/en/actions/reference/limits) · [作业产物](https://docs.github.com/en/actions/tutorials/store-and-share-data)

候选 `Main` 的项目闭包有 175,188 个模块。源码及导入链层面有 113,853 个受影响，另有 61,335 个模块的源码及传递依赖都未改变。实际命中数由该环境下的 Lake trace 决定。最终需在候选源码上单独执行 `lake --no-build --rehash build +Main`，同时保留本轮真实编译与缓存恢复各自的记录。这里的三个恢复试验只覆盖表中的对象，完整候选 `Main` 尚未在本试验中构建。
