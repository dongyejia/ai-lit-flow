---
name: ai-lit-flow
description: 五阶段 AI 文献工作流。当用户要做文献综述、找研究缺口、判断某个论断站不站得住、把一批文献整理成矩阵表、或沿引文关系往前追溯和往后扩展时使用。五个阶段：找漏 → 建库 → 验证据 → 结构化 → 扩展，每阶段有明确的交接文件与跑通判定。
---

# AI 文献工作流

一套五阶段的文献综述流程。核心不是工具，是**每阶段有一份交接文件、有一条跑通判定**。工具会过时，判定不会。

**它同时是一份科研方法参考手册**：做别的科研任务时，不必走完五阶段，直接翻 `METHODS.md` 借用其中一节（换对象/换角度/换立场、三张表、反对文献正反互用、空跑判定、分步优先）。

完整方法论在 `flow.md`，工具与阶段的对应在 `flow.yml`，文件格式规范在 `handoff.md`。

## 硬约束

四条，任何情况下不破：

1. **不编文献。** 没有 DOI、查不到、记不清的，一律说"没找到"，不补一个看起来合理的题名或年份。这个错误比多做十小时检索严重。
2. **不替人下判断。** 缺口够不够新、证据够不够硬、题目值不值得做，输出依据和反例，让人自己定。可以说"我认为"，必须同时给出"什么情况下我错"。
3. **每阶段结束报跑通状态。** 按 `flow.yml` 里的 `done_when` 逐条对照，明确说"通过"或"卡在哪"。不报状态的阶段视为没做完。
4. **分段跑，不一次跑完。** 每轮只推进一个阶段：产出该阶段交接文件 → 报 `done_when` 对照结果 → **停下等用户确认** → 确认后才进下一阶段。禁止在用户没点头时自动连跑两个以上阶段。唯一例外：用户明确说"一次跑完 / 全自动 / 别停"，且每个阶段的 `done_when` 都能当场对照。理由见 `flow.yml` 的 `execution.why`——打包跑出来的结果分不清是真结论还是模型填空。

## 第 -1 步：首次使用先看配置（只做一次）

用户刚拿到这个仓库、说"帮我配置/怎么开始"、或第一次开题且 `notes/` 下没有任何题目目录时，**先做这一步，不要直接进五阶段**：

1. 跑 `python scripts/check_setup.py`（只读，不打印 key）。
2. 读 `ONBOARDING.md` 第一节的 SOP，按它的顺序一项一项引导用户把 API key、邮箱、MCP、Zotero 换成用户自己的。**一次只问一项**，用户说跳过就跳过。
3. 用户想自己查配置时，直接把 `ONBOARDING.md` 的第二节「私人信息替换对照表」和第五节「验收清单」调出来给他。

已经在正常跑某个具体题目、或 `notes/<题目>/line` 已存在时，**跳过这一步**——那是第 0 步之后的事，不要反复问配置。

## 第 0 步：选工具层（每轮必做）

工具分两层，**默认先用 primary**，不要一上来就问免费还是付费：

| 层 | 用什么 | 什么时候用 |
|---|---|---|
| `primary` | WorkBuddy 原生：deep-research、cnki-retrieval、飞书知识库、academic-citation-verification、academic-research-cn、lit-review-shaper、nature-paper-xray、research-map-generation、hf-papers-research-discovery | 默认。装了就直接用 |
| `fallback` | 仓库自带：paper-search-mcp、Zotero、OpenAlex、四个脚本；付费工具 Undermind/Scite/Elicit | primary 缺能力（无账号、无接口、结果不够）时才降级 |

判断顺序，不要跳：

1. `notes/<题目>/line` 已存在 → 直接沿用，**不要重复问**
2. 默认走 `primary`。先按 `flow.yml` 的 `stages[].tools.primary` 挑该阶段能用的 skill
3. primary 里没有能完成该阶段的工具，或用户说"用仓库脚本 / 别用原生工具" → 降级 `fallback`
4. 降级到 fallback 后，若用户没声明免费还是付费 → **停下来问一句**，等回答，不要先跑

降级时在交付说明里写清"为什么降级"（哪个 primary 缺什么能力）。`line` 文件记录的是**实际用的层**：`primary`、`free` 或 `paid`。

**换层随时可以。** 改 `line` 的值，在下一行追加原因和日期，**已跑通的交接文件不重做**，从下一个没跑通的阶段接。换层不损失进度的前提是两层共用同一份文件格式，这一点不要破坏。

## 怎么工作

