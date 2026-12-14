# 架构说明

这份文档说明整套流程是怎么搭起来的：哪些东西固定不变，哪些可以替换，两层工具在哪里分叉、在哪里汇合。

其他文档分工：`flow.md` 讲每个阶段怎么做，`flow.yml` 是机器可读的配置，`handoff.md` 定交接文件的格式。这篇讲的是它们之间的关系。

---

## 一句话

**同一套阶段，两层工具。层可以换，阶段和判定标准不能换。**

```
                    ┌──────────── 不变层 ────────────┐
                    五阶段顺序 · done_when 判定 · 交接文件格式
                    └───────────────┬────────────────┘
                                    │
                    ┌───────────────┴────────────────┐
                    │                                │
              ┌─────▼─────┐                    ┌─────▼─────┐
              │  primary  │                    │ fallback  │
              │ 原生优先   │                    │  备选      │
              ├───────────┤                    ├───────────┤
              │ WorkBuddy │                    │ 免费脚本   │
              │ 原生 skill │                    │ 付费订阅   │
              └───────────┘                    └───────────┘
```

---

## 为什么分两层

**原因一：原生工具最省配置，且是老师点名的方向。**

老师课上给的五步六工具之外，还点名了一批 WorkBuddy 原生平替——deep research、文献检索 skill、飞书知识库、scholar forge、literature review skill、HF papers、roadmap diagram。这些在本机装好就能用，不需要申请 key、不需要桥接。所以默认先走它们。

**原因二：原生工具会缺能力，必须留退路。**

原生 skill 在中文库覆盖、引文语境、全文抽取上不一定够。这时降到仓库自带的脚本（paper-search-mcp、Zotero、OpenAlex、四个脚本），零成本、可复现、可版本化。两者共用交接文件，换层不损失进度。

**原因三：能力折损要说出来，不能假装等价。**

每层各有弱项。写清楚弱在哪，比让使用者自己撞墙好。

---

## 不变的三样东西

改动这三样等于换了一套流程，版本号要走 `v2.0.0`。

| | 内容 | 定义在 |
|---|---|---|
| 阶段 | 找漏 → 建库 → 验证据 → 结构化 → 扩展，顺序固定 | `flow.yml` 的 `stages[].id` / `order` |
| 判定 | 每阶段的 `done_when`，一句话，可当场对照 | `flow.yml` 的 `stages[].done_when` |
| 交接 | 交接文件的文件名、位置、最小字段（阶段 3 有两份） | `handoff.md` |

## 可变的三样东西

| | 内容 | 改哪里 |
|---|---|---|
| 工具 | 每阶段用哪些工具 | `flow.yml` 的 `stages[].tools` |
| 通道 | 工具以什么方式接入（skill / MCP / API / 脚本 / 人工） | 同上，`channel` 字段 |
| 层 | 整轮先用 primary 还是直接 fallback | 运行时决定，记进 `notes/<题目>/line` |

**换工具不需要改文档。** 只改 `flow.yml` 里 `tools` 下面的条目，再在 `CHANGELOG.md` 记一行。`flow.md` 和 `handoff.md` 一个字都不用动。

---

## 两层工具的定义

### primary：WorkBuddy 原生（默认）

装好即用，不需要申请 key。每阶段对应的原生能力：

| 阶段 | primary 工具 | 能力 |
|---|---|---|
| 1 找漏 | `deep-research`、`cnki-retrieval`、`nature-academic-search` / `academic-research-cn` | 语义深挖难搜文献；知网中文检索；按领域模板批量检索 |
| 2 建库 | 飞书知识库、`lit-review-shaper`、`academic-citation-verification` | 整库对话找冲突；归类出矩阵；核对元数据补 DOI |
| 3 验证据 | `academic-citation-verification`、`academic-research-cn` | 引文存在性表；支持/反对/竞争解释分桶 |
| 4 结构化 | `lit-review-shaper`、`nature-paper-xray` / `nature-reader` | 五字段归类矩阵；单篇精读补样本量、操控参数、局限 |
| 5 扩展 | `research-map-generation`、`hf-papers-research-discovery` | 研究地图（主线/分支）；新文献周报（偏 AI/ML） |

`hf-papers-research-discovery` 偏 AI/ML 前沿；非 AI 题目改用 `research-map-generation` 的时间切片。

### fallback 之一：免费线 `free`

primary 缺能力时，不用任何付费订阅，只用开放接口和本地脚本。

