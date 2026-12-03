# 紧凑版五项定理的独立导出核验

2026-12-03，以固定提交的 Rust 检查器 con-ron 在本机运行 `--compare`。它接受了紧凑版解答导出的 **204,583** 项声明与题面导出的 **52,173** 项声明，逐名确认五个题面目标均由解答证明，退出码为 **0**。本次检查使用 MIT 发布的两个导出文件。源码到导出的对应关系还用到了 MIT 的独立构建与双机导出比对记录。本机未重新由 Lean 源码生成导出。原始输出及各层证据分别见 [运行日志](con-ron-compare.log) 和 [机器可读记录](evidence.json)。

## 本机核对了哪些输入

* 从 [上游固定提交](https://github.com/lsernau/grh-lean/tree/72fead102f663d5c7a407964a13dc0cf9d977207/grh-compact) 另行下载源快照，将 `grh-compact/src/` 与本仓 `project/lean/compact/src/` 的路径及文件正文逐字节比较。**794/794** 份 Lean 生产源码一致，共 7,420,187 字节、112,827 行。还核对了本仓逐个 Git blob 的对象标识，以及 MIT 为同一固定提交公布的逐文件 [SHA-256 清单](https://math.mit.edu/~drew/shortgrh/source-files.sha256)。
* 题面 `Challenge.lean`、`comparator.json`、`lean-toolchain`、`lakefile.toml`、`lake-manifest.json` 和 `scripts/PrintAxioms.lean` 也逐字节一致。源快照检查对应本仓 `449dd081afbfa4b69776a8616c1f842c48f663b8`，生产源码 Git 树为 `b834f80c6399db99d54ce171ba541c4a95a4f90f`。
* 压缩包与解压后的 NDJSON 分别比对 MIT 的 [压缩文件清单](https://math.mit.edu/~drew/shortgrh/SHA256SUMS) 和 [导出文件清单](https://math.mit.edu/~drew/shortgrh/exports.sha256)。解答解压后为 5,172,274,528 字节，题面为 354,827,875 字节。四个完整摘要已收入 JSON。

| 题面中的名称 | 本机 con-ron 的结论 |
| --- | --- |
| `riemannHypothesis` | 解答证成 |
| `riemannZeta_eq_zero_re` | 解答证成 |
| `LFunction_ne_zero_of_half_lt_re` | 解答证成 |
| `LFunction_eq_zero_re` | 解答证成 |
| `LFunction_eq_zero_re_of_isPrimitive` | 解答证成 |


复核生产源码可在本仓根目录执行下列命令。退出码为零表示两份目录内容相同。

```sh
work=$(mktemp -d)
git clone --quiet https://github.com/lsernau/grh-lean.git "$work/upstream"
git -C "$work/upstream" checkout --quiet --detach 72fead102f663d5c7a407964a13dc0cf9d977207
diff -r project/lean/compact/src "$work/upstream/grh-compact/src"
```

## 如何重复独立导出检查

在已装 Rust、Git、curl 与 zstd 的 Linux 环境运行。先在空目录中按固定提交构建检查器，再下载导出文件。两份解压结果合计约 5.53 GB；本次使用 4 个检查线程。

```sh
git clone https://github.com/leanprover/con-ron.git
git -C con-ron checkout --detach 3f22699b8fd370f97fa9a784f7df7c5decf8e100
cargo build --manifest-path con-ron/Cargo.toml --locked --release -p con-ron
curl -fLO https://math.mit.edu/~drew/shortgrh/compact-solution.ndjson.zst
curl -fLO https://math.mit.edu/~drew/shortgrh/challenge.ndjson.zst
sha256sum -c <<'SUMS'
d558294b0c2c659b76118cc8af8aa24c42464a22e1c0180440fa46997a4518c3  compact-solution.ndjson.zst
ddc9f046c1f4f60954fad7e903075016488385fdccd3f571495a6250b7a15a05  challenge.ndjson.zst
SUMS
zstd -d compact-solution.ndjson.zst
zstd -d challenge.ndjson.zst
sha256sum -c <<'SUMS'
ab7b4223b9bd748a1aa68bdb63afb6d6264121fc834aadba7ba3d3796c32115b  compact-solution.ndjson
20eb99a04b40f6afe1b44931e7ee82b15208542517dc588ace9634acffc41694  challenge.ndjson
SUMS
con-ron/target/release/con-ron --jobs=4 --compare challenge.ndjson compact-solution.ndjson
```

## 外部验证的范围

MIT 的[短版验证页](https://math.mit.edu/~drew/shortgrh/)记录，机器 A、B 分别运行 Lean 4.35.0 的 `lake comparator --paranoid`，紧凑版均通过，两个解答导出逐字节一致。本次下载并核对了[机器 A 日志](https://math.mit.edu/~drew/shortgrh/compact-lake-comparator-paranoid-local.log)和[机器 B 日志](https://math.mit.edu/~drew/shortgrh/compact-lake-comparator-paranoid-remote.log)的哈希、最终接受行及退出码。另核对其独立检查器 con-leche、con-ron 的五定理比对日志、794 个模块的回放结果，以及五项声明的三公理日志。两种独立检查器有共同算法渊源，con-ron 是 con-leche 的 Rust 实现。

MIT 的[原始大工程验证页](https://math.mit.edu/~drew/grh/)另行记录了 Lean 4.33.1 原工程 175,187 个模块的编译与回放，以及在隔离环境重编后生成的 61,570,595,788 字节解答导出与公布版本逐字节一致。重编后有 175,186 个模块的编译产物逐字节相同，另一个模块的编译产物存在非确定性。旧版 Comparator v4.33.0 的运行复用了既有构建；另一次 Lean 4.36.0 的比较使用规范题面导出，两个已发布运行均通过。这些原始大工程的结果属于外部实测记录；本次本地检查处理的是紧凑版五项定理的正式导出。数学同行评议和自然语言手稿的逐步论证仍属另一个核查范围。
