# ai-lit-flow

一套用 AI 工具做文献综述的流程。五个阶段，每个阶段有可复制的指令、可填的模板、和一条"算不算跑通"的判定标准。

**它同时是一份科研方法参考手册。** 做别的科研任务（改题目、写综述、审稿回复、基金本子）时，不必从头跑五阶段——直接翻 `METHODS.md`，借用其中一节（换对象/换角度/换立场、三张表、反对文献正反互用、空跑判定、分步优先）即可。

不是工具清单，也不是教程。工具半年会换一次，判断标准不会。所以这里存的是流程和判定标准，工具写在配置文件里，随时可以替换。

## 五个阶段

| # | 阶段 | 要回答的问题 | 产出 | 算跑通的标准 |
|---|---|---|---|---|
| 1 | 找漏 | 这个题目里，别人没验过的那一小块是什么 | 一句能被证伪的缺口陈述 | 能说出 A 与 B 之间的哪条机制没人验证过，**且**说清这个"没人做过"是怎么排除掉的（查了哪个库、该库覆盖够不够、哪几组零结果是检索式太严的假零） |
| 2 | 建库 | 我手上这批文献够不够、准不准 | 一个可以对话的文献库 | 库里每篇都能回答"它反对谁" |
| 3 | 验证据 | 我这个论断，有没有人拿证据打过它 | 引文存在性表 + 论点支持表 + 存活下来的论断 | 两张表分开做完（先核文献真实存在，再判支持/反对）；能引出至少一篇明确攻击该论断的文献；确实没有时，须记录已检篇数与 `competing` 条数 |
| 4 | 结构化 | 别人在这个论点上用了哪几类证据 | 文献矩阵表（含"局限"列） | 每一列都有内容，且能指出哪几个格子是空的（空格即缺口）；**局限列已填** |
| 5 | 扩展 | 这个问题前后还有谁做过 | 引用族谱 + 研究地图 + 新文献周报 | 在非 suspect 节点里出现一篇你原本不知道、但读完觉得必须引的文献 |

顺序不能乱。第 3 步攻击的是第 1 步的缺口陈述，第 4 步填的矩阵来自第 2 步的库。跳步会得到一堆看着像结论的东西。

**分阶段跑，不一次跑完。** 每阶段产出交接文件后停下，报 `done_when` 对照结果，等确认再进下一阶段。理由和例外见 `flow.yml` 的 `execution`。

## 两层工具：原生优先，脚本备选

同一套阶段，工具分两层。**默认先用 primary，不够再降级**：

| 层 | 用什么 | 什么时候用 |
|---|---|---|
| **primary**（优先） | WorkBuddy 原生：`deep-research`、`cnki-retrieval`、飞书知识库、`academic-citation-verification`、`academic-research-cn`、`lit-review-shaper`、`nature-paper-xray`、`research-map-generation`、`hf-papers-research-discovery` | 默认。装了就直接用 |
| **fallback**（备选） | 仓库自带：paper-search-mcp、Zotero、OpenAlex、四个脚本；付费工具 Undermind / Scite / Elicit | primary 缺能力（无账号、无接口、结果不够）时才降级 |

primary 能完成就不叠加 fallback；降级要写清"为什么降级"。fallback 内部再分免费线和付费线，见 `ARCHITECTURE.md`。

两层产出的交接文件格式完全一样，所以**可以中途换层、可以混着跑**，已完成的阶段不重做。

## 怎么拿走

三种方式，区别在于你想不想跟上游保持联系。

**推荐：Use this template**

本仓库已标记为 template。点页面上的绿色 `Use this template` → `Create a new repository`，你会得到一个**全新历史**的仓库，第一次提交就是你自己。适合"我要按自己的情况改，不打算跟上游同步"。

**备选：Fork**

保留了与上游的关系，以后可以用 `git fetch upstream` 拉取我的更新。代价是仓库会带 `forked from` 标记，且公开仓库 fork 过来默认也是公开的。适合"我想持续吸收上游变化"。

**最省事：Download ZIP**

彻底脱钩。失去版本管理，改坏了没法回退。除非你只是想看一眼，否则不建议。

## 拿走之后：先上手，再改三件事

**不知道从哪开始？** 把 `ONBOARDING.md` 发给你的 AI 助手，说"读这份文档，帮我配置"，它会一项一项引导你把 key、邮箱、MCP、Zotero 换成你自己的；你想自己查也直接打开那份文件，第二节是「私人信息替换对照表」，第五节是「验收清单」。想先扫一眼本机缺什么，跑 `python scripts/check_setup.py`——只读，不打印 key。全套免费线配置零成本，只有 Python 3.8+ 是硬门槛。

然后下面三处要按你的条件改，否则跑不动。

**1. 换掉你用不了的工具**（改 `flow.yml`）

每个阶段下面有 `tools.primary` 和 `tools.fallback` 两层，`fallback` 里再分 `free` / `paid`。用不了的条目删掉即可，`channel` 字段说明它怎么接入（`skill` / `mcp` / `api` / `script` / `manual`）。规则只有一条：**换工具不换阶段**。第 1 阶段永远是"找漏"，用什么找由你决定。