- 检索：`paper-search-mcp` 聚合二十余个开放源（arXiv、PubMed、OpenAlex、Crossref、Semantic Scholar、CORE、Zenodo、HAL、SSRN、OpenReview、DOAJ 等）
- 建库：Zotero 本地库 + `zotero-mcp`；`scripts/zotero_ingest.py` 可把 BibTeX 批量灌进去并自动挂 OA 全文
- 验证据：OpenAlex 引用列表 + 模型读摘要判断立场（**准确率有限，必须人工抽检**）
- 结构化：`scripts/build_matrix.py` 拉元数据出骨架
- 扩展：`scripts/expand.py` 双向遍历两代

需要的凭据全部免费，详见下文「免费线要申请的凭据」。

### fallback 之二：付费线 `paid`

primary 不可用且愿意订阅时，按课堂指定的工具，能接 MCP 的自动，不能的给人工操作单。

| 阶段 | 指定工具 | 接入方式 |
|---|---|---|
| 1 找漏 | Undermind | 官方远程 MCP，OAuth PKCE，需 `mcp-remote` 桥接 |
| 2 建库 | SciSpace（ScienceSpace，名字存疑） | 人工导出 BibTeX |
| 3 验证据 | Scite | 官方 MCP，`stance` 直接返回 |
| 4 结构化 | Elicit | 官方 API + 官方 MCP |
| 5 扩展 | Research Rabbit | 无 API，人工操作 |

**一个反直觉的点：付费 fallback 的自动化程度不一定更低。** 因为 Scite 和 Elicit 都提供官方 MCP，第 3、4 阶段在付费线上反而是机器直接调；而免费 fallback 第 3 阶段必须人读摘要填 `stance`。所以两条 fallback 线的差别不在"谁更自动"，而在**花钱买的是独家数据和判断质量**。

**一处待核**：课堂录音里这个工具名转写出现三种写法（science pace / science space / 善意），按字面可能是 `ScienceSpace`，但 GitHub 上搜不到对应的官方项目。功能描述（整库对话、文献综述）与 `SciSpace`（原 Typeset）吻合，而 SciSpace 没有开放 API。使用付费线时请与授课人确认到底是哪一个，`flow.yml` 里两个名字都列了。

---

## 五阶段 × 三层矩阵

标 ⚠ 的是能力有实质下降的位置。

| 阶段 | primary（原生） | fallback 免费 | fallback 付费 | 差异 |
|---|---|---|---|---|
| 1 找漏 | deep-research + cnki-retrieval | paper-search-mcp 多源 | Undermind | ⚠ 聚合检索按关键词匹配，不做"这条机制没人验证过"的判断 |
| 2 建库 | 飞书知识库 + lit-review-shaper | Zotero + zotero-mcp | SciSpace | ⚠ 整库对话能问出"哪两篇结论冲突"，本地只能逐篇读 |
| 3 验证据 | academic-citation-verification + academic-research-cn | OpenAlex 引用 + 模型判立场 | Scite MCP | ⚠⚠ 差异最大。开源数据只有"谁引了"，没有"怎么引" |
| 4 结构化 | lit-review-shaper + nature-paper-xray | build_matrix.py + 模型读摘要 | Elicit 全文抽取 | ⚠ 元数据列能自动填，方法细节与局限列抽不出 |
| 5 扩展 | research-map-generation + hf-papers | expand.py 双向两代 | Research Rabbit | 免费线更好：可批量、可版本化、可重跑 |

`⚠⚠` 的意思是：这一步在 fallback 免费线上必须留出人工时间，不要指望脚本跑完就能填。

---

## 工具层怎么定

### 默认 primary，不够才降级

1. `notes/<题目>/line` 已存在 → 直接沿用
2. 默认按 `stages[].tools.primary` 挑该阶段能用的 skill
3. primary 里没有能完成该阶段的工具，或用户说"用仓库脚本" → 降级 `fallback`
4. 降级到 fallback 后，用户没声明免费/付费 → **停下来问一句**

降级时写清"为什么降级"（哪个 primary 缺什么能力）。`line` 记录实际用的层：`primary` / `free` / `paid`。

### 中途换层

允许，随时。规则只有一条：**已完成的交接文件不重做**。换层后从下一个没跑通的阶段开始接。

### 两层混合

允许，而且往往是实际最优解。典型组合：

- primary 跑 1、2、4、5（原生 skill 能承担）
- 某一阶段 primary 缺中文库或引文语境，降级 fallback 免费线补那一段
- 第 3 阶段若确实要引文语境的独家数据，才考虑 fallback 付费线

---

