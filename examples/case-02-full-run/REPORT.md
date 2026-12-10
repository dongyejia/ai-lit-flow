# 《音乐与中国古诗词》全真模拟 · 结果报告

- 日期：2026-12-10
- 线路：`free`（本轮用户指定；`line` 文件已写入）
- 工作目录：`notes/<题目>/`
- 与仓库关系：**未改动 `<仓库根目录>`**，所有产物落在本目录；`_raw/` 存可复现的检索 JSON 与脚本
- 一句话结论：五阶段都跑完，交接文件齐全；**阶段 5 的格式校验有一条不通过**——主族谱 suspect 85%，按规范该换种子，但换完 4 个种子后发现"有下游必高 suspect、低 suspect 必无下游"，这是规范本身的问题，不是这轮操作的问题。

## 逐阶段 done_when

| 阶段 | done_when | 判定 | 实际 |
|---|---|---|---|
| 1 找漏 | 说出具体机制 + 说明如何排除"没人做过" | **通过（置信度中）** | 缺口锁定为"配乐节奏—句读边界与诗词格律的匹配度 → 延迟记忆，受音乐训练年限调节"。OpenAlex 三轮共 62 组双过滤器检索；中文侧 `zh_harvest.py` 采到 1198 条。中文库未检索，已写进可靠性自评 |
| 2 建库 | 每篇能回答"它反对谁" | **通过** | 31 篇，1968–2026。28 条按 DOI 抓 OpenAlex 元数据，3 条中文题录。逐篇立场写入 `02-library-check.md`；Zotero 批量入库 11 条挂到 OA 全文、20 条失败 |
| 3 验证据 | 至少 1 篇直接反驳，或按合法出口登记 | **通过（走合法出口）** | 检 27 篇施引：Dong2022 18、Zhang2025 7、Liang2024 2，Ni2026/Zhang2026 各 0。6 条 `competing`、0 条 `contrasting`、6 条 `mentioning`。没有一篇直接检验"节奏—句读对齐" |
| 4 结构化 | 每列有内容，能指出空格 | **通过（但有发现）** | 31×19=589 格，脚本填 216 格，人工回填后 337 格非空。发现现有列里根本没有 `music_alignment`，阶段 1 的缺口在表上无格可对应 |
| 5 扩展 | 出现一篇原本不知道、读完觉得必须引的文献 | **done_when 通过；格式校验不通过** | 新发现 1999 年"The influence of musical distraction of varying complexity…"（同时测即时与 6 分钟延迟记忆 + 内外向交互）、2002 年普通话韵律边界声学、2025 数字阅读分心 meta。但 `05-family.json` 的 suspect=86/101=85%，超过 40% 阈值 |

## 真实执行过的检索与脚本

| 步骤 | 检索式 / 命令 | 结果 |
|---|---|---|
| OpenAlex 第 1 轮 | 20 组双过滤器，`title_and_abstract.search:"A",...:"B"` | `music×poetry`=19744、`background music×poetry`=28、`music×poetry memory`=3 |
| OpenAlex 第 2/3 轮 | 42 组机制词与反向词 | `music poetry×congruence`=0、`poetry×music rhythm alignment`=0；`poetry music×limitations`=16（逐条看题名全无关） |
| 中文题录 | `zh_harvest.py --mode keyword --keywords "古诗词,古典诗词,…,music" --years 1990-2026 --no-oa` | 1198 条（A 0 / B 116 / C 1082），126 条有 DOI；`zh.bib` + `zh.todo.csv` |
| 施引抓取 | OpenAlex `cited_by_api_url`，5 篇核心文献 | 27 篇施引，摘要全读 |
| Zotero | `zotero_ingest.py 02-library.bib --report zotero-report.csv --dry-run` → 真跑 | 预演 31 条；真跑 551 秒，attached 11 / failed 20 |
| 矩阵 | `build_matrix.py 02-library.bib --out 04-matrix.csv` | 216/589 格；人工回填到 337/589 |
| 族谱 | `expand.py <DOI> --depth 2 --per-node 8`，5 个种子 | 主种子上游 38 / 下游 63；5 个文件在 `_raw/family_*.json` |
| 校验 | `_raw/validate.py` | 16 项 PASS，1 项 FAIL（suspect 85%） |

## 本轮暴露的规范问题

1. **阶段 5 的 suspect 阈值在当前领域无解。** 换 5 个种子后：Dong2022 上/下游 suspect 89%/83%，Zhang2025 66%/100%，Liang2024 78%/100%；而 Ni2026、Zhang2026 的 suspect 只有 25%/26%，但下游为 0。建议把规则改成"分列阈值 + 允许下游为 0 时用旁支替代"，或明确"高 suspect 时按非 suspect 子图判定 done_when，保留全量节点"。
2. **阶段 4 的列设计不能承载阶段 1 的缺口。** 矩阵 19 列里没有"音乐—诗词结构对齐"列；按 `prompts/4-matrix.md` 的判定应加列并回流阶段 1。这是本轮最有价值的发现。
3. **中文关键词模式的噪声太高。** 1198 条里 1082 条是 C 级，且出现"诗乐氏洗手法"这类同名误命中。建议 `zh_harvest.py` 的 keyword 模式支持"双词表同时命中"（诗/词类 × 音乐/吟诵类），否则中文侧只能当线索不能当库。
4. **阶段 3 的合法出口太宽松。** 只要写一行 footer 就算通过，容易把"没找到"当成"验过了"。建议要求同时留存逐篇判定表（本轮已在 `03-evidence-note.md` 写了，但 handoff 没要求）。
5. **自动化耗时与说明不符。** `flow.yml` 写每篇 30–60 秒，本轮 31 篇共 551 秒（约 18 秒/篇）；但带 Unpaywall 的 `zh_harvest.py` 跑 7 分 31 秒仍未结束，只能杀掉改 `--no-oa`。建议把 OA 查询改成可选后处理，不要卡住主流程。

## 遗留事项

- Zotero 里这 31 条是**实际写入**的（含 11 条 OA 全文）；20 条 `failed` 多为付费墙，需带机构登录态用浏览器 Connector 手动补。报告见 `zotero-report.csv`。
- 中文库（CNKI/万方/维普）本轮**未检索**；`zh.bib` 只覆盖被 OpenAlex/Crossref 收录的中文题录，不能替代中文库。
- 全程只读摘要/题录，没有读任何全文。所有 `stance` 与矩阵分析列都是摘要级低置信。
- 阶段 3 只验了一个论断；若要更硬，需把 27 篇施引中的 6 条 `mentioning` 读完全文，或换付费线 Scite。
- 若要清掉 Zotero 中的测试条目，需要你确认后再逐条处理；我没有自动删除。

## 文件清单

交接文件：`line`、`01-gap.md`、`02-library.bib`、`03-citations.csv`、`04-matrix.csv`、`05-family.json`。
过程记录：`02-library-check.md`、`03-evidence-note.md`、`04-matrix-notes.md`、`05-family.md`、`zh.bib`、`zh.todo.csv`、`zotero-report.csv`、`REPORT.md`。
可复现脚本与原始检索：`_raw/`（3 轮 OpenAlex 结果、2 批元数据、施引列表、5 个族谱、建库/回填/校验脚本）。
