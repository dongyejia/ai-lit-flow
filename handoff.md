# 交接规范

这套流程要能被脚本或 AI 读取，靠的是**文件**，不是界面。

每个阶段只有一份交接文件。人在网站里操作完，把结果导出成这份文件；脚本读到文件就往下走，读不到就停下来输出一句明确的人工操作单。所以网站的按钮不在流程里，网站导出的文件在流程里。

五个文件都放在 `notes/<题目>/` 下，编号即阶段。`notes/` 已被 `.gitignore` 排除，不会进版本库。

## 第 0 份文件：line

在阶段 1 之前，先有一个决定线路的文件，内容只有一行：

```
free
```

或

```
paid
```

换线时改这个值，并在下一行追加原因与日期。它的作用是：续跑不必每次重问，别人接手时知道你这轮用的是哪条线。

## 总表

| 阶段 | 交接文件 | 谁产生 | 最小格式 | 下游依赖它的什么 |
|---|---|---|---|---|
| 1 找漏 | `01-gap.md` | 人手写，或由 `prompts/1-gap.md` 生成后人工确认 | 四段固定小标题 | 缺口陈述原文 |
| 2 建库 | `02-library.bib` | 网站或 Zotero 导出 | BibTeX（RIS 亦可） | 条目数、年份、DOI |
| 3 验证据 | `03-citations.csv` | Scite / WoS / Scholar 整理 | 五列，见下 | `stance` 列 |
| 4 结构化 | `04-matrix.csv` | 脚本生成，人工补空 | `templates/literature-matrix.csv` 的列 | 空单元格位置 |
| 5 扩展 | `05-family.json` | `scripts/expand.py` 生成 | 见下 | 上下游分层 |

**只有上面五个文件是交接文件，校验规则只针对它们。** 跑的过程中还会产生一些过程记录——`02-library-check.md`（库体检）、`03-evidence-note.md`（攻击清单的说明与检索记录）、`05-family.md`（族谱图）、`REPORT.md`（整轮复盘）。这些随你写，格式不限，下游不依赖，也不校验。不要把过程记录写成交接文件的替代品：交接文件是给下一阶段读的，过程记录是给你自己三个月后读的。

## 01-gap.md

四段，标题必须一字不差，否则脚本认不出。

```markdown
## 缺口陈述
（一句话，能被证伪。不要写"有待深入研究"这类不可验证的句子。）

## 判断依据
（为什么认为没人做过：检索了哪些库、用了哪些关键词、零结果的是哪几组组合。）

## 可靠性自评
（我认为这个缺口有多大可能成立，以及如果我错，最可能错在哪。
  必写两项：置信度（高/中/低）+ 最可能的错法。这一段的用处是让下游知道该不该把力气押上去。）

## 反证条件
（出现什么证据，这句话就不成立。）
```

校验规则：四段齐全；`缺口陈述` 不超过 120 字；`可靠性自评` 必须同时出现置信度与"最可能错在"，只写"较可靠"不算；`反证条件` 不为空。

**为什么加第四段**：只写"没人做过"而不写"我有多可能只是没搜到"，是把检索能力不足包装成研究发现。实测教训见 `flow.md` 阶段 1 的「零结果不是证据」。

缺文件时输出：

> 先跑阶段 1。用 `prompts/1-gap.md` 生成初稿，把结果存成 `notes/<题目>/01-gap.md`，四段标题不要改。

## 02-library.bib

标准 BibTeX，一条一个条目。字段至少要有 `title`、`author`、`year`。有 `doi` 就带上，阶段 5 靠它定位。

从哪来都行：Zotero 右键导出、ScienceSpace 导出、NotebookLM 导出的清单、甚至从数据库批量下载。格式对就行。

反过来也成立：**先有 bib，再灌库**。免费线用 `python scripts/zotero_ingest.py notes/<题目>/02-library.bib` 把条目写进本机 Zotero，并让 Zotero 自己去挂合法 OA 全文。同目录会出一份 `zotero-report.csv`，`no_oa` 和 `failed` 的行就是还得人去机构库取全文的清单。