## 五类通道

`flow.yml` 里每个工具都标了 `channel`，含义固定：

| 通道 | 含义 | 谁能用 | 需要什么 |
|---|---|---|---|
| `skill` | WorkBuddy 内置能力或技能市场 skill | AI 助手 | 已安装 |
| `mcp` | 有 MCP 服务器，AI 可直接调用 | AI 助手 | 服务器地址与鉴权 |
| `api` | 有 HTTP 接口，脚本可调 | 脚本 | key 或免 key |
| `script` | 仓库自带脚本，本地执行 | 脚本 | Python 3.8+ |
| `manual` | 只能人工在网页/客户端操作 | 人 | 账号 |

**`manual` 不是缺陷，是事实。** Research Rabbit 和 SciSpace 都没有开放接口，任何声称能自动操作它们的方案都不可靠。这类工具的正确用法是：人操作完导出文件，交给下游。

判断一个工具属于哪一类，看它有没有官方文档写明的接口。社区里那些用 Playwright 模拟点击的脚本，网站一改版就失效，不要写进配置。

---

## 免费线要申请的凭据

全部免费，但不申请会撞限流（接口返回 429）。实测：OpenAlex 不带 key 连续查询十几篇即被限流。

| 凭据 | 在哪申请 | 作用 |
|---|---|---|
| OpenAlex API key | openalex.org/settings/api | 免 key 日额度提高 10 倍，**且翻页必需**（cursor paging 超过第一页无 key 不可用） |
| Unpaywall 邮箱 | unpaywall.org/products/api | 找开放获取全文，不填则该源不启用 |
| CORE API key | core.ac.uk/services/api | 提高速率限制 |
| Semantic Scholar key | semanticscholar.org/product/api | 缓解 429 |
| DOAJ API key | doaj.org/apply-for-api-key | 提高每小时额度 |

配在 `~/.config/paper-search-mcp/.env`，变量名统一 `PAPER_SEARCH_MCP_` 前缀。

**一个实测坑：`paper-search-mcp` 0.1.4 的 OpenAlex 模块不读这个 key。** 源码里 `academic_platforms/openalex.py` 把 User-Agent 硬编码成 `paper-search-mcp/1.0 (mailto:openags@example.com)`，既不带 key 也没有 cursor 翻页，所以走 MCP 检索 OpenAlex 永远是匿名额度。CORE / DOAJ / Semantic Scholar / Unpaywall 四个源是读 key 的。

因此免费线的分工是固定的，不要指望换个源就绕开：

| 动作 | 走哪个通道 |
|---|---|
| 关键词检索、找种子文献 | `paper-search-mcp`，优先 Crossref / arXiv / S2 / DOAJ 源 |
| 引文双向遍历（要翻页、要 key） | `scripts/expand.py`，只有它读 `OPENALEX_API_KEY` |
| 拿元数据补矩阵 | `scripts/build_matrix.py`，它按 DOI 直连 OpenAlex，也读 key |

换句话说，**key 只对仓库里那两个脚本生效**；从 MCP 调 OpenAlex 依然是匿名限流。这是上游包的设计，不是配置写错。

---

## 中文文献怎么接

先说结论：**中文没有"开放接口 + 全文"的通道，这一块注定半自动。** CNKI、万方、维普都没有公开 API，且站点条款禁止抓取。所以中文侧的分工是固定的——机器出题录，人取全文。

**三条可走的路，按覆盖面排：**

| 路 | 覆盖 | 怎么接 | 能不能自动 |
|---|---|---|---|
| 机构订阅（CNKI / 万方） | 最全，音乐学核心刊只在这里 | 学校图书馆账号检索 → 导出 NoteExpress / RefWorks / RIS → 合并进 `02-library.bib` | 不能，也不该 |
| 国家哲学社会科学文献中心 `ncpssd.org` | 中文期刊与集刊，含艺术·音乐、心理学 | 免费注册，网页检索，可下 PDF | 不能，无接口 |
| 开放期刊官网 | 心理学、认知科学等 | 《心理学报》`10.3724/SP.J.1041`、《心理科学进展》`1671-3710`，官网直接给 PDF | 可以按 DOI 拼链接 |

**机器能做的只有题录级，而且不可靠。** 实测：

- OpenAlex `filter=language:zh` 加中文关键词能返回条目（"节拍" 992 条），但中文分词差、摘要大量缺失，结果里混着科普与教学文章，只能当线索。
- Crossref 的中文 query 能返回条目，但混进大量低质量期刊与 OSF 预印本，必须按 ISSN 或出版社过滤。
- 按 ISSN 限定是通的：`filter=primary_location.source.issn:0439-755X,title_and_abstract.search:音乐` 能返回 3 条《心理学报》文章，说明通道存在，只是覆盖薄。

