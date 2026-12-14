# 更新记录

格式参照 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号遵循语义化版本。

规则很简单：**每次换工具、改阶段、改判断标准，都在这里记一行，写清为什么。** 半年后你自己会需要这些理由。

## [Unreleased]

## [2.0.0] - 2026-12-14

按课堂 12 月 10–11 日纪要重做工具层与执行节奏。**这是结构变化**：工具从"双线"改成"原生优先 / 脚本备选"两层，新增阶段 3 的引文存在性表，矩阵加局限列，执行改成强制分段。

### 工具：WorkBuddy 原生优先，仓库工具备选

- `flow.yml` 升到 `version: 3`。每个阶段 `tools` 从 `free`/`paid` 两层改为 `primary`（WorkBuddy 原生）+ `fallback`（仓库脚本，内含 `free`/`paid`）。primary 能完成就不叠加 fallback，降级要写清原因。
- primary 指向本机已装 skill：`deep-research`、`cnki-retrieval`、`nature-academic-search`/`academic-research-cn`、飞书知识库、`lit-review-shaper`、`academic-citation-verification`、`nature-paper-xray`/`nature-reader`、`research-map-generation`、`hf-papers-research-discovery`。每条带 `skill_id` 字段，便于核对是否已安装。
- 知识库统一走**飞书**，不用 ima（用户指定）。
- 为落实老师点名的平替，本机新装 4 个 skill：`academic-citation-verification`（引文核验）、`lit-review-shaper`（文献归类与综述提纲）、`hf-papers-research-discovery`（HF 论文雷达）、`research-map-generation`（研究地图）。
- `ARCHITECTURE.md` 由"双线架构"改为"两层工具架构"，新增 `skill` 通道（五类通道），`五阶段 × 三层矩阵`。
- `README.md`、`SKILL.md`、`AGENTS.md`、`ONBOARDING.md`、`flow.md` 同步改口径：默认 primary，不够才降级。

### 执行节奏：分段跑，不一次跑完

- `flow.yml` 新增 `execution` 段（`mode: staged`）：每阶段产出交接文件后停下，报 `done_when`，等确认再进下一阶段；禁止未确认时自动连跑两个以上阶段。唯一例外是用户明确要求一次跑完。
- `SKILL.md` 硬约束从三条加到四条（新增"分段跑"）；`AGENTS.md` 从三条加到四条；五个 `prompts/*.md` 各加"## 停在这里"收尾。
- 理由：老师明确反对"一上来打包成一条流"，要求先分步跑通、保存中间结果，再用同一批材料对比分步与自动的差异。

### 表格：阶段 3 拆两张表，矩阵加局限列

- 阶段 3 新增交接文件 `03-existence.csv`（引文存在性表，六列：`paper,doi,year,source_found,fulltext_found,note`）。`03-citations.csv` 明确为"论点支持表"。两张表必须分开做——存在性没核完不许判态度。
- `templates/literature-matrix.csv` 和 `build_matrix.py` 的 `COLUMNS` 都加 `limitation` 列（老师五字段：研究问题/样本/方法/结论/局限），列数 19→20，两边已校验一致。
- `handoff.md` 总表由五个交接文件改为六个（阶段 3 两个），新增 `03-existence.csv` 规范与校验规则；`04-matrix.csv` 增加局限列说明。

### 参考手册定位

- 新增 `METHODS.md`：把可脱离五阶段单独复用的方法抽出来（换对象/换角度/换立场、三张表分开、反对文献正反互用、空跑判定、分步优先、库分层、创新点=树叶间的光、记录检索来源、人机双写）。
- `README.md`、`SKILL.md`、`AGENTS.md`、`flow.yml` 均指向 `METHODS.md`，明确"做别的科研任务时按需调用其中一节"。

## [1.8.1] - 2026-12-10

上手文档补跨平台说明。脚本本身从第一天就是跨平台的（纯标准库、`os.path.join`、无 Windows 专属调用），这次补的是**文档里的平台盲区**——原文只写了 Windows 的兜底命令，苹果用户会在两处卡住。

