# 上手指南：把你拿到的仓库变成能跑的

这份文档有两个读者。

- **你**：刚拿到仓库，照着配一遍。以后忘了某个 key 填在哪、某个开关在哪开，回来看第二节「私人信息替换对照表」和第五节「验收清单」就够。
- **AI 助手**：用户把整个仓库目录发给你、或说"帮我配置/我刚拿到这个"，你按第一节的 SOP 一项一项引导，**一次只问一件事**。不要一次把十几项配置全倒给用户，也不要替他申请账号。

**跨平台**：四个脚本是纯 Python 标准库，Windows / macOS / Linux 都能跑，不用改代码。配置步骤两边一致，只有两个命令名差异——macOS 用 `python3`（Windows 用 `python` 或 `py -3`），GUI 客户端找不到 `uvx` 时 macOS 用 `which uvx`、Windows 用 `where uvx` 取绝对路径。文中 Windows / macOS 专属处都已标注。

读完之后回到 `README.md`「怎么拿走」决定要不要跟上游保持联系，再按 `SKILL.md` 第 0 步选工具层开跑。

---

## 一、给 AI 助手：首次使用引导 SOP

### 什么时候触发

满足任意一条就走这套 SOP：

- 用户说"我刚拿到这仓库""帮我配一下""怎么开始用"
- 用户要开新题目，但 `notes/` 下没有任何题目目录（说明从没跑过）
- 用户问"API 怎么弄""key 填哪""Zotero 要装吗"

用户在正常跑某个题目时**不要**触发——那是 `SKILL.md` 的五阶段流程，两回事。

### 按顺序做，一次一步

**第 0 步 · 选工具层。** 默认走 primary（WorkBuddy 原生 skill），不需要问。只有当用户明确说"用仓库脚本/别用原生工具"或 primary 缺能力要降级时，才确认走免费还是付费（原文在 `SKILL.md` 第 0 步）。primary 层只要装了 skill 就能用，不必配 key；免费线配第三节，付费线配第四节。

**第 1 步 · 跑自检，把结果说成人话。** 执行：

```bash
python scripts/check_setup.py
```

脚本只报"已配/未配/可选"，不会打印任何 key 的内容。把输出翻成一段话，比如"Python 有了；OpenAlex key 没填，这个建议配；Zotero 没连上，这个你后面要挂全文时会用到"。**不要**把整份输出原样贴给用户了事。

**第 2 步 · 按缺失项引导，一次一项。** 顺序固定：Python → OpenAlex key → Zotero → MCP →（可选）Unpaywall 邮箱 →（可选）付费线。每项的引导话术、申请地址、验证方法都在第三节。挑当前第一个缺失项，只讲这一项。用户说"跳过"就记一句"跳过 X，需要时再回来配"，然后进下一项，不要反复劝。

**第 3 步 · 配完立刻验。** 每一节末尾都有验证动作。验不过就当场解决，别攒到最后。尤其 Zotero 的本机 API 开关——很多人以为装完就好了，没开开关脚本会一直连不上。

**第 4 步 · 过验收清单。** 第五节逐条对照，明确说哪些就绪、哪些是"用户主动跳过"、哪些还没配。

**第 5 步 · 记一笔。** 用户愿意的话，写一份 `notes/_setup.md`，记下当前线路、配了哪些、哪些跳过、日期。**不要**把 key 本身写进去——只记"已配置"。

### 引导时的四条规矩

1. **不替用户申请。** 所有 key、账号、订阅都要用户本人操作。你负责给准确地址和步骤，不负责点"同意条款"。
2. **不编造配置。** 不确定某个 MCP 的参数长什么样，就说"按它官方文档接"，不要猜一个 `args` 数组出来。这个仓库里确定可用的配置写在第三节 3.4，照抄即可。
3. **用户说跳过就跳过。** 免费线里只有 Python 是硬门槛，其余都能后补。别把可选说成必填。
4. **不碰私人的东西。** 不要读取、打印、上传用户已有的 key 内容。自检脚本的设计已经避开了这一点，你也别绕过它去 `cat .env`。

---

## 二、私人信息替换对照表

这套流程是按作者本机的条件写的。下面这些东西**全是私人的**，换到你手里要改成自己的。第一列是"文档/配置里可能出现的值"，第二列是"你该换成什么"。

