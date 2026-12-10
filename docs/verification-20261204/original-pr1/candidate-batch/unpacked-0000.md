# PR #1 批次 0000 的归档解包复核

固定 Actions 运行 47259444113 的附件含 8 组 Lake 检查点。用 Lean 4.33.1 Linux 发布包所附的 leantar 0.1.20，在空目录分别解开全部 256 个模块。256 个 .olean 共 45,715,784 字节，256 个 .ilean 共 2,450,905 字节，256 个 C 文件共 449,787 字节。逐文件读回后，所有长度和 SHA-256 均与同组 products.json 相同。[运行收据](receipt-0000.json)

| 恢复后的 trace 项 | 256 个模块的实测结果 |
| --- | --- |
| `depHash` | 每个值都等于原收据中的依赖键。Lake 打包时传入 `-s`，恢复时通过 JSON 输入给 leantar 传回该键。 |
| `outputs` | 每个模块的整个 JSON 对象都等于收据中的 `trace_outputs`，包括产物标识和模块标志。 |
| `schemaVersion` | 全部为 `2025-09-10`。 |
| `log` | 196 个模块含此字段，共 775 条 warning 和 2 条 info。其余 60 个模块省略此字段。 |
| `inputs`、`synthetic` | 全部恢复文件均省略这两个字段。 |
| 整份 trace 的 SHA-256 | 256 份均与收据记录的 `original_trace_sha256` 不同。附件只有原编译 trace 的摘要，因此原 trace 的逐字节差异位置和原日志明细无法从本附件确认。 |

每个模块的原编译摘要、实测恢复摘要、恢复字段及各日志级别的条数都可从逐模块记录检索。记录按检查点和模块名排序。[逐模块记录](traces-0000.jsonl.gz) · [固定版 Lake 的归档与恢复实现](https://github.com/leanprover/lean4/blob/819816b2e0a3bf405af45ae5c7af2491d8f5bee6/src/lake/Lake/Build/Module.lean#L897)

## 复现

把本工具与 `verify_artifact.py` 放在同一目录。先对 Lean 4.33.1 官方发布包核对 SHA-256，再抽出其中的 `leantar`。下面两条命令使用发布包文件所在目录为工作目录。

```sh
echo '890afd185370f85666025b883914ab4f4b339136f8c96167b69cfb62aecaf235  lean-4.33.1-linux.tar.zst' | sha256sum -c -
tar --zstd -xf lean-4.33.1-linux.tar.zst lean-4.33.1-linux/bin/leantar
```

运行以下命令，指定从 GitHub Actions 独立取得的附件摘要。批次 0001 使用对应的附件、摘要及冻结清单 `batch-0001.json`。默认验收完整批次。按断点续跑的附件需显式传入 `--resume-at` 对应偏移量。

```sh
python3 verify_unpacked.py --artifact batch-0000.zip \
  --sha256 f5d58676b8c247b336c0c69b969afe865425e03835938b8611d03ab8ef838e70 \
  --manifest batch.json --leantar lean-4.33.1-linux/bin/leantar \
  --traces traces-0000.jsonl.gz
```

另外做了两次故障注入。分别改动一项声称的 .olean SHA-256 及一项 trace 中的 .ilean 输出标识，重新计算产品表和附件摘要。这两个样本均通过 ZIP 元数据验收，在原生解包后的字节或字段比对中被拒绝。
