# 手动验证候选十模块切片

在公开仓库默认分支的 Actions 中选择 **Rebuild and restore the ten-module PR 1 candidate slice**，再点 **Run workflow**。工作流使用 GitHub 提供的标准 Ubuntu 24.04 x64 runner，权限为只读。此专用复验可手动启动。批次工作流复用同一套外部依赖安装步骤。

`prepare.py` 从固定候选提交 `550ee3100e5b5460da2d373a80a5fffe2c2377f2` 下载十个项目模块，核对每个文件的 Git blob SHA-1。它另行下载并核验基线的九个既有源码文件，只保留候选的十个文件用于切片。它同时读取候选和基线 `b32465bf0a42b702d7834fbb5f983fe413fa5aa6` 的 `lakefile.toml`、`lean-toolchain`、`lake-manifest.json`，核对三者在两个版本上逐个相同，再按锁文件逐一检出九个外部依赖并验证 HEAD。两端的提交和文件对象、Lean 官方 Linux 发布包的 SHA-256、依赖修订及随包种子均见 [slice-inputs.json](slice-inputs.json)。

驱动安装固定的 Lean 4.33.1，核验编译器提交，向 Mathlib 官方 master 缓存请求完整 `Mathlib` 导入树，然后先运行 `lake --no-build --rehash build +Mathlib`。该前置检查成功后，才把这套项目与依赖环境、随包 `seed/`、全新的工作目录和输出路径一并交给 `slice.py`。

工件名含 GitHub 运行编号和尝试次数。解压后可在 `setup.log`、`mathlib-cache.log`、`mathlib-rehash.log` 中查看前置检查，在 `output/` 中取得切片产生的全部记录和缓存文件。作业失败时也上传已有日志；重放或引用成功结果时应核对作业结论及 `output/receipt.json`。十模块输出只覆盖本切片，候选全树的其余模块另行验证。