**所以中文侧的规矩是：** 不要写爬虫（一改版就废，且违反站点条款）；在 `01-gap.md` 的「可靠性自评」里如实写明"中文库未检索"或"仅检索到题录"；需要全文时，输出人工操作单——去哪个库、用什么检索式、导出什么格式、存到哪。这跟 `handoff.md` 的前提一致：网站的按钮不在流程里，导出的文件在流程里。

### `scripts/zh_harvest.py`：中文题录能自动到哪一步

上面三条路里，只有"开放期刊官网"那一条能自动，而它的入口是 DOI。这个脚本就是把"中文题录 + 全文链接"这一步做到极限：

```bash
# 期刊模式（推荐）：给 ISSN 白名单，拉该刊全量再本地筛
python scripts/zh_harvest.py --issns 0439-755X,1671-3710 \
    --years 2015-2026 --keywords 音乐,music,节奏,rhythm \
    --out notes/题目/zh.bib

# 关键词模式（兜底）：不知道投哪个刊时先探一下，噪声大
python scripts/zh_harvest.py --keywords 节拍,节奏 --mode keyword \
    --years 2015-2026 --out notes/题目/zh-kw.bib
```

它输出两个文件：`zh.bib`（并进 `02-library.bib`）和 `zh.todo.csv`（待取全文清单，`need_fulltext=是` 的就是还得人去机构库取的）。每条打一个可信度：

| 级 | 条件 | 怎么用 |
|---|---|---|
| A | 期刊在 ISSN 白名单内，且有 DOI | 直接进库，全文去该刊官网或机构库取 |
| B | 有 DOI、期刊有 ISSN，但不在白名单 | 可用，先核这刊是不是核心刊 |
| C | 无 DOI，或期刊无 ISSN | 只当线索，题名要人工核 |

**三条实测出来的边界，用之前必须知道：**

1. **ISSN 是唯一可靠的刊标识，中文刊名不是。** 按"心理学报"查 OpenAlex，返回的是一本同名、无 ISSN、只有 144 条记录的杂刊；真正的正刊叫 `Acta Psychologica Sinica`（`0439-755X`，2738 条）。脚本对无 ISSN 的源直接跳过并提示改用 `--issns`。
2. **中文期刊在 OpenAlex 里的题名常是英文译名。** 实测《心理学报》2015 年后 1552 条里题名含中文的只有 178 条（11%），其余是 "Different Methods for Testing Moderated Mediation Models" 这类。所以关键词必须中英都给，脚本会把语言分布打出来让人判断漏了多少。
3. **全文链接这一半真能自动。** Unpaywall 对 `10.3724/SP.J.1041` 前缀的《心理学报》文章能返回 `journal.psych.ac.cn` 的直链 PDF——实测 16 条里 9 条拿到。这是中文侧唯一能全自动的一环。

关键词模式的噪声要有预期：`title_and_abstract.search` 连摘要一起匹配，所以"摘要里顺带提了一句"的文章也会命中（实测"节奏"能带出《钢结构现场组装流水化生产安全风险辨识》）。脚本已在本地按**题名**再筛一道，但剩下的仍需逐条看——这正是它只作兜底、不作主力的原因。

**v1.7.0 加了双词表交集 `--keyword-groups`：实测单词表 OR 命中 1198 条里 1082 条是 C 级（90%），还混进"诗乐氏洗手法"这类只沾一个词的同名误命中。用法 `--keyword-groups "古诗词,诗词,古诗|音乐,配乐,吟诵,记忆"`，每表至少命中一词、表间 AND。C 级超过 60% 时脚本会直接提示改用双词表或期刊模式。**

**OA 链接查询改为默认关闭**：实测 1200 条逐条查 Unpaywall 要 8 分钟以上，把主流程卡死，最后只能 `--no-oa` 重跑。现在要全文直链必须显式 `--with-oa`。

---

## Zotero 能自动到哪一步

`scripts/zotero_ingest.py` 用的是 Zotero 桌面版自带的 HTTP 服务（默认 `http://127.0.0.1:23119`），也就是浏览器插件的那个服务端。三个端点就够：