| 私人项 | 出现了什么 | 换成你的什么 | 在哪换 | 不换的后果 |
|---|---|---|---|---|
| OpenAlex API key | `OPENALEX_API_KEY=` 空值，或某个已填的 key | 你自己申请的 | 环境变量，或 `~/.config/paper-search-mcp/.env`，或仓库根 `.env` | 能跑但额度小、无法翻页，大批量检索会撞 429 |
| Unpaywall 邮箱 | `PAPER_SEARCH_MCP_UNPAYWALL_EMAIL=` | 你常用的邮箱 | 同上 | 该源不启用，少一个找 OA 全文的渠道 |
| 其余数据源 key | `PAPER_SEARCH_MCP_CORE_API_KEY=` 等空值 | 按需申请 | 同上 | 对应源匿名限流，不是必需 |
| MCP 里的 `uvx` 路径 | 某个绝对路径如 `C:\Users\<某人>\.local\bin\uvx.exe` | 你自己机器上的 `uvx`（能直接写 `uvx` 就写 `uvx`） | 你的 AI 客户端的 MCP 配置文件 | 客户端找不到命令，工具全部不可用 |
| Zotero 数据目录 | 任何 `D:\...`、`/Users/...` 形式的路径 | 你想放的位置 | Zotero 设置 → 高级 → 文件和文件夹 | 不影响脚本，但库会长在你不想放的地方 |
| Zotero 本机 API 开关 | 默认关闭 | 打开 | Zotero 设置 → 高级 → 本机 API | 灌库脚本连不上 Zotero |
| 中文刊 ISSN 白名单 | 文档示例里的 `0439-755X,1671-3710` | 你学科核心刊的 ISSN | `scripts/zh_harvest.py` 的 `DEFAULT_ISSN`；或每次命令行 `--issns` | 中文侧可信度 A 覆盖不到你的领域 |
| 矩阵表的列 | 按实验研究设计的列（自变量、因变量、效应量） | 你学科的维度 | `templates/literature-matrix.csv`，或用 `build_matrix.py --add-column` | 填完矩阵发现缺口变量在表上没有格子 |
| 工具清单 | `flow.yml` 里 primary / fallback 两层工具 | 你实际能用的 | `flow.yml` 的 `tools.primary` / `tools.fallback` | 照着调一个你没装的工具，卡死 |
| 工作目录 | `notes/<题目>/` | 不用换，直接建 | 本地 `notes/` | — |
| 两套参考样例 | `examples/` | 不用换，只读 | — | — |

**反过来的方向也要守住**：你的 key、邮箱、本机路径、`notes/` 里的真实选题，**不要**提交到任何公开仓库。`.gitignore` 已经排除了 `.env`、`*.token`、`notes/*`（只留 `notes/README.md`）。详见第七节。

---

## 三、免费线配置（零成本，推荐先跑这条）

### 3.1 Python 3.8+

四个脚本只依赖标准库，不需要 `pip install`。确认能用：

```bash
python --version
```

看到 3.8 或更高就行。命令名按系统来：

- **macOS / Linux**：macOS 自带 Python 3，通常叫 `python3`。`python` 若指向旧的 Python 2 或不识别，全程用 `python3`（`python3 --version`、后面所有 `python scripts/...` 换成 `python3 scripts/...`）。
- **Windows**：`python` 不识别时用 `py -3`，后续命令相应换成 `py -3`。

四个脚本只用标准库，跨平台不需要改代码。

### 3.2 OpenAlex API key（建议配，不配也能跑）

1. 打开 https://openalex.org/settings/api
2. 用邮箱注册/登录，页面直接显示 key，复制下来
3. 二选一放好：
   - 写进仓库根目录的 `.env`：`OPENALEX_API_KEY=你的key`
   - 或写进 `~/.config/paper-search-mcp/.env`（和 MCP 的其他凭据放一起）

脚本按这个顺序找 key：环境变量 `OPENALEX_API_KEY` → 环境变量 `PAPER_SEARCH_MCP_OPENALEX_API_KEY` → 仓库根 `.env` → `~/.config/paper-search-mcp/.env`。找不到会打一行警告然后继续跑，但**没有 key 无法翻页**，`expand.py` 遍历两代时会撞 429。

验证：

```bash
curl "https://api.openalex.org/works?per-page=1&api_key=你的key"
```

返回一段 JSON 就通了。**注意**：这个 key 只对 `scripts/` 下两个脚本生效（`expand.py`、`build_matrix.py`），从 MCP 调 OpenAlex 依然是匿名额度——那是上游包的设计，不是你配错了。详见 `ARCHITECTURE.md`「免费线要申请的凭据」。

### 3.3 Unpaywall 邮箱（可选）

找 OA 全文直链用，填了才启用这个源。`zh_harvest.py --with-oa` 和 paper-search-mcp 都读它。

1. 打开 https://unpaywall.org/products/api，按页面说明注册（同样是免费的）
2. 在配置文件里写 `PAPER_SEARCH_MCP_UNPAYWALL_EMAIL=你的邮箱`