### 改动

- `ONBOARDING.md`：开头加跨平台声明；3.1 区分 `python3`（macOS/Linux）与 `py -3`（Windows）；3.4 补 uv 的三种安装方式（brew / 官方脚本 / winget），写明 macOS GUI 客户端读不到 shell PATH 的坑（`which uvx` 取绝对路径）；3.5 补 Zotero macOS `.app` 与 Connector 说明；常见坑加三条 macOS 条目
- `scripts/check_setup.py`：`sys.platform == "darwin"` 时提示用 `python3`、GUI 找不到 uvx 的处理；MCP 探测路径补 macOS 的 Cursor 位置

### 为什么加

仓库要发给别人，对方可能是苹果电脑。核验四个脚本后确认无需改代码（Zotero 本机 API 23119 是跨平台能力，`uvx` 官方支持 macOS），但上手文档若不写清楚，macOS 用户会在 `python` 命令名和 GUI 客户端的 uvx PATH 上卡住，误导他以为流程不支持 Mac。

## [1.8.0] - 2026-12-10

从"自己用"到"分享给别人用"：补上手引导与参考样例。**没有改阶段、没有改交接文件格式**，属于交付体验修订。

### 新增

- `ONBOARDING.md`：上手说明书，人和 AI 双用途。第一节给 AI 的逐项引导 SOP（先定线 → 跑自检 → 一次问一项 → 配完即验 → 过清单），第二节「私人信息替换对照表」列清哪些值要换成用户自己的，第三/四节分免费线与付费线给申请地址与配置步骤，第五节验收清单，第六节常见坑，第七节隐私边界
- `scripts/check_setup.py`：只读自检，扫 Python/脚本/凭据/uvx/MCP/Zotero，只说"已设置/未设置"，**不打印 key 内容**，避免引导时泄露私密信息
- `examples/`：两套真实跑通的五阶段样例（`case-01-gap-exercise` 最简形态、`case-02-full-run` 完整形态），附逐阶段 `done_when` 复盘。脱敏后入库：本机路径与邮箱换占位符，只收交接文件 + REPORT，不收检索中间产物
- `scripts/make_examples.py`：样例生成与脱敏脚本，`--round1/--round2` 可指向自己的产物重跑

### 改动

- `SKILL.md` 加「第 -1 步首次使用先看配置」：刚拿到仓库或首次开题时先自检 + 引导，已有 `line` 的正常跑题跳过，避免反复问配置
- `AGENTS.md` 同步上手判断段
- `README.md`「拿走之后」改为先上手再改三件事，目录树补四个新文件，`examples/` 加说明

### 为什么加

仓库要分享给别人，对方（或对方的 AI）拿到后第一件事是把 API key、邮箱、MCP 路径、Zotero 这些私人配置换成自己的。以前这些散落在 `ARCHITECTURE.md` 和正文里，没人能照着一步步做完；现在有一份可从对话里调出的 SOP 和一个自检脚本，引导路径明确了。样例则解决"没见过跑完长什么样"的问题——照结构，不照内容。

## [1.7.0] - 2026-12-10

第二次完整免费线跑题暴露的规范冲突与噪声问题，逐条修。**没有改阶段、没有改交接文件种类**，属于判定标准与脚本能力修订。

### 为什么改

一次跨学科题目（音乐×古诗词×心理）的全真模拟里：阶段 4 填完 337 格才发现矩阵 19 列里没有一列能承载阶段 1 的缺口变量；阶段 5 按旧规则换 4 颗种子都满足不了"suspect ≤ 40%"，出现"有下游必高 suspect、低 suspect 必无下游"的死结；中文关键词模式单词表 OR 命中 1198 条里 1082 条 C 级噪声。

### 新增

