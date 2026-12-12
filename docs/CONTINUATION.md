# 接续说明

更新时间为 2026-12-12。仓库为 `liyiliuxingyu/riemann-lean-archive`。优先从[完整性说明](COMPLETENESS.md)、[紧凑工程](../project/lean/compact/README.md)及[中文代码导航](LEAN_COMPACT_GUIDE.md)开始。

## 已完成与实际通过

- 上游 `lsernau/grh-lean@72fead102f663d5c7a407964a13dc0cf9d977207` 的紧凑工程已按原字节引入：794 个生产模块、7,420,187 字节、112,827 个物理行。
- 本仓库完整 CI `45758680116` 已成功，实际被测源码提交为 `c01eb3d7b21c4884b6c31b492f85635d4cd0669c`。13 个阶段、完整 Main 构建、五个实际类型与公理检查均通过；原始报告及日志已经保存在普通 Git 文件中。
- 原始 175,190 个源码/配置、57 卷注释的 3,380 个 TXT、60 个 Release 备份、270 个 ZIP 成员的布局去向及较早展开文件已重新做目录/元数据核对，未发现缺失。
- 增加交付文件哈希、保留档案的 Git 对象及已验证证明输入的联合检查；根目录 NDJSON 清单的陈旧 `pending` 已修正。
- 原始归档、历史失败记录与当时的验证边界继续保留，不能用本次紧凑版成功覆盖它们。

- [中文字幕科普视频](outreach/holtz-rh/holtz-rh-zh.mp4)已交付，片长 1 分 46 秒，1280 × 720，H.264，无配音。[渲染源](outreach/holtz-rh/render.py)含完整字幕，成片已逐帧解码校验。

- 337 页英文修订稿已全译成 398 页中文 PDF，涵盖第 1–11 节、六个附录及 42 条参考文献。[译本和源码](natural-language/README.md)
- con-ron 已在本地核验 MIT 公布的紧凑版导出并接受全部五个题面目标。794 份本仓生产源码与上游固定快照逐字节一致。[核验记录](verification-20261203/README.md)

- 2026-12-04 已核对原始 PR 的全部变更导入头，对照三条零点证明路线，并提供无需 Git 的两套译本阅读包。[核算、下载与运行记录](verification-20261204/README.md)

- 12 月 10 日已取回两份原始工程全树复验日志和候选第 0000 批的八个原生检查点，实测核对文件及源码编译、冷恢复事件；紧凑 Comparator 第一次运行的原始日志和超时位置已经归档。[汇总及直接入口](verification-20261210/README.md)

- 紧凑版[拆分复验](compact-comparator/run-48546471916/README.md)已成功。固定源码生成的 Challenge 为 354,827,875 字节，Main 为 5,172,274,528 字节。七次内核检查和 Comparator 均接受。2026-12-12 补查了上传端、下载端与 GitHub 三处 ZIP 摘要，三者相同。另从 MIT 重新取得两份公开副本，解压后的长度与 SHA-256 均匹配本仓导出。