改完在 `CHANGELOG.md` 记一行，写清换了什么、为什么换。半年后你会感谢自己。

**2. 按你的学科改模板**（改 `templates/`）

`literature-matrix.csv` 的列是按实验研究设计的（自变量、因变量、样本、效应量）。如果你的研究对象是文本、档案、田野调查，这几列不适用，换成你的。

改列时先回到 `01-gap.md`：缺口陈述里的自变量 A 必须在矩阵里有一列能记录，否则填完矩阵才发现缺口在表上没有格子。`build_matrix.py --add-column music_alignment` 可以把这样的列补进去（可重复给），新列全空是正常结果。

做中文题目的话，还要改 `scripts/zh_harvest.py` 的 ISSN 白名单——把你这个领域的几本核心刊的 ISSN 填进去，`--issns 0439-755X,1671-3710` 这样。白名单是这套中文方案里唯一需要你手工维护的东西，也是最该维护的：它决定"可信度 A"覆盖哪些刊。

**3. 从 `notes/` 开始积累**（不用改，直接用）

`notes/` 是本地目录，已被 `.gitignore` 排除，不会推到远程。每跑一个题目在里面建一个文件夹，放缺口陈述、库体检报告、攻击清单、矩阵表。积累到第三个题目时，你会自己发现这套流程哪一步对你不合适——那时候再来改 `flow.yml`，比现在凭想象改准确得多。

## 参考样例

`examples/` 里有两套**真实跑完**的五阶段产物（脱敏过），一份是最简形态，一份是补全后的完整形态，都附逐阶段对照 `done_when` 的 `REPORT.md`。第一次跑不确定每个交接文件该写多细，先照着它看。它们是历史练习产物、格式参考，**不是研究结论**；细节和脱敏规则写在 `examples/README.md`。

## 当 skill 或脚本用

这套东西有三种用法，看你有多少要交给机器。

**一、当文档读。** 打开 `flow.md`，照着做。适合第一次跑，或者只想借用判断标准。

**二、当 skill 用。** 把整个目录放进 AI 助手的技能目录（例如 `~/.workbuddy/skills/ai-lit-flow/`），它会读 `SKILL.md` 和 `flow.yml`，按阶段推进。

说一句「按 ai-lit-flow 跑，题目是 XXX」就行。它默认用 primary 层（WorkBuddy 原生 skill），不够才降级到仓库脚本。然后**一次只跑一个阶段**：产出交接文件、报 `done_when` 对照结果，停下等你确认，你说继续才进下一阶段。每阶段先找交接文件：文件在就干活，不在就给你一句精确的人工操作单——去哪个站、输入什么、导出什么、存哪。它不会替你去点网站按钮，因为那几个站没有开放写接口。

**三、当脚本用。** 第 4、5 阶段不需要订阅任何服务：

```bash
python scripts/build_matrix.py notes/题目/02-library.bib --out notes/题目/04-matrix.csv
python scripts/expand.py 10.xxxx/xxxxx --depth 2 --out notes/题目/05-family.json
```

`expand.py` 走 OpenAlex 的 `referenced_works` 和 `cited_by_api_url`，双向各两代。输出里 `suspect_summary` 分方向给出 `total/suspect/clean/ratio/clean_gen2`：判定看**干净子图**，跨学科题目的 suspect 天然高，不要用它当质量分数（旧版"总数超 40% 换种子"的规则已废弃）。

**做中文题目的话**，还有第三个脚本，把中文题录和"待取全文清单"一起出：

```bash
python scripts/zh_harvest.py --issns 0439-755X,1671-3710 \
    --years 2015-2026 --keywords 音乐,music,节奏,rhythm \
    --out notes/题目/zh.bib
```

ISSN 是唯一可靠的刊标识——按中文刊名查会撞到同名杂刊，脚本对无 ISSN 的源直接跳过。**关键词要中英都给**：中文期刊在 OpenAlex 里大多存的是英文译名（实测《心理学报》只有 11% 的题名含中文）。关键词模式务必用双词表交集，单词表 OR 的噪声大到不能用：

```bash
python scripts/zh_harvest.py --mode keyword \
  --keyword-groups "古诗词,诗词,古诗|音乐,配乐,吟诵,记忆" \
  --no-oa --out notes/题目/zh.bib
```

实测单词表 OR 命中 1198 条里 1082 条是 C 级，还混进"诗乐氏洗手法"这类同名误命中；双词表要求每表至少命中一词、表间 AND，能把只沾一个词的挡掉。OA 链接查询**默认关闭**（1200 条要 8 分钟以上），要全文直链再加 `--with-oa`。产物 `zh.bib` 并进 `02-library.bib`，`zh.todo.csv` 里 `need_fulltext=是` 的还得人去机构库取。CNKI / 万方没有开放接口，这个脚本只覆盖被 OpenAlex 收录的那部分。

**要把 bib 灌进本机 Zotero**，还有第四个脚本：

```bash
python scripts/zotero_ingest.py notes/题目/02-library.bib --dry-run   # 先看计划
python scripts/zotero_ingest.py notes/题目/02-library.bib             # 真灌
```