- `scripts/build_matrix.py --add-column NAME`（可重复）：把 `01-gap.md` 缺口变量对应的列补进矩阵，插在 `my_note` 之前。不补的话缺口在表上无处落，阶段 4 白做
- `scripts/zh_harvest.py --keyword-groups "表A|表B"`：双词表交集，每表至少命中一词、表间 AND；各组词自动展开进检索。C 级占比 > 60% 时脚本提示改用交集或期刊模式
- `scripts/zh_harvest.py --with-oa`：OA 链接查询改为**默认关闭**（旧版默认开，实测 1200 条跑 8 分钟以上卡死主流程）；`--no-oa` 保留兼容
- `scripts/expand.py` 输出 `suspect_summary`：分方向给 `total/suspect/clean/ratio/clean_gen2`，便于按干净子图判定，不靠重扫节点

### 变更（判定标准）

- **`05-family.json` 废弃"总数 suspect 超 40% 换种子"**，改按方向看 `suspect_summary`、只看非 suspect 节点判 `done_when`；`clean ≥ 5` 且 `clean_gen2 ≥ 1` 即可，孤岛种子（下游为 0）合法。理由：跨学科正当引用天然中 `field_mismatch`，旧的硬阈值无解，照做只会逼人删标记
- **`03-citations.csv` 合法出口收紧**：走"没找到直接反驳"时，footer 之外必须有 `03-evidence-note.md` 逐篇判定表（题名 / DOI / 判定依据）。只有 footer 不算验过
- **`04-matrix.csv` 加回流判定**：矩阵必须有一列承载缺口变量，否则回阶段 1/4 加列
- `flow.yml` 阶段 3/4/5 的 `done_when`、阶段 1/2 工具说明同步；`flow.md`、`SKILL.md`、`README.md`、`ARCHITECTURE.md`、`handoff.md`、`prompts/3-5` 同步

### 修复

- `flow.yml` 与 README 里 zotero 建库耗时从"30–60 秒/篇"改为实测"约 18 秒/篇、31 篇约 9 分钟"

## [1.6.0] - 2026-12-10

把"建库"这一步从纯人工变成半自动。此前免费线的建库只有一句"用 Zotero"，实际要人手一条条录。

### 新增

- `scripts/zotero_ingest.py`：读 `02-library.bib`，批量写进本机 Zotero，并让 Zotero 自己去查合法 OA 全文、下载、挂到条目上。产出 `zotero-report.csv`（`attached` / `no_oa` / `failed` / `skipped_duplicate` / `no_doi`），`no_oa` 与 `failed` 直接当人工取全文清单用。
  - 不需要账号、Web API key 或登录，只要 Zotero 桌面版开着
  - 按 DOI 与规范化题名跳过库里已有条目（`--force` 可强制），避免重复灌入
  - `--dry-run` 先出计划，`--no-attach` 只建条目不挂全文
- `ARCHITECTURE.md` 新增「Zotero 能自动到哪一步」：三个端点、三个踩过的坑、实测数据、两条边界

### 为什么这么设计

用的是 Zotero 桌面版自带的 `/connector/` 服务——也就是浏览器插件的那个服务端，不是 `/api/`。`/api/` 确实只读，但 `/connector/` 有写通道，`saveItems` 建条目、`saveAttachmentFromResolver` 挂全文。这一点查源码（`app/omni.ja` 里的 `server_connector.js`）才确认，之前按"本地 API 只读"的常识走，一直卡在 `SESSION_ID_NOT_PROVIDED`。

`saveSingleFile` 试过但放弃：它的 `multipart/form-data` 分支不读 `sessionID`（只读 JSON 体），所以自己传 PDF 字节这条路走不通，绕道让 Zotero 自己去下载反而更省事，也自动继承了它的 OA 解析器。

### 能力边界（写进文档，不只写在提交信息里）

- 只有 OA 版能自动挂。付费墙文献 `hasAttachmentResolvers` 也返回 `true`，但下载会 500——所以 `true` 只意味着"值得一试"
- 已入库的旧条目补挂不了：connector key 只活在会话里，会话销毁即失效
- 付费墙全文要机构登录态，脚本替不了，只能人用浏览器 Connector 点
- 每篇 30–60 秒在等解析和下载，20 篇约十几分钟

### 文档

- `README.md`、`SKILL.md`、`flow.yml`（阶段 2 免费线工具表）、`handoff.md`（`02-library.bib` 的来源与缺文件提示）同步说明

