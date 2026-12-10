#!/usr/bin/env python3
"""中文题录采集：把中文期刊的题录捞成 BibTeX，同时生成"待取全文清单"。

为什么单独有这个脚本
--------------------
中文没有"开放接口 + 全文"的通道。CNKI / 万方 / 维普都不提供公开 API，站点
条款也禁止抓取。所以中文侧只能做到题录级：机器出题录，人凭机构订阅取全文。
这个脚本负责前一半，并把"哪些还需要人去取"写成一张清单。

两种模式，可靠性差一个量级
--------------------------
1. 期刊模式（推荐）：给 ISSN 白名单，先拉该刊在年份范围内的全部条目，再在
   本地用关键词做子串匹配。绕开了 OpenAlex 对中文分词差的问题，因为本地匹配
   是精确的。
2. 关键词模式（兜底）：把中文关键词交给 OpenAlex / Crossref 跨库检索。实测
   噪声大——OpenAlex 会把中文词拆碎，Crossref 会混进大量低质量期刊与预印本。
   结果必须逐条看，脚本会给每条打可信度。

用法
----
    # 期刊模式：某几个刊近十年的全部条目，用关键词筛
    python scripts/zh_harvest.py --issns 0439-755X,1671-3710 \\
        --years 2015-2026 --keywords 节奏,时间知觉 --out notes/题目/zh.bib

    # 关键词模式：不知道投哪个刊时先探一下
    python scripts/zh_harvest.py --keywords 音乐训练,节拍 --mode keyword \\
        --years 2015-2026 --out notes/题目/zh.bib

    # 双词表交集（强烈推荐给关键词模式）：先命主题词，再命中方法词
    python scripts/zh_harvest.py --mode keyword \\
        --keyword-groups "古诗词,诗词,古诗|音乐,配乐,吟诵,记忆" \\
        --years 2015-2026 --no-oa --out notes/题目/zh.bib

    # 只认刊名也行，脚本自己去查 ISSN
    python scripts/zh_harvest.py --journals 心理学报,心理科学进展 --keywords 音乐

    # OA 链接默认不查（实测 1200 条要跑 8 分钟以上）；需要时显式打开
    python scripts/zh_harvest.py --with-oa --out notes/题目/zh.bib

输出三个文件（后缀由 --out 决定）：
    zh.bib        BibTeX，可直接并进 02-library.bib
    zh.todo.csv   待取全文清单：doi / 刊名 / 年份 / OA 链接 / 可信度 / 备注
    （终端）       覆盖度报告：每个源命中多少、去重后多少、多少条有 DOI

依赖：Python 3.8+，只用标准库。
"""

import argparse
import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

OA = "https://api.openalex.org"
CR = "https://api.crossref.org"
UPW = "https://api.unpaywall.org/v2"
UA = "ai-lit-flow/1.0 (https://github.com/dongyejia/ai-lit-flow)"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