- [PR #1 分批实编与冷恢复](verification-20261204/original-pr1/candidate-batch/README.md)完成第 0000–0012 批，累计 3,410 个不同模块。独立重解包检查了 11,337 份产物，对照公开基线比较了 18,313 条声明的类型及导出公理等记录。[汇总收据](verification-20261204/original-pr1/candidate-batch/series.json)

- [手稿 §11.17 至 §3.2 的条件估计](verification-20261212/paper/volume.md)和两步代数推导的 Lean 核验已完成。手稿、原始与紧凑工程的证明源码均未改动。

## 尚未完成或尚未验证

1. 原始 Lean 4.33.1 基线的 175,187 个项目模块已[通过全树缓存复验](verification-20261204/original-compressed/evidence/README.md)。此外，使用原始归档的两棵精确源码树及同一批已有产物复验，基线全部 183,893 项作业为最新，候选返回 3，4,436 个目标明确报告过期。[两端 Lake 日志及范围](verification-20261204/exact-trees/evidence/README.md)。其中 1,570 项已在[候选批次](verification-20261204/original-pr1/candidate-batch/README.md)中实编和恢复，另外两项已在十模块切片中验证。原日志中仍有 2,864 个目标不在这些检查点内。另在两个独立空项目缓存中实编了两端相同的 [7 个仅导入 Lean 自带库的模块](verification-20261210/original-core/README.md)，21 对输出一致。原始基线从空项目缓存的全树重编及候选全树验收仍待完成。
2. 手稿的全稿独立逐条审阅和同行评议仍待完成。
3. 31 页中文导读保留归档原貌。短稿中省略的五组论证已经[对照全译本](natural-language/READING_CROSSWALK.md)，已[核对原始形式化、紧凑形式化与英文手稿从素数幂余项到五个定理的不同路线](verification-20261204/README.md)，已[补出旧稿漏列的 `LinkN` 输入及逐单位误差括号](verification-20261210/paper/GUIDE-LINKN.md)。手稿的三个新增局部核算涉及分歧列、共同限制点和 CM theta 整性，具体采用的上游前提见[审阅目录](verification-20261210/README.md)。
4. 本次没有重新下载和散列全部 168.55 GB 注释正文；本轮远端元数据核对与既有字节检查通过固定 Git 对象关联。

[草稿 PR #1](https://github.com/liyiliuxingyu/riemann-lean-archive/pull/1) 修改原始 Lean 4.33.1 归档，在该分支中去除重复导入并重构四项局部证明。所公开的独立测试覆盖这四项证明。整棵源码树在该分支的集成构建还待验证，当前紧凑版 CI 和五项目标重放都对应另一套源码。 12 月 3 日又比对了基线与草稿分支实际变化的 19,902 条源码路径、五份证明重构文件改动前后的九个 Git 对象，并重跑导入检查的两项回归测试。见[独立复查记录](verification-20261203/original-pr1.json)。

若要复核原工程，入口是其固定工具链下的 `lake build Main`。MIT 公布的原工程解答导出为 61,570,595,788 字节，本次本地环境的总磁盘容量为 20 GiB。紧凑版可以在独立工作副本上按[两阶段工作流](../.github/workflows/compact-comparator.yml)生成并保存两份导出，再从导出执行核验。已通过的检查及其输入范围见[Comparator 收据](compact-comparator/run-48546471916/README.md)。

[公开原始构建缓存](verification-20261204/original-cache/README.md)与本仓基线 175,187 个源模块逐一对应。完整缓存展开需要大容量存储。本轮已实编精简草稿三个修改模块的两个版本及新增 GammaFactor；101 个既有声明的完整类型和宇宙参数逐一相同。另以 Lean 内核重放了 CritLine 的局部证明项，具体覆盖及未覆盖部分见[原始 PR 核验](verification-20261204/original-pr1/README.md)。三份已公布的编译清单有[逐模块比较记录](verification-20261204/original-manifests/README.md)。

第四个原始修改模块 CritLine 已在[基线与候选的完整源文件上重新编译](verification-20261204/original-pr1/critline/README.md)，冻结其余依赖，单独编译候选的新增模块。候选全工程 `Main` 有 175,188 个项目模块，其中 113,853 个自身或传递导入包含源码修改；全树重编仍待执行。[范围计算](verification-20261204/original-pr1/full-scope/README.md)

## 按用途下载

两份译本合计 40 个工作文件，首页的[论文直接下载与稀疏检出方法](../README.md)已用全新工作副本测试。该办法缓解了[整库下载过大的反馈](https://github.com/liyiliuxingyu/riemann-lean-archive/issues/5)。不需要 Git 时可下载[阅读包脚本](download_reader.py)，在本地打包两份 PDF、TeX 和许可。迁移已有归档或改写 Git 历史仍需仓库所有者另行决定。

## 只取完整性核验所需的小文件

以下是 Bash / Git Bash 命令，使用部分克隆与稀疏检出。大型归档的 Git 树可核验，正文按需要另取。

```bash
git clone --filter=blob:none --no-checkout --depth 1 --branch main https://github.com/liyiliuxingyu/riemann-lean-archive.git
cd riemann-lean-archive
git sparse-checkout set --no-cone --stdin <<'EOF'
/README.md
/THIRD_PARTY_NOTICES.md
/.gitattributes
/.gitignore
/*public.json
/.github/workflows/
/project/lean/compact/
/docs/
/audits/lean_compact_20261126/
/audits/repository_completeness_20261126/
/tools/verify_compact_delivery.py
EOF
git read-tree -mu HEAD
python3 tools/verify_compact_delivery.py
```

不要对尚未取回的大归档使用会逐个读取 blob 的体积统计命令；需要路径清单时可使用不带 `-l` 的 `git ls-tree`。查看中文 PDF/TeX 或某一注释卷时，再显式增加对应稀疏路径。

## 下一步起点

- **全译本的数学审阅。** 已从 §11.17 追至 §3.2 并核对条件性代数推导。接下来从 §11.13 单次行列式中的投影估计及 §11.15 整链标量的高度估计入手，核对同一扭曲的适用条件。[此次推导与未核前提](verification-20261212/paper/volume.md)

- **继续精简 Lean：**从 `src/Main.lean` 的五个出口及 `src/New/Main.lean` 开始，按中文导航追溯共享输入。全部 794 个模块在导入闭包内，不能仅凭文件名或文本搜索没有引用就删除。一次修改一处，保留命题和假设，随后重建受影响模块并完成最终接口/公理验收。
- **复查紧凑版。** 在根目录运行 `python3 docs/compact-comparator/verify_evidence.py`。它读取已保存的两个 ZIP、传输日志与内核接受行。原始导出附件过期后可按[公开副本恢复步骤](compact-comparator/run-48546471916/README.md)取回同摘要的核验输入。固定输入未变时无需重新编译。
- **原始 PR #1 分批续编。** 首轮小闭包清单已到末尾。以[初次过期目标差集](verification-20261204/original-pr1/candidate-batch/stale-frontier.json)为起点，按[复算命令](verification-20261204/original-pr1/candidate-batch/README.md)生成独立的新清单 `stale-disjoint-v1`，从其自身偏移 0 开始。首组 128 个修改目标、270 个未改前置已完成两端 Git 对象和删除行核对。下一步是将这份新清单以独立批号接入构建与验收脚本，再实编、冷恢复并逐声明比对。不要续用旧清单偏移或把新的首组当作旧批次 0000。完整 `Main` 仍待验收。
- **31 页中文导读。** 从[五组问题的对照](natural-language/READING_CROSSWALK.md)进入相应纸面推导及旧 Lean 文件，逐项核查旧稿所用参数和量词。
- **变更后的交付：**更新相应文件清单；证明输入有变化时必须先完成新全量验收并保存证据，不能只刷新哈希把旧成功记录用于新证明。

`project/README_接续说明.txt`、`project/接续状态.json` 及 `project/SHA256SUMS.txt` 属于原工程 ZIP 的历史交付布局。当前仓库应联合使用本文件、交付清单和本轮审计记录，不要把旧 ZIP 成员总数或初始分类误读为当前仓库状态。