## [1.5.0] - 2026-12-10

中文侧从"只有文档说明"变成"有脚本可跑"，同时修掉 v1.4.0 遗留的文档不一致。

### 新增

- `scripts/zh_harvest.py`：中文题录采集。两种模式——期刊模式按 ISSN 白名单拉该刊全量再本地按关键词筛（绕开 OpenAlex 中文分词差的问题），关键词模式跨 OpenAlex / Crossref 检索（噪声大，只作兜底）。产出 `zh.bib` + `zh.todo.csv`（待取全文清单），每条按 A/B/C 打可信度
- `flow.yml` 阶段 1 的 `tools.free` 加中文补充条目，阶段 2 加"中文条目来源"说明
- `README.md` / `SKILL.md` / `ARCHITECTURE.md` / `handoff.md` 同步登记这个脚本

### 修复

- **`AGENTS.md` 与 `notes/README.md` 的文件名全是旧的**（`gap.md` / `library.md` / `evidence.md` / `matrix.csv` / `family-tree.md`），与 `handoff.md` 的 `01-gap.md` 等编号命名冲突。AI 助手读 `AGENTS.md` 会产出下游脚本找不到的文件名，这是本轮最该先修的一处
- `handoff.md` 三处内部矛盾：总表与正文仍写"三段"（v1.4.0 已改四段）、缺文件提示仍说"三段标题不要改"、"两条线共用同一份文件"一节仍写 `stance` "只有三个枚举值"（v1.4.0 已加 `competing`）
- `handoff.md` 的 `ARCHITECTURE.md`「零结果不是证据」是断链，该节实际在 `flow.md` 阶段 1
- `README.md` 五阶段表的 `done_when` 落后于 `flow.yml`：阶段 1 缺"零结果可信度"、阶段 3 缺"没找到反证"的出口、阶段 4 写"每一列都填满"与配置里的"能指出哪几个格子是空的"矛盾、阶段 5 写"上游两代下游一代"与实际 `--depth 2` 不符
- `ARCHITECTURE.md` 说 `build_matrix.py` 出"被引数、参考文献数"列，实际输出的是 `id` / `doi` / 年份 / 作者 / 题名 / 期刊六列

### 实测记录（写进 `ARCHITECTURE.md`）

- 中文刊名在 OpenAlex 不可靠：按"心理学报"查到的是一本无 ISSN、144 条的同名杂刊，正刊是 `Acta Psychologica Sinica`（`0439-755X`，2738 条）→ 脚本对无 ISSN 的源直接跳过
- 中文期刊题名多为英文译名：《心理学报》2015 年后 1552 条里含中文题名的仅 178 条（11%）→ 关键词必须中英都给
- 全文链接真能自动：Unpaywall 对 `10.3724/SP.J.1041` 前缀返回 `journal.psych.ac.cn` 的直链 PDF，16 条里 9 条拿到
- 关键词模式噪声有据：`title_and_abstract.search` 连摘要一起匹配，"节奏"能带出《钢结构现场组装流水化生产安全风险辨识》→ 本地再按题名筛一道

## [1.4.0] - 2026-12-10

一次完整免费线跑题（题目：等时节律中物理重音强度与重拍位置翻转阈值）暴露出的规范缺口，逐条修。

### 新增

- `04-matrix.csv` 增加 `doi` 列，`build_matrix.py` 同步输出（第 2 列）。下游 `03-citations.csv` 与 `05-family.json` 都靠 DOI 对齐，只留题名会让回填分析列时按题名模糊匹配
- `01-gap.md` 增加第四段 `## 可靠性自评`：必写置信度 + 最可能的错法。校验规则同步改为四段齐全
- `03-citations.csv` 的 `stance` 增加 `competing`（竞争性解释），与 `contrasting`（直接反驳）分开。原来只有三个值时，"竞争性解释"无处安放，会被硬填成反驳
- `expand.py` 输出 `suspect` 标记：`field_mismatch`（与种子学科不符）、`year_before_seed`（施引年份倒挂）。`handoff.md` 补字段说明