其余三个可选源，按需申请，申请地址在 `ARCHITECTURE.md`「免费线要申请的凭据」表格里：CORE、Semantic Scholar、DOAJ。都不填也能跑主线。

### 3.4 两个 MCP 工具

这两个提供"检索"和"操作 Zotero"的能力。先确认你的 AI 客户端支持 MCP（WorkBuddy / Claude Desktop / Cursor 都支持），然后找到它的 MCP 配置文件——WorkBuddy 是 `~/.workbuddy/mcp.json`，其他客户端看各自文档。把下面两个条目**合并**进 `mcpServers`（不要覆盖已有条目）：

```json
{
  "mcpServers": {
    "paper-search-mcp": {
      "command": "uvx",
      "args": ["--with", "mcp<2", "paper-search-mcp"]
    },
    "zotero-mcp": {
      "command": "uvx",
      "args": ["zotero-mcp-server"],
      "env": { "ZOTERO_LOCAL": "true" }
    }
  }
}
```

两个必须照抄的点：

- **`--with "mcp<2"` 不能省。** paper-search-mcp 0.1.4 需要 mcp 1.x，直接 `uvx paper-search-mcp` 会报 `No module named 'mcp.server.fastmcp'`。
- **`ZOTERO_LOCAL=true` 不能省。** 否则 zotero-mcp 会去找 Web API key，而这套流程走的是本机连接器，不需要 key。

先确认 `uvx` 能用（`uvx --version`）。

**装 uv**（两个 MCP 都靠它拉起，没装先装）：

