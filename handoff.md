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
| 1 找漏 | `01-gap.md` | 人手写，或由 `prompts/1-gap.md` 生成后人工确认 | 三段固定小标题 | 缺口陈述原文 |
| 2 建库 | `02-library.bib` | 网站或 Zotero 导出 | BibTeX（RIS 亦可） | 条目数、年份、DOI |
| 3 验证据 | `03-citations.csv` | Scite / WoS / Scholar 整理 | 五列，见下 | `stance` 列 |
| 4 结构化 | `04-matrix.csv` | 脚本生成，人工补空 | `templates/literature-matrix.csv` 的列 | 空单元格位置 |
| 5 扩展 | `05-family.json` | `scripts/expand.py` 生成 | 见下 | 上下游分层 |

## 01-gap.md

三段，标题必须一字不差，否则脚本认不出。

```markdown
## 缺口陈述
（一句话，能被证伪。不要写"有待深入研究"这类不可验证的句子。）

## 判断依据
（为什么认为没人做过：检索了哪些库、用了哪些关键词、零结果的是哪几组组合。）

## 反证条件
（出现什么证据，这句话就不成立。）
```

校验规则：三段齐全；`缺口陈述` 不超过 120 字；`反证条件` 不为空。

缺文件时输出：

> 先跑阶段 1。用 `prompts/1-gap.md` 生成初稿，把结果存成 `notes/<题目>/01-gap.md`，三段标题不要改。

## 02-library.bib

标准 BibTeX，一条一个条目。字段至少要有 `title`、`author`、`year`。有 `doi` 就带上，阶段 5 靠它定位。

从哪来都行：Zotero 右键导出、ScienceSpace 导出、NotebookLM 导出的清单、甚至从数据库批量下载。格式对就行。

校验规则：能被 BibTeX 解析；条目数 ≥ 15（低于这个数的"库"提不出统计意义上的冲突）；年份跨度 ≥ 5 年。

缺文件时输出：

> 把阶段 1 找到的文献汇进 Zotero 或任意文献管理工具，导出成 BibTeX，存为 `notes/<题目>/02-library.bib`。少于 15 篇先别急着做体检，回去补阶段 1。

## 03-citations.csv

固定五列，列名不可改：

```csv
cited_paper,doi,year,stance,evidence
```

- `cited_paper` — 引用你的那篇文献的题名
- `doi` — 可空
- `year` — 可空
- `stance` — 只能是 `supporting` / `contrasting` / `mentioning` 三者之一
- `evidence` — 那句引用语境的原文摘录，至少一句

`stance` 是唯一的判断字段。Scite 直接给这个分类；用 WoS 或 Scholar 时得自己读上下文填。填不准就填 `mentioning`，不要猜。

校验规则：`stance` 值在三个枚举内；`contrasting` 至少有 1 条，否则这次验证等于没做（不是"没有反证"，而是"没找到反证"，两者不同）。

缺文件时输出：

> 阶段 3 需要引用语境，这一步绕不开网站。把要验证的论断贴进 Scite，导出 citation statements，按五列整理成 `notes/<题目>/03-citations.csv`。没有 Scite 账号就用 Web of Science 的引文报告，逐条读标题和摘要填 `stance`。

## 04-matrix.csv

列定义在 `templates/literature-matrix.csv`。脚本负责两件事：从 `02-library.bib` 的 DOI 拉元数据填前几列；把摘要交给模型抽方法类字段。空着的格子不要编，留空并在 `notes` 列写"原文未报告"。

校验规则：每行有 DOI 或题名；`notes` 列不许出现"推测""可能"这类词。

缺文件时输出：

> 运行 `python scripts/build_matrix.py notes/<题目>/02-library.bib`，生成的表里空单元格就是缺口候选。空着的格子不要用推测填。

## 05-family.json

由 `scripts/expand.py` 生成，结构固定：

```json
{
  "seed": {"id": "W...", "title": "...", "year": 2019},
  "upstream": [
    {"id": "W...", "title": "...", "year": 2011, "generation": 1}
  ],
  "downstream": [
    {"id": "W...", "title": "...", "year": 2024, "generation": 1}
  ],
  "source": "openalex",
  "fetched_at": "2026-12-09"
}
```

`upstream` 是被引（它引用的，即更早的），`downstream` 是施引（引用它的，即更晚的）。`generation` 从 1 开始，种子自身不计入。

校验规则：`upstream` 和 `downstream` 都非空；至少有一条 `generation: 2`，否则只扩展了一代，没画出族谱。

缺文件时输出：

> 运行 `python scripts/expand.py <DOI 或 OpenAlex ID>`，结果写到 `notes/<题目>/05-family.json`。想扩到两代加 `--depth 2`。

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

代价是有一处必须让步：`03-citations.csv` 的 `stance` 只有三个枚举值，免费线靠模型读摘要猜出来的，和 Scite 直接给出的，会填进同一个格子。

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