### 变更

- 阶段 1 的 `done_when` 加了一条：不只说"哪条机制没人验证过"，还要说清这个判断是怎么排除掉的——哪个库、覆盖够不够、哪几组零结果是检索式太严的假零
- 阶段 3 的 `done_when` 允许"没找到反证"作为合法结果，但要求在文件末尾记录已检篇数与 competing 条数，不许沉默
- `prompts/1-gap.md` 模板补调节变量 M 的位置，避免把 M 混进 A 或 B 导致检索对象错位
- `flow.md` 阶段 1、3、5 正文补实测教训：宽松匹配造假阳性、覆盖太薄造假阴性、引用数据污染放大到二代

### 修复

- `templates/literature-matrix.csv` 同步加 `doi` 列（脚本与模板必须一致）

### 文档

- `ARCHITECTURE.md` 新增「中文文献怎么接」：说明中文没有开放接口这一结构性限制，给出机构订阅 / 国家哲学社会科学文献中心 / 开放期刊官网三条路，以及机器只能做到题录级的实测结论（含 OpenAlex `language:zh`、Crossref 中文 query、ISSN 限定三种测法）
- `ARCHITECTURE.md` 补一个实测坑：`paper-search-mcp` 0.1.4 的 OpenAlex 模块不读 `PAPER_SEARCH_MCP_OPENALEX_API_KEY`（UA 硬编码、无 cursor 翻页），key 只对 `scripts/` 里两个脚本生效，并给出"哪个动作走哪个通道"的分工表

## [1.3.0] - 2026-12-10

### 新增

- 两个脚本支持 OpenAlex API key：`--api-key` 参数优先，其次环境变量 `OPENALEX_API_KEY`，再次 `PAPER_SEARCH_MCP_OPENALEX_API_KEY`，最后自动读仓库根 `.env` 或 `~/.config/paper-search-mcp/.env`
- 没有 key 时脚本打一行警告但继续运行，不中断
- `.env.example`：凭据模板，列出必填与可选项

### 变更（不兼容）

- **删除 `--mailto` 参数**。OpenAlex 已在 2026-11 的文档中取消 polite pool，改用 API key。原参数保留在 `get()` 内部仅为兼容旧调用，命令行不再暴露

### 修复

- `README.md` 与 `SKILL.md` 中「加 `--mailto` 进 polite pool」的描述已过时且对应参数已删除，改为按 key 说明
- `expand.py` 的 `--per-node` 增加 100 上限保护。OpenAlex 的 `per_page` 最大 100，超过会直接报错

### 说明

- 实测：免费 key 为**日额度 $1**，按请求计费（列表/单篇 $0.0001，检索 $0.001），约合 1 万次列表或 1000 次检索。个人跑一个题目够用
- 实测：不带 key 时 `per_second_limits.all_requests` 受限，且 **cursor paging 超过第一页必须有 key**。这条把 key 从「提速选项」变成长期使用的硬性要求
- 新注册账号前 $1 有节奏限制（每 5 分钟最多 $0.10，约 50 分钟后解除）。刚拿到 key 就跑大批量会撞 429，属正常现象

## [1.2.0] - 2026-12-10

### 新增

- `ARCHITECTURE.md`：双线架构说明。讲清哪三样东西不变（阶段、`done_when`、交接文件）、哪三样可换（工具、通道、线路），以及两条线在哪里分叉、哪里汇合
- `flow.yml` 顶部增加 `lines` 段，定义 `free` 与 `paid` 两条线的要求、自动化程度和能力折损；每个阶段的 `tools` 改为 `tools.free` / `tools.paid` 两个子列表
- `flow.yml` 每个工具增加 `channel` 字段，取值 `mcp` / `api` / `script` / `manual`，说明它怎么接入
- `handoff.md` 增加「第 0 份文件：line」——线路记录文件，让续跑不必每次重问
- `handoff.md` 增加「两条线共用同一份文件」——规定免费线填 `stance` 必须在 `evidence` 列写明判断依据，下游按「摘要推测」字样识别低置信度
- `SKILL.md` 增加「第 0 步：定线（每轮必做）」——用户未指定线路时必须先问，不得先跑