| 端点 | 作用 |
|---|---|
| `POST /connector/saveItems` | 建条目，同时创建一个会话 |
| `POST /connector/hasAttachmentResolvers` | 问这篇有没有可用的 OA 全文 |
| `POST /connector/saveAttachmentFromResolver` | 让 Zotero 自己下载并挂到条目上 |

**不需要账号、不需要 Web API key、不需要登录**，只要 Zotero 开着。这一点值得强调，因为常见说法是"本地 API 只读，写入必须走 Web API"——只读的是 `/api/`，`/connector/` 这套是插件的写通道。

三个踩过的坑，写下来省得重踩：

1. **会话只能由 `saveItems`、`saveStandaloneAttachment`、`import` 创建。** 凭空编一个 `sessionID` 去调别的端点，一律 `SESSION_NOT_FOUND`。
2. **`saveSingleFile` 的 `multipart/form-data` 分支根本不读 `sessionID`**（只从 JSON 体读）。往 query、form 字段、请求头里塞都没用，报错永远是 `SESSION_ID_NOT_PROVIDED`。所以别试图自己传 PDF 字节，绕道走。
3. **`hasAttachmentResolvers` 返回 `true` 不等于能下。** 付费墙文献照样返回 `true`（解析器确实给了链接），但 `saveAttachmentFromResolver` 会 500。实测 `10.1038/nature16961` 就是如此。所以 `true` 只意味着"值得一试"。

实测结果（与任何具体选题无关的通用文献）：

| 文献 | 结果 |
|---|---|
| `10.1371/journal.pmed.0020124`（PLOS） | 201，PDF 落进 `storage/`，250K |
| `10.5334/joc.86`（Ubiquity Press） | 201，4.5M |
| `10.1126/sciadv.abq3211`（Science Advances） | 201，"已提交版本"4.5M |
| `10.1038/nature16961`（Nature） | `true` 但 500，付费墙 |

两条边界，说清以免误判：

- **已入库的旧条目补挂不了。** connector key 只活在会话里，会话一销毁就没了。要补只能重灌一遍，或者人在界面里逐条点「查找可用的 PDF」。
- **付费墙全文脚本拿不到，因为解析器不带机构登录态。** 那批只能人用浏览器 Connector 点——它的价值恰恰在于带着你浏览器的订阅权限。这不是"以后能自动化"的问题，是权限边界。

---

## 能力折损清单

免费线要说清的三件事，不粉饰：

**1. 第 3 阶段的立场分类不可信到可以直接用。**
OpenAlex 和 Crossref 只提供"谁引用了这篇"，不提供引用语境。用模型读被引文献的摘要来猜 `stance`，`supporting` 和 `mentioning` 极易混淆——摘要里提一句和实际支持是两件事。**必须人工抽检，抽检比例不低于 30%，`contrasting` 那条必须逐条读原文。**

**2. 第 4 阶段抽不出方法细节。**
OpenAlex 的 `abstract_inverted_index` 可以还原摘要，但部分出版商会屏蔽（实测某篇 Nature 论文返回空）。即使有摘要，样本量、刺激参数、操控剂量这类信息通常只在方法部分。所以 `build_matrix.py` 生成的是**元数据骨架**（`id`、`doi`、年份、作者、题名、期刊，前六列），分析列留空——空着的格子本身就是缺口候选，这一点两线相同。

**3. 第 1 阶段的缺口判断，工具帮不了。**
无论哪条线，AI 说"这里没人做过"多半只是它没搜到。缺口要成立，必须有人拿关键词组合的零结果去支撑。这一步不能外包。

---

## 维护

工具会变，架构不会。改动时按这张表定位：

| 情况 | 改哪 | 要不要动其他文件 |
|---|---|---|
| 某工具涨价 / 关停 / 加了 MCP | `flow.yml` 的 `tools` | 不动 |
| 某阶段判定标准想改 | `flow.yml` 的 `done_when` + `flow.md` | 升 `v2.0.0` |
| 交接文件字段变化 | `handoff.md` + 相关脚本 | 升 `v2.0.0` |
| 阶段增删或顺序变化 | `flow.yml` 的 `stages` + `flow.md` | 升 `v2.0.0` |
| 新增一条线（比如半自动线） | `flow.yml` 的 `lines` | 不动 |

每次改 `tools` 都在 `CHANGELOG.md` 记一行：换了什么、为什么换、哪天换的。这是三个月后唯一能告诉你"当时为什么这么选"的东西。

`flow.yml` 顶部有 `last_verified` 字段。**超过半年，所有工具的接入方式和订阅要求都当作可能已失效**，重新核一遍再信。

---

最后核验：2026-12