- macOS / Linux：`brew install uv`，或按官方脚本 `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Windows：`winget install astral-sh.uv`，或同一个官方脚本的 PowerShell 版

**macOS 上一个高频坑**：终端里 `uvx` 能用，但 Claude Desktop / WorkBuddy 这类 GUI 客户端从 Finder 启动时读不到 shell 的 PATH，报"找不到命令"。解法是把 `command` 换成绝对路径——先 `which uvx` 拿到路径（Apple Silicon 常见 `/opt/homebrew/bin/uvx`，Intel 常见 `/usr/local/bin/uvx`），填进配置，例如 `"command": "/opt/homebrew/bin/uvx"`。Windows 同理，报找不到时用 `where uvx` 的结果替换。

配完重启客户端，确认工具列表里出现 `paper-search-mcp` 和 `zotero-mcp`。

### 3.5 Zotero 桌面版

只在你要"建库、挂全文"时需要；只做找漏和矩阵分析可以跳过。

1. 装 Zotero 桌面版：https://www.zotero.org/download/
2. 打开 Zotero → 设置 → 高级 → 找到**本机 API**（Local API），勾上"允许其他应用与本通信"。**这一步最容易漏**，不勾的话脚本连不上。
3. 数据目录想放别处：设置 → 高级 → 文件和文件夹 → 改路径。改完 Zotero 会问是否迁移已有数据。
4. 想让付费墙全文也能自动挂：再装浏览器插件 Zotero Connector，它带着你浏览器的机构登录态，能拿脚本拿不到的 PDF。这一步是手动点，脚本替不了。
5. **保持 Zotero 运行**——脚本靠它本机的 23119 端口写库，关了就断。macOS 上 Zotero 是标准 `.app`，装到"应用程序"文件夹即可，本机 API 与 Windows 版行为一致；首次启动若被 Gatekeeper 拦，右键 → 打开。Connector 装 Chrome/Safari 版都行。

验证（Zotero 开着时）：

```bash
curl "http://127.0.0.1:23119/api/users/0/items?limit=1"
```

返回 `[]` 或一段 JSON 就是通了。注意本机 API 是**只读**的 `/api/`；脚本写库走的是 `/connector/` 通道，不需要账号或 key，这一点和常见说法相反，详见 `ARCHITECTURE.md` 末节。

### 3.6 免费线验收

```bash
python scripts/check_setup.py            # 一项总检
python scripts/zh_harvest.py --help       # 脚本能跑
python scripts/zotero_ingest.py <任一.bib> --dry-run   # 可选：先看灌库计划，不写入
```

---

## 四、付费线配置（可选，按你订阅了什么配）

付费线的工具没有开放写接口，本仓库**不替你操作网站**，也不内置它们的 MCP 配置——因为各家的接入方式会变，写死在这里半年就过期。原则：

- 你订阅了哪个工具，就去它的官方文档找 MCP 接入方式，接到你的 AI 客户端。
- 接好后打开 `flow.yml`，把没订阅的工具从 `tools.fallback.paid` 里删掉，**别改 `stages` 的结构**。
- 默认先用 `tools.primary`（原生 skill）；primary 缺能力才降级 fallback。降级时写清原因。

最省事的组合：primary 跑阶段 1、2、4、5（原生 skill 能承担），只在某阶段 primary 缺中文库或引文语境时降级 fallback。详见 `ARCHITECTURE.md`「两层工具的定义」。

---

## 五、验收清单

全部就绪再开跑。AI 引导时逐条念，每条明确说"就绪 / 用户跳过 / 未配"。

- [ ] `python --version` ≥ 3.8
- [ ] 线路已定，`notes/<题目>/line` 写了 `free` 或 `paid`
- [ ] （免费线）OpenAlex key 已填，或用户明确选择不配并接受 429
- [ ] （免费线）两个 MCP 出现在客户端工具列表，`--with mcp<2` 和 `ZOTERO_LOCAL=true` 都在
- [ ] （需要建库时）Zotero 开着、本机 API 开关已勾、curl 23119 通
- [ ] （做中文题时）ISSN 白名单换成了本学科的刊
- [ ] （做矩阵时）模板列能承载 `01-gap.md` 里的自变量
- [ ] （付费线）已订阅的工具有 MCP、未订阅的已从 `flow.yml` 删掉
- [ ] 明白 `notes/` 不入库、key 不提交

---

## 六、常见坑（都踩过）

| 现象 | 原因 | 解法 |
|---|---|---|
| `No module named 'mcp.server.fastmcp'` | `uvx paper-search-mcp` 少了版本约束 | 加 `--with "mcp<2"` |
| 灌库脚本连不上 Zotero | Zotero 没开，或本机 API 开关没勾 | 打开 Zotero，设置 → 高级 → 本机 API 勾上 |
| HTTP 403 | 本机 API 没开，或请求打到了 `/api/` 的写操作 | 写库必须走 `/connector/`，脚本已经处理；检查开关 |
| key 填了还是 429 | 从 MCP 调 OpenAlex 是匿名的，key 只认脚本 | 大批量遍历改用 `scripts/expand.py` |
| `saveSingleFile` 一直报 `SESSION_ID_NOT_PROVIDED` | 上游 multipart 分支不读 sessionID | 别用这个接口，走 `saveAttachmentFromResolver` |
| 付费墙文献挂全文失败 | 解析器不带机构登录态 | 用浏览器 Connector 手动点，脚本记 `failed` 是正常的 |
| 中文检索全是无关文献 | 单词表 OR，摘要里沾一个词就命中 | 用双词表 `--keyword-groups "主题词表\|方法词表"` |
| 按中文刊名查撞到同名杂刊 | OpenAlex 里刊名不可靠 | 必须用 `--issns` 给 ISSN 白名单 |
| `expand.py` 一堆 suspect | 跨学科引用被学科标签误判 | 看 `suspect_summary` 的干净子图，旧版 40% 阈值已废弃 |
| `git push` 报 DNS / connectex | 本机网络问题 | 配代理或换 SSH，不是仓库的问题 |
| （macOS）`python: command not found` 或 Python 2 | 系统没把 `python` 指向 Python 3 | 全程用 `python3 scripts/...` |
| （macOS）终端 `uvx` 能用，GUI 客户端报找不到 | GUI 从 Finder 启动读不到 shell 的 PATH | `which uvx` 拿绝对路径填进 MCP 的 `command`，如 `/opt/homebrew/bin/uvx` |
| （macOS）脚本终端能跑、AI 客户端里跑不了 | 客户端工作目录不对，相对路径找不到 `.env` | 确认客户端项目目录指到仓库根，或把 key 设成环境变量 |

---

## 七、隐私边界

这个仓库要分享出去，所以有两条硬规矩：

1. **私人的东西只留在本地**：key、邮箱、本机路径、Zotero 库、真实选题、你跑出来的 `notes/`。`.gitignore` 已排除 `.env`、`*.token`、`notes/*`。提交前跑一遍 `git status`，确认没有多出来的东西。
2. **样例是脱敏的**：`examples/` 里两套产物已把路径和邮箱换成占位符，选题内容保留是因为那是参考价值的来源。作者声明那是历史练习产物、不是研究结论。**你要更新样例时，按同样规则脱敏再提交**（`scripts/make_examples.py` 记了规则）。

万一 key 误提交过：立刻去对应平台撤销/轮换那把 key，再从 git 历史里清除。改 `.gitignore` 不会抹掉已经进过历史的 key。

---

有疑问先看 `ARCHITECTURE.md`（工具与凭据的架构）和 `flow.md`（五阶段全文）。要把这份文档调出来给 AI 看，直接说"读 ONBOARDING.md，帮我配置"。