### 变更

- `flow.yml` 结构版本升到 2。`stages[].id`、`order`、`done_when`、`handoff` 全部未动，属于工具层变更，不触发流程版本升级
- `README.md` 增加「两条线」一节，目录树补 `ARCHITECTURE.md`

### 说明

- 分双线的理由：课堂指定的五个工具里，Scite 的 citation statement 分类、Elicit 的全文抽取、Undermind 的语义检索都要订阅，一次课程作业为此买三份不划算。假装它们免费，等于让流程对大多数人不可用
- 免费线的实质不是"更自动"，而是"零成本 + 部分环节降级"。第 3 阶段是硬卡点：开放数据只有"谁引用了它"，没有"怎么引用它"，`stance` 只能靠模型读摘要猜，必须人工抽检
- 付费线的自动化程度反而可能更高，因为 Scite 与 Elicit 都有官方 MCP，第 3、4 阶段可机器直接调。花钱买的是独家数据与判断质量
- 两条线共用交接文件格式是刻意设计，代价小、收益大：可以中途换线、可以混着跑、可以两人协作。最省钱的组合是免费线跑 1、4、5，只在第 3 阶段付费一次
- 实测记录：OpenAlex 免 key 连续查询十几篇即返回 429，`paper-search-mcp` 文档亦确认需 key 才能把日额度提高 10 倍；某篇 Nature 论文的 `abstract_inverted_index` 返回空，说明部分出版商会屏蔽摘要
- 待核：课堂工具 `ScienceSpace` 的名字转写存疑，GitHub 上无对应官方项目，功能描述与 `SciSpace` 吻合，而 SciSpace 无开放 API。`flow.yml` 中两名并列，使用时需与授课人确认

## [1.1.0] - 2026-12-09

### 新增

- `handoff.md`：五个阶段的交接文件规范。每阶段一份文件，写明谁产生、最小格式、校验规则、缺文件时的操作单。目的是让工具退成"数据来源"，流程不依赖任何具体网站
- `SKILL.md`：当 skill 用时的入口，含三条硬约束（不编文献、不替人下判断、每阶段报跑通状态）
- `scripts/build_matrix.py`：阶段 4 从 BibTeX 拉 OpenAlex 元数据，生成矩阵骨架，分析列留空
- `scripts/expand.py`：阶段 5 沿引文双向遍历，走 OpenAlex 的 `referenced_works` 与 `cited_by_api_url`
- `flow.yml` 每个阶段增加 `handoff` 字段，指向该阶段的交接文件

### 说明

- 第 4、5 阶段不再必须依赖 Elicit 和 Research Rabbit。批量抽字段和双向遍历用开放接口几十行脚本即可，且可重复、可存版本。两家仍留在 `flow.yml` 的 tools 列表里，作为有图形界面时的选择
- Semantic Scholar 的 Graph API 字段更细，但免 key 限速严（实测容易 429），脚本默认走 OpenAlex
- 第 1、2、3 阶段仍是半自动：检索、整库对话、citation statement 属各家独家数据，无开放接口，只能人工导出

## [1.0.0] - 2026-12-09

### 新增

- 五阶段流程：找漏 → 建库 → 验证据 → 结构化 → 扩展，见 `flow.md`
- `flow.yml`：阶段与工具的机器可读定义，换工具只改这一处
- 五个阶段的提示词模板，见 `prompts/`
- 三个模板：文献矩阵表、选题卡、综述骨架，见 `templates/`
- `AGENTS.md`：给 AI 助手的入口说明
- `UPSTREAM.md`：fork 之后的同步策略与断开时机

### 说明

- 初始工具选型：Undermind（找漏）、ScienceSpace（建库）、Scite（验证据）、Elicit（结构化）、Research Rabbit（扩展）。每个都在 `flow.yml` 里标了平替和替换触发条件。
- 工具的最后核验时间：2026-12。定价与免费额度变动频繁，接手时请自行复核。
