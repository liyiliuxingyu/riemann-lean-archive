# 原始 Lean 4.33.1 项目的公开构建缓存

归档基线 `b32465bf0a42b702d7834fbb5f983fe413fa5aa6` 的 `project/lean/original/src` 和三个项目配置文件，与上游最初镜像 `40e56bab026552e089d7afcfeff08d2defb9c005` 的 Git 对象逐一相同。缓存维护仓保留了全部原始源文件，额外加入 `Challenge.lean`，并扩充了构建配置以支持缓存及 Challenge 检查。固定清单仅列出原始的 175,187 个模块。[缓存维护仓的源码核对脚本](https://github.com/homeowmorphism/riemann-hypothesis-original/blob/dfb571ff830b527224f1af09b00c7cccfc3b7ab3/scripts/check-frozen.sh)

本仓提交 `22acc126` 的[全树缓存清单核验](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/47251203948)和[交付文件完整性检查](https://github.com/liyiliuxingyu/riemann-lean-archive/actions/runs/47251203926)均已通过。

## 在标准 GitHub runner 核对清单

手动启动 **Verify original cache inventory**。它在公开仓库的标准 Ubuntu runner 上读取 Git 树，验证维护仓的源码树恰好比归档多出固定的 `Challenge.lean`，并逐项对比 175,187 个源模块与经 SHA-256 固定的缓存清单。它另外下载实际的 `Main` 模块归档并核验 SHA-256。该检查覆盖全树的模块清单和一个缓存文件，未执行 Lean。也可在含上述基线提交的 Git 仓库中运行以下命令。

```sh
python3 docs/verification-20261204/original-cache/verify_original_cache.py
```

## 用已发布的编译结果复验 Main

在已安装 Git、elan、curl、GNU coreutils 和 Python 3.11 或更新版本的 Linux 主机上，选择可保留的工作目录。缓存发布者说明一次全新恢复约需 105 GB 可用磁盘。缓存生成记录给出的 `.olean` 和 `.ilean` 总展开大小是 99,269,509,951 字节。GitHub 标准公共 Linux runner 公布的 SSD 容量为 14 GB。[上游下载说明](https://github.com/homeowmorphism/riemann-hypothesis-original/blob/dfb571ff830b527224f1af09b00c7cccfc3b7ab3/verification/CACHE.md) · [原始数据量](https://github.com/leanprover-community/riemann-hypothesis/blob/f28a764e76a18f68680446bf09682c24d1a8b5c4/verification/CACHE.md) · [GitHub runner 规格](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)

```sh
bash docs/verification-20261204/original-cache/rehash_original_main.sh . /path/to/original-cache-work
```

脚本检验本仓库的归档基线，检出固定版本的缓存维护仓，获取 Mathlib 与项目的编译结果，再执行 `lake --no-build --rehash build Main`。请以这条命令的实际退出码判断 Lake 是否接受整个 Main 构建。缓存下载中断后可对同一工作目录重跑。通过意味着 Lake 接受已发布文件与该缓存配置的匹配关系。独立验证证明需从源代码编译或另行核验其导出。这份缓存对应归档基线，PR #1 的候选修改需要单独验证。[缓存的生成与全量复验记录](https://github.com/leanprover-community/riemann-hypothesis/pull/7)