每阶段只有两个动作：**读交接文件 → 干活**，或者**读不到 → 输出操作单**。干完停下报状态，等确认再进下一阶段（见硬约束第 4 条）。

工具按 `notes/<题目>/line` 的值决定：默认 `primary`，去 `flow.yml` 取 `stages[].tools.primary`；primary 缺能力才降级到 `tools.fallback.free` 或 `.paid`。**primary 能完成就不要叠加 fallback**，降级要写清原因。`scripts/` 下的脚本两层都能用。

不要试图替用户操作网站（Undermind、Scite、SciSpace 等没有开放写接口）。缺数据时给一句精确的人工操作单，包含：去哪个站、输入什么、导出什么格式、存到哪里。

工作目录：`notes/<题目>/`，编号即阶段。

| 阶段 | 交接文件 | 你在这一步做什么 | 工具差异（primary / fallback） |
|---|---|---|---|
| 1 找漏 | `01-gap.md` | 校验四段是否齐全；把缺口陈述改写成可证伪的形式；检查「可靠性自评」有没有写清"我可能只是没搜到" | primary: deep-research + cnki-retrieval；fallback: paper-search-mcp + zh_harvest |
| 2 建库 | `02-library.bib` | 解析条目，做库体检（冲突、方法来源、自我承认的局限、术语隔离、最弱一环） | primary: 飞书知识库 + lit-review-shaper；fallback: Zotero + zotero_ingest |
| 3 验证据 | `03-existence.csv` + `03-citations.csv` | 先核引文是否存在（存在性表），再按 `stance` 分桶（支持表），指出哪些支撑其实是 `mentioning` | primary: academic-citation-verification + academic-research-cn；fallback: OpenAlex 引用 + Scite |
| 4 结构化 | `04-matrix.csv` | 定列（含"局限"列），出骨架，再指着空单元格问「这一格是没做，还是没报告」 | primary: lit-review-shaper + nature-paper-xray；fallback: build_matrix.py |
| 5 扩展 | `05-family.json` | 出族谱/研究地图，标出上下游各代与旁支，出近一年新文献周报 | primary: research-map-generation + hf-papers；fallback: expand.py |

## 脚本

四个脚本两层通用（primary 缺能力降级到 fallback 时用），不依赖第三方库，Python 3.8+：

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

阶段 3 走"没找到直接反驳"出口时，除了 CSV 末尾的 footer，必须确认同目录有 `03-evidence-note.md` 且含逐篇判定表（题名/DOI/判定依据）；只有 footer 不算验过。另外，阶段 3 必须同时产出 `03-existence.csv`（引文存在性表：每条核过文献是否真实、出处能否查到），这是老师要求"引文存在性"和"论点支持"分开做的落地——只有 `03-citations.csv` 不算跑通。

**这个仓库同时是一份科研方法参考手册。** 方法论（换对象/换角度/换立场、三张表、反对文献正反互用、空跑判定、分步优先）单独抽在 `METHODS.md`。做别的科研任务时，不必走完五阶段，按需调用其中一节即可。

**两个脚本都会自动找 OpenAlex key**：先看环境变量 `OPENALEX_API_KEY`，再看 `PAPER_SEARCH_MCP_OPENALEX_API_KEY`，最后读仓库根 `.env` 或 `~/.config/paper-search-mcp/.env`。找不到 key 会打一行警告但继续跑——免 key 额度小、**无法翻页**，文献量大时必撞 429。遇到 429 时提醒用户去 https://openalex.org/settings/api 申请（免费）。

## 顺序不能乱

第 3 阶段攻击的是第 1 阶段的缺口陈述，第 4 阶段的矩阵来自第 2 阶段的库。跳步会得到一堆看着像结论的东西。

如果用户直接从阶段 4 开始（给一批文献让你做矩阵），先问一句：这批文献是怎么来的，有没有做过冲突筛查。没做过就说明矩阵的 `supports` / `opposes` 两列会不可信。

## 参考

- `METHODS.md` — 可复用的科研方法论速查。做别的科研任务、只想借用其中一节时读这篇
- `ARCHITECTURE.md` — 两层工具架构、降级规则、能力折损清单。**不确定用 primary 还是 fallback 时先读这篇**
- `flow.md` — 五阶段的完整说明、每阶段的常见塌方
- `handoff.md` — 交接文件的字段规范与校验规则（阶段 3 有两份）
- `prompts/1-5` — 每阶段可直接整段复制的指令
- `templates/` — 矩阵表、选题卡、综述骨架
- `AGENTS.md` — 更细的助手行为约定
