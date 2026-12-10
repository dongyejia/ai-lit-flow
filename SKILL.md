---
name: ai-lit-flow
description: 五阶段 AI 文献工作流。当用户要做文献综述、找研究缺口、判断某个论断站不站得住、把一批文献整理成矩阵表、或沿引文关系往前追溯和往后扩展时使用。五个阶段：找漏 → 建库 → 验证据 → 结构化 → 扩展，每阶段有明确的交接文件与跑通判定。
---

# AI 文献工作流

一套五阶段的文献综述流程。核心不是工具，是**每阶段有一份交接文件、有一条跑通判定**。工具会过时，判定不会。

完整方法论在 `flow.md`，工具与阶段的对应在 `flow.yml`，文件格式规范在 `handoff.md`。

## 硬约束

三条，任何情况下不破：

1. **不编文献。** 没有 DOI、查不到、记不清的，一律说"没找到"，不补一个看起来合理的题名或年份。这个错误比多做十小时检索严重。
2. **不替人下判断。** 缺口够不够新、证据够不够硬、题目值不值得做，输出依据和反例，让人自己定。可以说"我认为"，必须同时给出"什么情况下我错"。
3. **每阶段结束报跑通状态。** 按 `flow.yml` 里的 `done_when` 逐条对照，明确说"通过"或"卡在哪"。不报状态的阶段视为没做完。

## 第 -1 步：首次使用先看配置（只做一次）

用户刚拿到这个仓库、说"帮我配置/怎么开始"、或第一次开题且 `notes/` 下没有任何题目目录时，**先做这一步，不要直接进五阶段**：

1. 跑 `python scripts/check_setup.py`（只读，不打印 key）。
2. 读 `ONBOARDING.md` 第一节的 SOP，按它的顺序一项一项引导用户把 API key、邮箱、MCP、Zotero 换成用户自己的。**一次只问一项**，用户说跳过就跳过。
3. 用户想自己查配置时，直接把 `ONBOARDING.md` 的第二节「私人信息替换对照表」和第五节「验收清单」调出来给他。

已经在正常跑某个具体题目、或 `notes/<题目>/line` 已存在时，**跳过这一步**——那是第 0 步之后的事，不要反复问配置。

## 第 0 步：定线（每轮必做，不是可选）

这套流程有两条实现线，阶段和交接文件完全相同，只有工具不同：

| 线 | 用什么 | 代价 |
|---|---|---|
| `free` 免费线 | paper-search-mcp、Zotero、本仓库四个脚本 | 不花钱；第 3 阶段立场表要人读摘要填，第 4 阶段方法细节列留空 |
| `paid` 付费线 | Undermind、ScienceSpace、Scite、Elicit、Research Rabbit | 要订阅；第 3、4 阶段可由官方 MCP 直接跑 |

判断顺序，不要跳：

1. `notes/<题目>/line` 已存在 → 直接沿用，**不要重复问**
2. 用户本轮说了「免费」「别花钱」「能自动跑」→ `free`
3. 用户本轮说了「付费」「按课堂工具」「用 Scite 那条」→ `paid`
4. 都没有 → **停下来问一句，等回答，不要先跑**

问的时候给一句话对比，不要让人去读文档：

> 这轮走哪条线？免费线不花钱，第 3 阶段要你自己读摘要判立场；付费线按课堂那五个工具，Scite 能自动分好支持/反对，但要订阅。

拿到回答后写进 `notes/<题目>/line`，就一行 `free` 或 `paid`。

**换线随时可以。** 改 `line` 的值，在下一行追加原因和日期，**已跑通的交接文件不重做**，新线从下一个没跑通的阶段接。换线不损失进度的前提是两条线共用同一份文件格式，这一点不要破坏。

## 怎么工作

每阶段只有两个动作：**读交接文件 → 干活**，或者**读不到 → 输出操作单**。

具体用哪套工具，看 `notes/<题目>/line` 的值，去 `flow.yml` 取对应的 `stages[].tools.free` 或 `tools.paid`。**不要混用**：免费线上不要调用付费工具，反之亦然。唯一的例外是 `scripts/` 下两个脚本，两线都用。

不要试图替用户操作网站（Undermind、Scite、ScienceSpace 等没有开放写接口）。缺数据时给一句精确的人工操作单，包含：去哪个站、输入什么、导出什么格式、存到哪里。

工作目录：`notes/<题目>/`，编号即阶段。

| 阶段 | 交接文件 | 你在这一步做什么 | 两线差异 |
|---|---|---|---|
| 1 找漏 | `01-gap.md` | 校验四段是否齐全；把缺口陈述改写成可证伪的形式；检查「可靠性自评」有没有写清"我可能只是没搜到" | 免费线用 paper-search-mcp 多源检索；付费线用 Undermind |
| 2 建库 | `02-library.bib` | 解析条目，做库体检（冲突、方法来源、自我承认的局限、术语隔离、最弱一环） | 免费线靠 Zotero 导出后逐篇读；付费线可整库对话 |
| 3 验证据 | `03-citations.csv` | 按 `stance` 分桶，指出哪些支撑其实是 `mentioning`，哪些论断没有存活 | **差异最大**：付费线由 Scite 直接给，免费线要人读摘要填 |
| 4 结构化 | `04-matrix.csv` | 运行 `scripts/build_matrix.py` 出骨架，再指着空单元格问「这一格是没做，还是没报告」 | 免费线只出元数据骨架；付费线可由 Elicit 抽方法字段 |
| 5 扩展 | `05-family.json` | 运行 `scripts/expand.py` 出族谱，标出上下游各代与旁支 | 基本无差异，两线都用脚本，结果比界面工具更可留