它做两件事：把条目写进 Zotero，然后**让 Zotero 自己去查有没有合法的开放获取全文，有就下载并挂到条目上**。前提只有一条——Zotero 桌面版开着，不需要账号、不需要 Web API key。库里已存在的条目按 DOI 和题名跳过，不会灌重。

代价写在明处：**只有 OA 版能自动拿到**（PLOS、Frontiers、arXiv 托管版、机构库这类）。付费墙文献解析器也会说"有链接"，但下载会失败，脚本把它记进 `zotero-report.csv` 的 `failed` 行，附一句"多半是付费墙"。那批只能你带机构登录态用浏览器 Connector 点，脚本替不了。速度也别期待：实测每篇约 18 秒（付费墙重试更慢），31 篇约 9 分钟——文档早期写的"30–60 秒/篇"是估算，别按它排计划。

建议配一个免费的 OpenAlex API key（$1/天）。不配也能跑，但**没有 key 无法翻页**，大批量遍历会撞 429。key 放环境变量 `OPENALEX_API_KEY`，或写进仓库根的 `.env`（已被 `.gitignore` 排除），脚本会自动读——两个脚本都认 `OPENALEX_API_KEY` 和 `PAPER_SEARCH_MCP_OPENALEX_API_KEY` 两个名字。

申请地址：https://openalex.org/settings/api

第 1、2、3 阶段绕不开网站：检索本身、整库对话、citation statement 都是各家独有的数据，没有开放接口。这三步的做法是**导出成文件交给脚本**，不是让脚本去模拟人点页面。

## 目录

```
.
├─ ONBOARDING.md            上手说明书：把私人配置换成你自己的，人读 + AI 引导两用
├─ METHODS.md               科研方法速查：可脱离五阶段单独复用的方法论
├─ ARCHITECTURE.md          两层工具架构：哪些不变、哪些可换、primary 与 fallback 怎么分
├─ SKILL.md                 当 skill 用时的入口（工具层选择、五阶段行为约定与硬约束）
├─ flow.md                  五阶段的完整说明（主文档，只有这一篇长文）
├─ flow.yml                 阶段与工具的配置，换工具改这里
├─ handoff.md               交接文件的格式规范：谁产生、长什么样、怎么校验（阶段 3 有两份）
├─ AGENTS.md                给 AI 助手的入口说明
├─ prompts/                 每个阶段一份可直接复制的指令
│  ├─ 1-gap.md
│  ├─ 2-library.md
│  ├─ 3-evidence.md
│  ├─ 4-matrix.md
│  └─ 5-expand.md
├─ scripts/                 能直接跑的脚本，只依赖 Python 3.8+
│  ├─ build_matrix.py       阶段 4：从 BibTeX 生成矩阵骨架
│  ├─ expand.py             阶段 5：沿引文双向遍历两代
│  ├─ zh_harvest.py         中文题录采集：BibTeX + 待取全文清单
│  ├─ zotero_ingest.py      把 BibTeX 灌进本机 Zotero，并自动挂 OA 全文
│  ├─ check_setup.py        上手自检：扫一遍配置缺什么，不打印 key
│  └─ make_examples.py      把跑通产物脱敏成 examples/ 样例（维护用）
├─ templates/
│  ├─ literature-matrix.csv 文献矩阵表
│  ├─ topic-card.md         选题卡
│  └─ review-skeleton.md    综述骨架
├─ examples/                两套跑通的参考样例（脱敏，只读；见 examples/README.md）
├─ notes/                   你的工作区，默认留空
├─ UPSTREAM.md              fork 之后怎么跟上游、什么时候该断开
├─ CHANGELOG.md
└─ LICENSE
```

`notes/` 是你的。每跑一个题目，在里面建一个文件夹，放缺口陈述、库截图、矩阵表、族谱。这个目录本身不属于流程，属于你的积累。

## 版本约定

- `v1.x.x` — 补提示词、修错字、换工具。跟随上游同步是安全的
- `v2.0.0` — 阶段增删或顺序变化。跟上游同步需要重新读 `flow.md`
- `CHANGELOG.md` 记录每一处工具变更和原因

## 一个前提

这套流程解决的是"该做什么、按什么顺序做、做到什么程度算做完"。它不解决"这个领域有哪些经典文献"，也不解决"你的选题好不好"。

第 3 阶段之后的所有结论，都要人自己验一遍。AI 说"这里有个缺口"，多半只是它没搜到，不等于真没人做。

## 出处

这套流程整理自一次论文写作方法课的讨论，后续按实际使用情况做了调整。工具的选型会过时，阶段划分和判定标准是这套东西里相对稳定的部分。

## 许可

文字与模板：CC BY 4.0 — 可自由使用、修改、商用，保留署名即可。

`LICENSE` 里是可读摘要，具有约束力的是 [官方全文](https://creativecommons.org/licenses/by/4.0/legalcode.zh-hans)。所以 GitHub 侧会显示 `NOASSERTION` 而不是 `CC-BY-4.0`——它按官方全文做匹配，摘要版认不出来。不影响授权，介意的话把 `LICENSE` 换成官网下载的 legalcode 全文即可。