**中文文献并进来时注意两件事**（来源是 `scripts/zh_harvest.py` 产出的 `zh.bib`）：中文期刊在 OpenAlex 里大多存的是英文译名，同一篇可能被中英两条分别收进来，合并后按 DOI 去重、按年份+作者人工核一遍；另有一份 `zh.todo.csv` 记着哪些还得去机构库取全文，不要因为 bib 里有条目就以为全文也有了。

关键词模式务必用双词表交集 `--keyword-groups "主题词,词表|方法词,词表"`（每表至少命中一词、表间 AND）。实测单词表 OR 命中 1198 条里 1082 条是 C 级噪声，还混进"诗乐氏洗手法"这类同名误命中；交集能把"只沾一个词"的条目挡掉。OA 链接查询默认关闭（1200 条要 8 分钟以上），要全文直链再 `--with-oa`。

校验规则：能被 BibTeX 解析；条目数 ≥ 15（低于这个数的"库"提不出统计意义上的冲突）；年份跨度 ≥ 5 年。

缺文件时输出：

> 把阶段 1 找到的文献汇成 BibTeX，存为 `notes/<题目>/02-library.bib`。少于 15 篇先别急着做体检，回去补阶段 1。
>
> 手边只有 DOI 或题录、不想一条条录的话：先把它们写进一个最小 bib（`title` + `doi` 两列就够），再跑 `python scripts/zotero_ingest.py notes/<题目>/02-library.bib`——它会建条目并自动挂开放获取全文，跑完看 `zotero-report.csv` 就知道哪些还得自己取。

## 03-citations.csv

固定五列，列名不可改：

```csv
cited_paper,doi,year,stance,evidence
```

- `cited_paper` — 引用你的那篇文献的题名
- `doi` — 可空
- `year` — 可空
- `stance` — 只能是 `supporting` / `contrasting` / `competing` / `mentioning` 四者之一
- `evidence` — 那句引用语境的原文摘录，至少一句

`stance` 是唯一的判断字段。Scite 直接给这个分类；用 WoS 或 Scholar 时得自己读上下文填。填不准就填 `mentioning`，不要猜。

**四个值的分工，别混用：**

| 值 | 含义 | 例 |
|---|---|---|
| `supporting` | 该文的证据直接支持你的论断 | "our data confirm that…" |
| `contrasting` | 该文的证据直接反驳你的论断 | "contrary to X, we found no effect of…" |
| `competing` | 不反驳事实，但给出**另一种解释**，能替代你的机制 | "作者把该效应归因于 Y，而非 X" |
| `mentioning` | 只是提到，构不成证据 | 综述里的顺带一句 |

**为什么要分出 `competing`**：只给三个值时，一条"竞争性解释"没有合法位置，人为了满足"`contrasting` 至少 1 条"就会把它硬填成反驳。这是规范逼出来的虚报。实测记录见 `notes/` 下的练习报告。

校验规则：`stance` 值在四个枚举内；`contrasting` 至少有 1 条**或**在文件末尾写一行注释 `# 未找到直接反驳：已检 N 篇施引，其中 competing M 条`——两者有一个即可，"没找到反证"是一种合法结果，但不许沉默。

**合法出口不能只写一行 footer 就算数。** 走这个出口时，同目录必须有过程记录 `03-evidence-note.md`，其中列出**逐篇判定表**：每篇施引文献的题名、DOI、判为 `competing` / `mentioning` 的依据（摘要原句或"题名级/无摘要"）。理由：footer 是一句结论，逐篇表是证据；只留结论，三个月后分不清"真验过"还是"没找到就写没找到"。校验时：有 `contrasting` 则 footer 可省；没有 `contrasting`，footer 与逐篇判定表**必须同时存在**。

缺文件时输出：

> 阶段 3 需要引用语境，这一步绕不开网站。把要验证的论断贴进 Scite，导出 citation statements，按五列整理成 `notes/<题目>/03-citations.csv`。没有 Scite 账号就用 Web of Science 的引文报告，逐条读标题和摘要填 `stance`。

## 04-matrix.csv