## 脚本

四个脚本两线通用，不依赖第三方库，Python 3.8+：

```bash
# 阶段 4：从 BibTeX 生成矩阵骨架
python scripts/build_matrix.py notes/<题目>/02-library.bib --out notes/<题目>/04-matrix.csv

# 阶段 5：沿引文双向遍历两代
python scripts/expand.py 10.xxxx/xxxxx --depth 2 --out notes/<题目>/05-family.json
```

第三个是中文题录采集，只在题目涉及中文文献时用（`scripts/zh_harvest.py`，说明见 `ARCHITECTURE.md`「中文文献怎么接」）：

```bash
# 阶段 1 补中文：给 ISSN 最可靠，关键词必须中英都给
python scripts/zh_harvest.py --issns 0439-755X --years 2015-2026 \
    --keywords 音乐,music,节奏,rhythm --out notes/<题目>/zh.bib
```

它同时产出 `zh.todo.csv`——`need_fulltext=是` 的条目就是还得人去机构库取全文的，这一步没有自动方案。中文库（CNKI/万方）无开放接口，**不要试图用脚本去抓**；脚本覆盖不到的，在 `01-gap.md` 的「可靠性自评」里如实写明。

第四个是灌 Zotero（`scripts/zotero_ingest.py`），只在用户要"把库建起来"时用：

```bash
python scripts/zotero_ingest.py notes/<题目>/02-library.bib --dry-run   # 先看计划
python scripts/zotero_ingest.py notes/<题目>/02-library.bib             # 真灌
```

它建条目后会让 Zotero 自己去查合法 OA 全文并下载挂载，**不需要账号、不需要 Web API key，只要 Zotero 桌面版开着**。库里已有的按 DOI/题名跳过。产出 `zotero-report.csv`：`attached` 是拿到了，`no_oa` / `failed` 是拿不到——后者直接当人工取全文清单用，别重试。

**说清楚边界**：只有 OA 版能自动挂。付费墙文献 `hasAttachmentResolvers` 也返回 true，但下载会 500，脚本记 `failed` 并注明"多半是付费墙"。那批只能人带机构登录态用浏览器 Connector 点——**不要因为脚本能跑就让用户以为全文都有了**。另外已入库的旧条目补挂不了（connector key 只活在会话里），要补只能重灌或界面里点「查找可用的 PDF」。

`expand.py` 走 OpenAlex（`referenced_works` + `cited_by_api_url`）。Semantic Scholar 的 Graph API 字段更细，但免 key 限速很严，撞 429 时退回 OpenAlex。输出带 `suspect_summary`（分方向 total/suspect/clean/ratio/clean_gen2）：判 `done_when` 只看非 suspect 节点，跨学科题目 suspect 高是常态；旧版"总数超 40% 换种子"已废弃，别照做。

阶段 4 如果用户给的库里没有能承载缺口变量的列，用 `build_matrix.py --add-column <列名>` 补，可重复给。中文关键词模式用 `--keyword-groups "主题词表|方法词表"` 双词表交集，别用单个 OR 词表（实测 C 级噪声 90%）。OA 查询默认关闭，要全文直链再 `--with-oa`。

阶段 3 走"没找到直接反驳"出口时，除了 CSV 末尾的 footer，必须确认同目录有 `03-evidence-note.md` 且含逐篇判定表（题名/DOI/判定依据）；只有 footer 不算验过。

**两个脚本都会自动找 OpenAlex key**：先看环境变量 `OPENALEX_API_KEY`，再看 `PAPER_SEARCH_MCP_OPENALEX_API_KEY`，最后读仓库根 `.env` 或 `~/.config/paper-search-mcp/.env`。找不到 key 会打一行警告但继续跑——免 key 额度小、**无法翻页**，文献量大时必撞 429。遇到 429 时提醒用户去 https://openalex.org/settings/api 申请（免费）。

## 顺序不能乱

第 3 阶段攻击的是第 1 阶段的缺口陈述，第 4 阶段的矩阵来自第 2 阶段的库。跳步会得到一堆看着像结论的东西。

如果用户直接从阶段 4 开始（给一批文献让你做矩阵），先问一句：这批文献是怎么来的，有没有做过冲突筛查。没做过就说明矩阵的 `supports` / `opposes` 两列会不可信。

## 参考

- `ARCHITECTURE.md` — 双线架构、线路判断规则、能力折损清单。**不确定走哪条线时先读这篇**
- `flow.md` — 五阶段的完整说明、每阶段的常见塌方
- `handoff.md` — 五个交接文件的字段规范与校验规则
- `prompts/1-5` — 每阶段可直接整段复制的指令
- `templates/` — 矩阵表、选题卡、综述骨架
- `AGENTS.md` — 更细的助手行为约定
