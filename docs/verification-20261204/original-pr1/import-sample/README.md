# 只删除重复 `import` 的真实文件抽样

PR #1 的变更清单列有 19,897 对仅删重复 `import` 的文件。本检验抽取其中八对，分别从两个提交读出完整源文件，使用原始 `lakefile.toml` 和 Lean 4.33.1 编译两端。`sample.json` 记录选样，`results.json` 记录实际编译、模块摘要和逐声明比较。

## 选样与输入

`select_sample.py` 核对固定提交中的清单与全部五卷依赖索引。去除另一批已检验的十个模块，并要求项目内传递前置最多三个，且每个前置及其前置的源文件均未变动。共 1,570 个文件满足条件，其中项目闭包大小为 1、2、3、4 的文件分别有 1、1,037、326、206 个。选择时优先较小闭包，以 UTF-8 模块名的 SHA-256 打破平局，先遍历不同一级目录，再遍历更深的相异目录，直到选定八个。这个有意偏向小闭包的样本不能推断全部文件的表现。

入选八对分布在八个不同的源文件目录。每对都只删除一个 `import Mathlib`，同一文件中仍保留更早的 `import Mathlib`。固定域自同构模块直接导入 Mathlib，另七个声明模块各自还依赖一个未改动的原工程模块。后七个前置的 Git blob 在基线和候选相同；其项目内均无进一步导入。八对源文件都重新编译。外部 Mathlib 以及这七个前置可复用。没有使用十模块检查点或新增 `GammaFactor` 检查点。

七个公共归档按固定清单核对 SHA-256，再与 MIT 独立发表的 `.olean` 清单对照。六个 `.olean` 摘要一致。`ExistsDualFrameSpanUnitaryRepresentation` 的摘要不同，这个前置从未修改的真实源码重新编译；脚本逐声明比较公共缓存和此次新构建，再用新生成的归档供两个源码版本共同使用。两端均由 Lake `--no-build --rehash` 检验前置的实际输入，比较各自得到的七份 `.olean` 的 SHA-256。`results.json` 将前置缓存与重新编译的八对源文件分别记录。具体复现命令如下，`git_dir` 是同时含两个提交的本地 Git 目录，`project` 是已准备好固定外部依赖的原版 Lean 工程目录，`here` 是本说明的目录；`work` 应尚不存在。

```bash
set -euo pipefail
base=b32465bf0a42b702d7834fbb5f983fe413fa5aa6
candidate=550ee3100e5b5460da2d373a80a5fffe2c2377f2
export RUST_MIN_STACK=67108864 LEAN_NUM_THREADS=1
(cd "$project" && lake exe cache get Mathlib && lake --no-build --rehash build +Mathlib)
python3 "$here/select_sample.py" "$git_dir" "$PWD/reselected.json"
cmp "$here/sample.json" "$PWD/reselected.json"
curl -fLSs -o "$PWD/modules.jsonl.gz" https://rh-cache.taucetiproject.org/bootstrap/e50d09817ad81469f737e8f637561e6ccf86c670/modules.jsonl.gz
curl -fLSs -o "$PWD/project-oleans.sha256" https://math.mit.edu/~drew/grh/project-oleans.sha256
python3 "$here/verify.py" prepare "$work" "$git_dir" "$project" "$PWD/modules.jsonl.gz" "$PWD/project-oleans.sha256"
python3 "$here/verify.py" run "$work" "$PWD/reproduced.json"
```

`Compare.lean` 使用当前编译器的 `Lean.readModuleData` 逐名比较两端序列化的声明，涉及名称、种类、宇宙参数、原始类型、去除绑定名宏作用域后的类型，以及存在的证明或定义值。类型和值用 `Expr.equal` 直接比较。Lean 4.33.1 的 `exportedAxiomsExt` 提供导出器为每个可见声明保存的传递公理表，报告保留每个声明两端的记录。原始表达式的差异本身不能判定命题在逻辑上不等价。

标准 runner 可沿用同一作业已核验的原工程与外部缓存，调用 `bash import-sample/run-ci.sh "$project" "$RUNNER_TEMP/import-pair-evidence"`。该入口按 `source-pins.json` 从两个固定提交下载各自的原文件，逐个重算 Git blob；无需检出整棵工程。它在独立目录中生成已尝试命令的压缩日志和结果。八对均比较后，严格字段或已导出公理出现差异时，先写完回执再以非零状态结束。