# ── 凭据 ──────────────────────────────────────────────────────
def load_env(names):
    """按 环境变量 > 仓库 .env > paper-search-mcp 的 .env 顺序找一个值。"""
    for n in names:
        v = os.environ.get(n)
        if v and v.strip():
            return v.strip()
    here = os.path.dirname(os.path.abspath(__file__))
    for p in (os.path.join(here, "..", ".env"),
              os.path.join(os.path.expanduser("~"), ".config", "paper-search-mcp", ".env")):
        try:
            with open(p, encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    k, v = line.split("=", 1)
                    if k.strip() in names:
                        v = v.strip().strip('"').strip("'")
                        if v:
                            return v
        except OSError:
            continue
    return None


# ── HTTP ─────────────────────────────────────────────────────
def get_json(url, tries=3, timeout=40):
    """GET 一个 JSON 端点，429/5xx 退避重试。彻底失败返回 None。"""
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(2 * (i + 1))
                continue
            return None
        except Exception:
            time.sleep(1 + i)
    return None


def with_key(url, key):
    if not key:
        return url
    sep = "&" if "?" in url else "?"
    return f"{url}{sep}api_key={urllib.parse.quote(key)}"


# ── 期刊解析 ──────────────────────────────────────────────────
def resolve_sources(issns, journals, key):
    """把 ISSN / 刊名解析成 OpenAlex source，返回 [{id, name, issn, works_count}]。

    **ISSN 是唯一可靠的标识，刊名不是。** 实测：《心理学报》按刊名查，OpenAlex 返回
    的是一本同名、无 ISSN、只有 144 条记录的杂刊；真正的正刊叫 "Acta Psychologica
    Sinica"（ISSN 0439-755X，2738 条）。所以这里对刊名查询做两道处理——只认刊名
    完全包含查询词的候选，再按"有 ISSN 优先、记录数降序"排序，并且把候选打出来
    让人核对。刊名查不到时明确提示改用 ISSN。
    """
    out, seen = [], set()

    def add(s, origin):
        sid = (s.get("id") or "").rsplit("/", 1)[-1]
        if not sid or sid in seen:
            return
        issn_list = [x for x in (s.get("issn") or []) if x]
        if not issn_list:
            print(f"  [跳过] {origin} 解析到「{s.get('display_name')}」（{s.get('works_count')} 条），"
                  "但它没有 ISSN，极可能是同名杂刊。请改用 --issns 指定")
            return
        seen.add(sid)
        out.append({"id": sid, "name": s.get("display_name"),
                    "issn": ",".join(issn_list),
                    "works_count": s.get("works_count")})

    for issn in issns:
        d = get_json(with_key(f"{OA}/sources?filter=issn:{urllib.parse.quote(issn)}&per-page=5", key))
        for s in (d or {}).get("results") or []:
            add(s, f"ISSN {issn}")

    for name in journals:
        q = urllib.parse.urlencode({"search": name, "per-page": 10})
        d = get_json(with_key(f"{OA}/sources?{q}", key))
        hits = [s for s in ((d or {}).get("results") or [])
                if name in (s.get("display_name") or "")]
        if not hits:
            print(f"  [警告] 刊名没解析到 OpenAlex 源：{name}。改用 --issns 指定")
            continue
        # 有 ISSN 的优先，其次记录数多的（正刊记录数远高于同名杂刊）
        hits.sort(key=lambda s: (bool(s.get("issn")), s.get("works_count") or 0), reverse=True)
        if len(hits) > 1:
            print(f"  刊名「{name}」有 {len(hits)} 个候选，取第一个：")
            for s in hits[:4]:
                print(f"     - {s.get('display_name')} | ISSN {','.join(s.get('issn') or []) or '无'}"
                      f" | {s.get('works_count')} 条")
        add(hits[0], f"刊名「{name}」")
    return out


# ── 拉数据 ───────────────────────────────────────────────────
def brief(w, source="openalex"):
    """统一成一种形状。中文摘要不还原——inverted index 对中文是坏的。"""
    src = ((w.get("primary_location") or {}).get("source") or {})
    authors = []
    for a in (w.get("authorships") or [])[:8]:
        nm = (a.get("author") or {}).get("display_name")
        if nm:
            authors.append(nm)
    return {
        "id": (w.get("id") or "").rsplit("/", 1)[-1],
        "doi": (w.get("doi") or "").replace("https://doi.org/", "") or "",
        "title": (w.get("title") or w.get("display_name") or "").strip(),
        "year": w.get("publication_year"),
        "journal": src.get("display_name") or "",
        "issn": ",".join(src.get("issn") or []),
        "authors": authors,
        "lang": w.get("language") or "",
        "cited_by": w.get("cited_by_count"),
        "source": source,
    }


def match(title, keywords, require_groups=None):
    """本地匹配：中英文都支持，英文不分大小写。

    中文用子串就够了（不需要分词）；英文必须不分大小写，否则 "Music" 匹配不上 "music"。

    require_groups 是「双词表交集」：每个词表至少要命中一个词，且各词表之间取 AND。
    用法：--keyword-groups "古诗词,诗词,古诗|音乐,配乐,吟诵,记忆"
    实测关键词模式用单个 OR 词表时，1198 条里 1082 条是 C 级噪声；加交集后
    "诗乐氏洗手法" 这类只命中"诗乐"、不同时命中主题词的条目会被挡掉。
    """
    t = (title or "").lower()
    if require_groups:
        for group in require_groups:
            if not any(k.lower() in t for k in group):
                return False
        return True
    if not keywords:
        return True
    return any(k.lower() in t for k in keywords)


def fetch_source_works(src, year_from, year_to, cap, key, keywords, require_groups=None):
    """拉一个刊在年份范围内的全部条目，本地按关键词子串过滤。

    这是本脚本最可靠的一条路：OpenAlex 对中文分词差，但"某刊某年的全部条目"
    这个查询不需要分词，拿回来在本地做子串匹配是精确的。

    但有个坑必须防：**中文期刊在 OpenAlex 里的题名常是英文译名**（实测《心理学报》
    2010 年后 2221 条里绝大多数 language=en，题名如 "Different Methods for Testing
    Moderated Mediation Models"）。所以只用中文关键词筛会大量漏检，必须同时给英文
    关键词，并且把题名的语言分布打出来让人自己判断漏了多少。
    """
    filters = [f"primary_location.source.id:{src['id']}"]
    if year_from:
        filters.append(f"from_publication_date:{year_from}-01-01")
    if year_to:
        filters.append(f"to_publication_date:{year_to}-12-31")
    base = (f"{OA}/works?filter={','.join(filters)}&per-page=200"
            "&select=id,doi,title,publication_year,language,authorships,"
            "primary_location,cited_by_count")

    got, cursor, pages = [], "*", 0
    while cursor and (not cap or len(got) < cap):
        url = with_key(f"{base}&cursor={urllib.parse.quote(cursor)}", key)
        d = get_json(url)
        if not d:
            break
        res = d.get("results") or []
        if not res:
            break
        got.extend(brief(w) for w in res)
        cursor = (d.get("meta") or {}).get("next_cursor")
        pages += 1
        if pages == 1 and not key and cursor:
            print(f"     [警告] 没配 OpenAlex key，无法翻页，只取到前 200 条")
            break
        if pages % 5 == 0:
            print(f"     已取 {len(got)} 条…")
        time.sleep(0.12)

    if cap and len(got) >= cap:
        print(f"     [注意] 撞到 --limit {cap}，该刊在年份内可能还有更多条目没扫到")

    # 题名语言分布：判断中文关键词会不会漏检
    zh = sum(1 for g in got if re.search(r"[\u4e00-\u9fff]", g["title"] or ""))
    if got:
        print(f"     题名含中文 {zh}/{len(got)}（{zh * 100 // len(got)}%），其余为英文译名")

    if keywords or require_groups:
        before = len(got)
        got = [g for g in got if match(g["title"], keywords, require_groups)]
        print(f"     关键词筛后 {len(got)} 条（原 {before} 条）")
        if before and len(got) < before * 0.05 and zh < before * 0.2:
            print("     [警告] 该刊题名以英文译名为主，中文关键词会大量漏检——"
                  "务必补英文关键词，或去掉 --keywords 出全量自己看")
    return got


def fetch_keywords(kw, year_from, year_to, limit, key, require_groups=None, use_crossref=True):
    """关键词模式：跨库检索。噪声大，结果必须逐条看。

    注意 `title_and_abstract.search` 会连摘要一起匹配，所以"摘要里顺带提了一句"
    的文章也会命中。实测 "节奏" 能带出《钢结构现场组装流水化生产安全风险辨识》。
    因此这里本地再按**题名**筛一道，只留题名里真的含关键词的。
    """
    out = []
    filters = ['language:zh', f'title_and_abstract.search:"{kw}"']
    if year_from:
        filters.append(f"from_publication_date:{year_from}-01-01")
    if year_to:
        filters.append(f"to_publication_date:{year_to}-12-31")
    q = urllib.parse.urlencode({
        "filter": ",".join(filters), "per-page": min(limit or 100, 200),
        "select": "id,doi,title,publication_year,language,authorships,primary_location,cited_by_count",
    })
    d = get_json(with_key(f"{OA}/works?{q}", key))
    for w in (d or {}).get("results") or []:
        b = brief(w, "openalex-kw")
        if match(b["title"], [kw], require_groups):
            out.append(b)

    if use_crossref:
        q = urllib.parse.urlencode({"query.bibliographic": kw, "rows": min(limit or 50, 100),
                                    "select": "DOI,title,author,container-title,issued,ISSN"})
        d = get_json(f"{CR}/works?{q}")
        for it in ((d or {}).get("message") or {}).get("items") or []:
            title = (it.get("title") or [""])[0].strip()
            if not title or not re.search(r"[\u4e00-\u9fff]", title):
                continue  # Crossref 的中文 query 会返回一堆英文条目
            if not match(title, [kw], require_groups):
                continue
            yr = ((it.get("issued") or {}).get("date-parts") or [[None]])[0][0]
            out.append({
                "id": "", "doi": (it.get("DOI") or "").lower(), "title": title,
                "year": yr, "journal": (it.get("container-title") or [""])[0],
                "issn": ",".join(it.get("ISSN") or []),
                "authors": [" ".join(filter(None, [a.get("given"), a.get("family")]))
                            for a in (it.get("author") or [])][:8],
                "lang": "zh", "cited_by": None, "source": "crossref-kw",
            })
    return out


# ── 可信度 ───────────────────────────────────────────────────
def grade(it, whitelist_issn):
    """A/B/C 三级。这不是质量评价，是"这条题录能不能直接进库"的判断。

    A  期刊在 ISSN 白名单内，且有 DOI          → 可直接用，全文去该刊官网/机构库取
    B  有 DOI，期刊也有 ISSN，但不在白名单内    → 可用，先核一下这刊是不是核心刊
    C  无 DOI，或期刊无 ISSN                    → 只能当线索，题名要人工核
    """
    has_doi = bool(it.get("doi"))
    issns = [x for x in (it.get("issn") or "").split(",") if x]
    in_wl = bool(whitelist_issn & set(issns))
    if has_doi and in_wl:
        return "A"
    if has_doi and issns:
        return "B"
    return "C"


# ── 全文链接 ─────────────────────────────────────────────────
def unpaywall(doi, email):
    if not doi or not email:
        return ""
    d = get_json(f"{UPW}/{urllib.parse.quote(doi)}?email={urllib.parse.quote(email)}", tries=1)
    if not d:
        return ""
    best = d.get("best_oa_location") or {}
    return best.get("url_for_pdf") or best.get("url") or ""


# ── 输出 ─────────────────────────────────────────────────────
def bibkey(it, used):
    """姓+年份。姓取第一作者名的最后一个词（"Siyun CHEN" → chen）。拿不到就用 zh。"""
    surname = ""
    if it["authors"]:
        parts = [p for p in re.split(r"[\s.]+", it["authors"][0]) if p]
        if parts:
            surname = re.sub(r"[^a-z]", "", parts[-1].lower())
    base = f"{surname or 'zh'}{it.get('year') or ''}"
    n, k = 1, base
    while k in used:
        n += 1
        k = f"{base}{chr(96 + n)}"
    used.add(k)
    return k


def to_bib(items):
    used, chunks = set(), []
    for it in items:
        key = bibkey(it, used)
        au = " and ".join(it["authors"]) if it["authors"] else "佚名"
        fields = [
            ("title", "{" + it["title"] + "}"),
            ("author", "{" + au + "}"),
            ("journal", "{" + (it["journal"] or "") + "}"),
            ("year", "{" + str(it["year"] or "") + "}"),
        ]
        if it["doi"]:
            fields.append(("doi", "{" + it["doi"] + "}"))
        if it["issn"]:
            fields.append(("issn", "{" + it["issn"] + "}"))
        body = ",\n  ".join(f"{k} = {v}" for k, v in fields)
        chunks.append(f"@article{{{key},\n  {body}\n}}")
    return "\n\n".join(chunks) + "\n"


def main():
    ap = argparse.ArgumentParser(description="中文题录采集：BibTeX + 待取全文清单")
    ap.add_argument("--keywords", "-k", default="",
                    help="关键词，逗号分隔（OR）。中英文都要给——中文期刊在 OpenAlex 里常是英文题名")
    ap.add_argument("--keyword-groups", default="",
                    help="双词表交集：逗号分词、竖线分表，每表至少命中一词（表间 AND）。"
                         "如 '古诗词,诗词,古诗|音乐,配乐,吟诵,记忆'。给定时优先于 --keywords 的 OR 匹配，"
                         "并自动展开各组词去检索，显著压低关键词模式噪声")
    ap.add_argument("--issns", default="", help="ISSN 白名单，逗号分隔（最可靠）")
    ap.add_argument("--journals", default="", help="刊名，逗号分隔，脚本自己查 ISSN")
    ap.add_argument("--mode", choices=["source", "keyword", "both"], default="source",
                    help="source=按刊拉全量再本地筛（默认）；keyword=跨库检索；both=都跑")
    ap.add_argument("--years", default="", help="年份范围，如 2015-2026")
    ap.add_argument("--limit", type=int, default=0,
                    help="每个刊最多拉多少条，0=不限（默认，建议不限以免漏检）")
    ap.add_argument("--out", default="zh-harvest.bib", help="输出 bib 路径")
    ap.add_argument("--with-oa", action="store_true",
                    help="查 Unpaywall 全文链接。实测 1200 条要 8 分钟以上，默认关闭；"
                         "需要全文直链时再显式打开")
    ap.add_argument("--no-oa", action="store_true", help="跳过 OA 查询（默认行为，保留兼容旧脚本）")
    args = ap.parse_args()

    keywords = [k.strip() for k in args.keywords.split(",") if k.strip()]
    issns = [k.strip() for k in args.issns.split(",") if k.strip()]
    journals = [k.strip() for k in args.journals.split(",") if k.strip()]
    # 双词表交集：每表至少命中一个词。把各组词展开进检索词，确保任一组都能把条目捞回来。
    require_groups = []
    for grp in args.keyword_groups.split("|"):
        words = [w.strip() for w in grp.split(",") if w.strip()]
        if words:
            require_groups.append(words)
    if require_groups:
        keywords = list(dict.fromkeys(keywords + [w for grp in require_groups for w in grp]))
    if not keywords and not issns and not journals:
        ap.error("至少要给 --keywords / --keyword-groups / --issns / --journals 之一")

    year_from = year_to = None
    if args.years:
        m = re.match(r"(\d{4})\s*-\s*(\d{4})", args.years)
        if not m:
            ap.error("--years 格式应为 2015-2026")
        year_from, year_to = m.group(1), m.group(2)

    key = load_env(("OPENALEX_API_KEY", "PAPER_SEARCH_MCP_OPENALEX_API_KEY"))
    email = load_env(("UNPAYWALL_EMAIL", "PAPER_SEARCH_MCP_UNPAYWALL_EMAIL"))
    if not key:
        print("[警告] 没找到 OpenAlex key，额度小且无法翻页。申请：https://openalex.org/settings/api")

    print(f"关键词 {keywords or '（无，按刊全量）'} | ISSN {issns or '-'} | 刊名 {journals or '-'}")
    print(f"年份 {year_from or '不限'}-{year_to or '不限'} | 模式 {args.mode}")
    if require_groups:
        print(f"双词表交集（每表至少命中一词）：{' AND '.join('(' + ','.join(g) + ')' for g in require_groups)}")
    print()

    items = []
    if args.mode in ("source", "both") and (issns or journals):
        srcs = resolve_sources(issns, journals, key)
        wl = set()
        for s in srcs:
            wl.update(x for x in (s.get("issn") or "").split(",") if x)
            print(f"[刊] {s['name']} ({s['issn'] or '无 ISSN'}) 全库 {s['works_count']} 条")
            got = fetch_source_works(s, year_from, year_to, args.limit, key, keywords, require_groups)
            print(f"     → 收 {len(got)} 条\n")
            items.extend(got)
        if not srcs:
            if keywords:
                print("[提示] 没有解析到任何可用的刊，退回关键词模式（噪声大，结果要逐条看）\n")
                for kw in keywords:
                    got = fetch_keywords(kw, year_from, year_to, args.limit, key, require_groups)
                    print(f"[词] {kw} 命中 {len(got)} 条")
                    items.extend(got)
            else:
                print("[提示] 没有解析到任何可用的刊。用 --issns 指定 ISSN 最可靠")
    else:
        wl = set(issns)

    if args.mode in ("keyword", "both") or (args.mode == "source" and not (issns or journals)):
        for kw in keywords or [""]:
            got = fetch_keywords(kw, year_from, year_to, args.limit, key, require_groups)
            print(f"[词] {kw or '（空）'} 命中 {len(got)} 条")
            items.extend(got)

    # 去重：先按 DOI，无 DOI 的按题名
    seen, uniq = set(), []
    for it in items:
        if not it["title"]:
            continue
        k = ("doi:" + it["doi"]) if it["doi"] else ("t:" + re.sub(r"\s+", "", it["title"]))
        if k in seen:
            continue
        seen.add(k)
        uniq.append(it)

    # 可信度 + 全文链接（OA 查询默认关闭：实测 1200 条要 8 分钟以上，别卡住主流程）
    do_oa = args.with_oa and not args.no_oa
    if do_oa and not email:
        print("[警告] --with-oa 已给，但没找到 Unpaywall 邮箱，OA 链接将全空")
    for it in uniq:
        it["grade"] = grade(it, wl)
        it["oa_url"] = unpaywall(it["doi"], email) if do_oa else ""
        if do_oa:
            time.sleep(0.05)

    uniq.sort(key=lambda x: (x["grade"], -(x["year"] or 0)))

    # 落盘
    out_bib = args.out
    os.makedirs(os.path.dirname(os.path.abspath(out_bib)) or ".", exist_ok=True)
    with open(out_bib, "w", encoding="utf-8") as f:
        f.write(to_bib(uniq))

    out_todo = re.sub(r"\.bib$", "", out_bib) + ".todo.csv"
    with open(out_todo, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["grade", "year", "title", "journal", "doi", "oa_url", "source", "need_fulltext"])
        for it in uniq:
            w.writerow([it["grade"], it["year"], it["title"], it["journal"], it["doi"],
                        it["oa_url"], it["source"], "" if it["oa_url"] else "是"])

    # 覆盖度报告
    n = len(uniq)
    ga = sum(1 for x in uniq if x["grade"] == "A")
    gb = sum(1 for x in uniq if x["grade"] == "B")
    gc = sum(1 for x in uniq if x["grade"] == "C")
    nd = sum(1 for x in uniq if x["doi"])
    no = sum(1 for x in uniq if x["oa_url"])
    print(f"\n去重后 {n} 条：A {ga} / B {gb} / C {gc}")
    print(f"有 DOI {nd} 条（{nd * 100 // max(n, 1)}%）| 拿到 OA 全文链接 {no} 条"
          f"{'（未查，加 --with-oa 开启）' if not do_oa else ''}")
    print(f"→ {out_bib}")
    print(f"→ {out_todo}（need_fulltext=是 的要人工去机构库取）")
    if gc:
        print(f"\n[注意] {gc} 条是 C 级：无 DOI 或期刊无 ISSN，只能当线索，题名要人工核。")
    if n and gc * 100 // n > 60:
        print("[注意] C 级超过 60%，这批题录不能直接当库用。关键词模式建议改用 "
              "--keyword-groups 双词表交集，或改期刊模式按 ISSN 白名单拉全量再本地筛。")


if __name__ == "__main__":
    main()