列定义在 `templates/literature-matrix.csv`，**第一列之后紧跟 `doi`**。脚本负责两件事：从 `02-library.bib` 的 DOI 拉元数据填前六列（`id`、`doi`、`year`、`author`、`title`、`journal`）；把摘要交给模型抽方法类字段。空着的格子不要编，留空并在 `notes` 列写"原文未报告"。

**列必须承载阶段 1 的缺口变量。** 定列前把 `01-gap.md` 的缺口陈述拆成自变量 A、因变量 B、调节 M，逐问：矩阵里哪一列能记录文献对 A 的处理？没有就用 `build_matrix.py --add-column music_alignment` 这类参数加列，别拿通用列硬套。实测教训：缺口是"音乐节奏与诗词句读的对齐度"，19 列的模板里没有任何一列能填它，回填完才发现阶段 1 的缺口在表上没有格子——这一步回流没做，阶段 4 等于白做。加的列全空是正常的，那正是缺口位置。

**为什么必须带 `doi`**：`03-citations.csv` 和 `05-family.json` 都靠 DOI 对齐，矩阵如果只留题名，回填分析列时只能按题名模糊匹配，一旦题名有副标题或译名就错位。这个列是补上去的，早期版本没有。

校验规则：每行有 `doi` 或题名；`notes` 列不许出现"推测""可能"这类词。

缺文件时输出：

> 运行 `python scripts/build_matrix.py notes/<题目>/02-library.bib`，生成的表里空单元格就是缺口候选。空着的格子不要用推测填。

## 05-family.json

由 `scripts/expand.py` 生成，结构固定：

```json
{
  "seed": {"id": "W...", "title": "...", "year": 2019, "field": "Neuroscience"},
  "upstream": [
    {"id": "W...", "title": "...", "year": 2011, "generation": 1, "field": "Neuroscience"}
  ],
  "downstream": [
    {"id": "W...", "title": "...", "year": 2024, "generation": 1, "field": "Medicine",
     "suspect": ["field_mismatch"]}
  ],
  "source": "openalex",
  "fetched_at": "2026-12-09",
  "suspect_summary": {
    "upstream": {"total": 38, "suspect": 34, "clean": 4, "ratio": 0.895, "clean_gen2": 2},
    "downstream": {"total": 63, "suspect": 52, "clean": 11, "ratio": 0.825, "clean_gen2": 3}
  }
}
```

`upstream` 是被引（它引用的，即更早的），`downstream` 是施引（引用它的，即更晚的）。`generation` 从 1 开始，种子自身不计入。

**`suspect` 字段**：由脚本自动打，不是判定，是"先看这几条"。两种理由：

| 理由 | 含义 |
|---|---|
| `field_mismatch` | 该条与种子的 OpenAlex 一级学科不同。引用数据错误最常表现为这个 |
| `year_before_seed` | 施引文献年份早于种子，引用方向倒挂，只能是数据错误 |

**为什么需要它**：OpenAlex 的引用关系里有真错误。实测碰到过一篇肠道菌群论文被记为引用了某篇节拍知觉论文，它自己又扩出几十条无关的二代节点，把整棵子树带偏。没有这个标记，`done_when` 里"出现一篇必须引的文献"就淹没在噪声里。

**但被标记不等于错。** 跨学科的正当引用（节拍跟踪的计算机论文、音乐治疗的医学论文）也会中 `field_mismatch`，因为学科标签本身就跨。标记的作用只是排序，不是删除。

校验规则（v1.7.0 改，旧版"总数 suspect 超 40% 就换种子"已废弃）：

1. `upstream` 和 `downstream` 都非空；**或**其中一个为 0 时，`suspect_summary` 里另一个方向的 `clean` ≥ 5 且 `clean_gen2` ≥ 1（孤岛种子合法，见下）。
2. 至少有一条 `generation: 2`；判定时**只看非 suspect 节点**——被标记的节点不参与"画出两代"的计数，防止脏数据把二代撑起来。
3. **按方向分别看比值**，不看总数：`suspect_summary.<direction>.ratio`。跨学科领域（音乐×心理×教育）的 `field_mismatch` 天然高，实测有下游的种子上游 suspect 66–89%、下游 83–100%，换 4 个种子都超 40%——这不是种子偏，是学科标签跨得厉害。
4. 换种子只在**两个方向都高且干净节点 < 5**时才要求；否则保留全量 suspect 标记，按干净子图判定 `done_when`，并在 `05-family.md` 写明 suspect 实况与换种子尝试。

