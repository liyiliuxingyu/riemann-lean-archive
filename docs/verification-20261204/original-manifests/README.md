# 原版 Lean 的三份编译清单核对

2026 年 12 月 4 日重新下载了 JackMcCarthy 的 Hugging Face 固定版清单和 Andrew Sutherland 在 MIT 网站发布的两份原版清单。三份清单列出的项目模块集合完全相同，共 **175,187** 个。Hugging Face 的每个模块在两份 MIT 清单中都有同名条目，但相应的 SHA-256 全部不同。MIT 原始构建与 MIT 沙箱构建之间只有一个条目不同。[Hugging Face 固定版说明](https://huggingface.co/datasets/JackMcCarthy/riemann-hypothesis-build/blob/9036e64326acf4acfae159b96664e9708445c1d1/README.md) · [MIT 原版验证页面](https://math.mit.edu/~drew/grh/)

| 清单对 | 仅左方 | 仅右方 | 双方都有 | 同名且哈希相同 | 同名但哈希不同 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hugging Face 与 MIT 原始构建 | 0 | 0 | 175,187 | 0 | 175,187 |
| Hugging Face 与 MIT 沙箱构建 | 0 | 0 | 175,187 | 0 | 175,187 |
| MIT 原始构建与 MIT 沙箱构建 | 0 | 0 | 175,187 | 175,186 | 1 |

## 输入和比对口径

| 输入 | 清单字节数 | 清单自身的 SHA-256 |
| --- | ---: | --- |
| [Hugging Face 固定版](https://huggingface.co/datasets/JackMcCarthy/riemann-hypothesis-build/resolve/9036e64326acf4acfae159b96664e9708445c1d1/olean-manifest.sha256) | 64,388,496 | `fb3609ad73a17102e6e3e2346c5358a9c0957bcf5945442a7e5ffaa00c441ff5` |
| [MIT 原始构建](https://math.mit.edu/~drew/grh/project-oleans.sha256) | 28,865,695 | `375cbee2fc3fc0f5088ef2e6dc9a5ac5530924310dc62422ec65aac9dc4c1d25` |
| [MIT 沙箱构建](https://math.mit.edu/~drew/grh/sandbox-project-oleans.sha256) | 28,865,695 | `51319e37e06fd80dc16cdbe3380e13967603cc36d529389f835ca48076c24859` |

Hugging Face 固定提交为 `9036e64326acf4acfae159b96664e9708445c1d1`。下载清单的大小和 SHA-256 与其 [Git LFS 指针](https://huggingface.co/datasets/JackMcCarthy/riemann-hypothesis-build/raw/9036e64326acf4acfae159b96664e9708445c1d1/olean-manifest.sha256) 一致。MIT 原始清单的 SHA-256 同时见于发布页面，沙箱清单的整体 SHA-256 是本次下载后计算的指纹。

清单内的模块路径，Hugging Face 去掉固定前缀 `.lake/build/lib/lean/`，MIT 去掉 `./`。随后以含目录和 `.olean` 后缀的完整相对路径为键，保留大小写和文件名。Hugging Face 另有 175,187 个 `.ilean` 条目，与其 `.olean` 的模块名逐一对应。两份 MIT 清单只列 `.olean`。三份清单均无重复路径。将共同模块路径按字典序排序，以 UTF-8 编码，每个路径后加一个 LF，所得 SHA-256 为 `5ba79df21a07f9333420e12cb4fc56f2d908246e586e30eb68f8846b4c2ff08d`。另用逐行提取后对齐的方式复算了三对相同条目数，并同时核对了每行三个路径均相同。[逐对计数及路径指纹](result.json)

## 两个可定位的条目

MIT 两份清单间的唯一例外是 `Formalism/LocalToGlobal/SiegelLatticeTheory/CokernelGLCounts/RankPointCounts/LocModel.olean`。三份清单中此模块的哈希两两不同。`Main.olean` 列作另一检查点。

| 模块 | Hugging Face | MIT 原始构建 | MIT 沙箱构建 |
| --- | --- | --- | --- |
| `LocModel.olean`（上列完整路径） | `5d7c2c3f78c0b1110a4445e1e461427e7f3b3b34d45593a2e243f8f4eb5fd190` | `b55278e22939409c55d8085f8b9d26431b3bef5132a5b07166ec8fd4c4092ae4` | `612ca2f7fae47c832214d298427ec1fcdf7f35861402f7b9de200042801afda7` |
| `Main.olean` | `ce9a2006adda570c7404866ff3ceb4a7341c6c5d8ae7b56b6d8600b4c312d1ab` | `9146dfb4148e24d2252e04c50742f3e49dd126dfcc5006d10bf5f873ddf796ad` | `9146dfb4148e24d2252e04c50742f3e49dd126dfcc5006d10bf5f873ddf796ad` |

**构建条件及解释的来源。** Hugging Face 的作者记载使用 Lean v4.33.1、官方 Mathlib 缓存，并在 bubblewrap 沙箱内按导入顺序直接运行 `lean`。Sutherland 记载 MIT 原始构建直接运行 `lean`，另一次用同一源码目录 `/home/ubuntu/grh/src/lean` 在隔离环境中运行 `lake build Main`。关于唯一的 MIT 差异，他报告在相同输入下重复编译六次得到两种文件（分别四次、两次），两个文件相差 38 字节，涉及并行生成等式引理 `BBtop.eq_1` 时采用的一个绑定变量名。以 `-j1` 单线程编译该模块时，六次所得相同。该页还报告两次 MIT 构建的定理导出逐字节一致。这些是发布方的重编译和导出记录。[Hugging Face 构建说明](https://huggingface.co/datasets/JackMcCarthy/riemann-hypothesis-build/blob/9036e64326acf4acfae159b96664e9708445c1d1/README.md) · [MIT 的非确定性说明及实验链接](https://math.mit.edu/~drew/grh/#manifest-path)

**跨发布方的差异原因仍未确定。** Sutherland 报告 MIT 的 98,219 个文件记录了绝对源码路径，另有 76,968 个不含该路径，后者包括 `Main.olean`。本次比较中，Hugging Face 与 MIT 连 `Main.olean` 的哈希也不同，仅凭该页对路径的说明或对 `LocModel.olean` 的单点实验，均不能解释全部跨发布方差异。[MIT 路径统计](https://math.mit.edu/~drew/grh/#manifest-path)

## 复现

在本目录用 Python 3.9 或更新版本运行。脚本只下载清单，总量 122,119,886 字节。它校验三份输入的大小与 SHA-256，按模块名对齐后生成摘要。默认用系统临时目录，可用 `TMPDIR=/tmp` 指定位置。

```sh
python3 compare_manifests.py --input-dir /tmp/grh-original-manifests > /tmp/grh-original-result.json
cmp result.json /tmp/grh-original-result.json
```

要导出所有差异路径及三方对应哈希，可复用已下载文件。TSV 中会有表头及 175,187 行数据。

```sh
python3 compare_manifests.py --offline --input-dir /tmp/grh-original-manifests \
  --differences-tsv /tmp/grh-original-differences.tsv > /tmp/grh-original-result.json
```

本次直接验证的是三份清单文件的指纹、路径集合和所列哈希之间的关系。模块文件的真实字节与各自清单是否相符，需要取得对应编译产物后重新散列。编译成功、导出等价及内核接受则各需相应的构建和验证证据。