为什么废弃 40%：实测五颗种子出现"有下游必高 suspect、低 suspect 必无下游"的死结，规则在当前领域无解，照做只会逼人删标记或编造换种子记录。**标记是排序提示，不是质量裁判。**

缺文件时输出：

> 运行 `python scripts/expand.py <DOI 或 OpenAlex ID>`，结果写到 `notes/<题目>/05-family.json`。想扩到两代加 `--depth 2`。看 `suspect_summary` 判断干净子图够不够，不要只看 suspect 总数。

## 为什么用文件而不是直接连网站

三个理由，按重要性排：

1. **可复现**。同一份 `02-library.bib` 两次跑出的体检报告应当一致。界面里的对话记录做不到这点。
2. **可交接**。你把 `notes/` 整个目录发给同学，他不用重新注册五个网站就能看懂你做到哪一步。
3. **可替换**。网站倒掉、涨价、改版，只影响"怎么产出这份文件"，不影响"文件长什么样"，下游脚本一行都不用改。

代价是多了一步手工导出。这一步省不掉：Scite 的 citation statement 和 ScienceSpace 的整库对话都是它们的独家数据，没有开放接口。

## 两条线共用同一份文件

免费线和付费线产出的交接文件格式完全一样，这是刻意的设计。三个效果：

1. **可以中途换线**。免费线跑到第 3 阶段读不动摘要，改用 Scite 补这一段，第 1、2 阶段的文件直接沿用。
2. **可以混合**。常见组合是免费线跑 1、4、5，付费线只跑第 3 阶段，整套流程只剩一个付费点。
3. **可以协作**。一个人没有订阅、另一个人有，文件能互相接。

代价是有一处必须让步：`03-citations.csv` 的 `stance` 是同一组枚举值，免费线靠模型读摘要猜出来的，和 Scite 直接给出的，会填进同一个格子。

规则是——**免费线填的 `stance`，必须在 `evidence` 列写明判断依据**，让人能分辨这是读摘要推的，还是引文语境里明说的。比如：

```csv
cited_paper,doi,year,stance,evidence
某某研究,,2021,contrasting,"摘要推测：原文称与既有结论不符，未见原文"
某某研究,10.xxxx/xxxx,2019,supporting,"引文语境：'our data confirm the finding that...'"
```

下游校验时，`evidence` 里出现「摘要推测」「未见原文」字样的，一律按低置信度处理：不参与结论，只用来提示"这一篇值得去读原文"。

反过来，付费线的 `contrasting` 也必须带原文摘录，不能只填分类。**分类是判断，摘录是证据，两者不能互相替代。**

## 哪些能全自动

| 阶段 | 自动化程度 | 原因 |
|---|---|---|
| 1 | 半自动 | 检索靠网站；缺口陈述必须人写，AI 写的缺口多半是它没搜到 |
| 2 | 半自动 | 导出靠网站；体检可自动 |
| 3 | 半自动 | citation statement 是独家数据，只能导出 |
| 4 | 几乎全自动 | OpenAlex / Crossref 开放，元数据可直接抓 |
| 5 | 几乎全自动 | OpenAlex 的 `referenced_works` 和 `cited_by_api_url` 可直接遍历 |

第 4、5 阶段不需要 Elicit 和 Research Rabbit。它们做的事——批量抽字段、沿引文双向遍历——用 `api.openalex.org` 几十行脚本就能做，而且能重复跑、能存版本。

Semantic Scholar 的 Graph API 也能做同样的事（`/references` 和 `/citations`），字段更细，但免 key 的速率限制很严，容易撞 429。脚本默认走 OpenAlex，把 S2 当备选。
