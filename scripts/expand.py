#!/usr/bin/env python3
"""阶段 5 · 扩展。用 OpenAlex 沿引文关系双向遍历，生成 05-family.json。

用法:
    python scripts/expand.py 10.1038/nature14539
    python scripts/expand.py W2741809807 --depth 2 --per-node 40
    python scripts/expand.py 10.1038/nature14539 --out notes/题目/05-family.json

不带 --out 时输出到标准输出。不依赖第三方库，只要 Python 3.8+ 和能访问 api.openalex.org 的网络。

建议配一个 OpenAlex API key（免费，$1/天）。不配也能跑，但免 key 无法翻页，
大批量遍历会撞 429。key 放环境变量 OPENALEX_API_KEY，或写进 .env。
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date

API = "https://api.openalex.org"
UA = "ai-lit-flow/1.0 (https://github.com/dongyejia/ai-lit-flow)"
SELECT = "id,doi,title,publication_year,cited_by_count,primary_topic"
FULL_SELECT = SELECT + ",referenced_works,cited_by_api_url"


def load_key():
    """取 OpenAlex API key：命令行 > 环境变量 > .env 文件。都没有返回 None。"""
    for name in ("OPENALEX_API_KEY", "PAPER_SEARCH_MCP_OPENALEX_API_KEY"):
        v = os.environ.get(name)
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
                    if k.strip() in ("OPENALEX_API_KEY", "PAPER_SEARCH_MCP_OPENALEX_API_KEY"):
                        v = v.strip().strip('"').strip("'")
                        if v:
                            return v
        except OSError:
            continue
    return None


def get(url, api_key=None, mailto=None, tries=3):
    """GET 一个 OpenAlex 端点，失败重试。返回 dict，彻底失败返回 None。"""
    sep = "&" if "?" in url else "?"
    if api_key:
        url = f"{url}{sep}api_key={urllib.parse.quote(api_key)}"
    elif mailto:  # 兼容旧用法：OpenAlex 已改用 key，mailto 不再提速
        url = f"{url}{sep}mailto={urllib.parse.quote(mailto)}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code in (429, 500, 502, 503) and i < tries - 1:
                time.sleep(2 * (i + 1))
                continue
            sys.stderr.write(f"  ! HTTP {e.code} {url}\n")
            return None
        except Exception as e:  # 网络抖动
            if i < tries - 1:
                time.sleep(2 * (i + 1))
                continue
            sys.stderr.write(f"  ! {type(e).__name__} {url}\n")
            return None
    return None


def normalize(seed):
    """DOI、OpenAlex ID、或 doi.org 链接都认。"""
    s = seed.strip()
    for prefix in ("https://doi.org/", "http://doi.org/", "doi:"):
        if s.lower().startswith(prefix):
            s = s[len(prefix):]
    if s.upper().startswith("W") and s[1:].isdigit():
        return f"{API}/works/{s.upper()}"
    if s.startswith("10."):
        return f"{API}/works/doi:{urllib.parse.quote(s)}"
    return f"{API}/works/{urllib.parse.quote(s)}"


def brief(w):
    topic = w.get("primary_topic") or {}
    return {
        "id": (w.get("id") or "").rsplit("/", 1)[-1],
        "title": w.get("title") or w.get("display_name") or "",
        "year": w.get("publication_year"),
        "doi": (w.get("doi") or "").replace("https://doi.org/", "") or None,
        "cited_by_count": w.get("cited_by_count"),
        "field": ((topic.get("field") or {}).get("display_name")) or None,
    }


# 判断"这条邻居是不是可能不相关"用的停用词。只做粗筛，不做主题判断。
STOP = set("""the a an of in on for and or to with by from at as is are was were be been
being this that these those its their our your his her not no into than then when where
which who whom whose how what why does do did can could may might will would shall should
we you they it he she them us i me my our more most less least such other same new using
use used based between among during about over under both each few many some any all""".split())


def content_words(text):
    words = re.findall(r"[a-z0-9][a-z0-9\-]{2,}", (text or "").lower())
    return {w for w in words if w not in STOP}


def mark_suspect(nodes, seed, direction):
    """给邻居打 suspect 标记。

    这是粗筛不是判定：被标记的只表示"先看这几条"，不表示它们错。
    两条理由，都是结构性的，不猜主题：
      field_mismatch     与种子的 OpenAlex 一级学科不同（最常见的引用数据错误）
      year_before_seed   施引文献年份早于种子，引用方向倒挂

    早先还试过"题名与种子零共同实词"，实测噪声太大：24 条上游里 22 条被标，
    连《Sweet anticipation》这种正经引用都中招。所以不用。
    """
    seed_field = seed.get("field")
    seed_year = seed.get("year")
    for n in nodes:
        reasons = []
        if seed_field and n.get("field") and n["field"] != seed_field:
            reasons.append("field_mismatch")
        if direction == "downstream" and seed_year and n.get("year") and n["year"] < seed_year:
            reasons.append("year_before_seed")
        if reasons:
            n["suspect"] = reasons


def neighbours(work, direction, per_node, api_key=None):
    """direction = 'upstream'（它引用的）或 'downstream'（引用它的）。"""
    wid = (work.get("id") or "").rsplit("/", 1)[-1]
    if not wid:
        return []
    if direction == "upstream":
        ids = work.get("referenced_works") or []
        if not ids:
            return []
        ids = ids[:per_node]
        out = []
        for i in range(0, len(ids), 50):
            chunk = "|".join(x.rsplit("/", 1)[-1] for x in ids[i:i + 50])
            page = get(f"{API}/works?filter=openalex_id:{chunk}&per-page=50&select={SELECT}",
                       api_key)
            if page:
                out.extend(brief(w) for w in page.get("results", []))
            time.sleep(0.2)
        return out

    url = (work.get("cited_by_api_url")
           or f"{API}/works?filter=cites:{wid}")
    sep = "&" if "?" in url else "?"
    page = get(f"{url}{sep}per-page={min(per_node, 100)}&select={SELECT}", api_key)
    return [brief(w) for w in (page or {}).get("results", [])]


def main():
    ap = argparse.ArgumentParser(description="沿引文关系双向遍历，生成引用族谱")
    ap.add_argument("seed", help="DOI、OpenAlex Work ID，或 doi.org 链接")
    ap.add_argument("--depth", type=int, default=2, help="向上/向下各走几代（默认 2）")
    ap.add_argument("--per-node", type=int, default=25, help="每个节点最多取多少条邻居（默认 25，上限 100）")
    ap.add_argument("--api-key", default=None,
                    help="OpenAlex API key；不填则读环境变量 OPENALEX_API_KEY，再读 .env")
    ap.add_argument("--out", default=None, help="输出路径，默认打到标准输出")
    args = ap.parse_args()

    key = args.api_key or load_key()
    if not key:
        sys.stderr.write("! 未配置 OpenAlex API key：免 key 额度小且不能翻页，大批量遍历容易 429。"
                         "申请与配置见 ARCHITECTURE.md\n")

    seed = get(normalize(args.seed), key)
    if not seed:
        sys.stderr.write(f"取不到种子文献：{args.seed}\n")
        return 1

    result = {
        "seed": brief(seed),
        "upstream": [],
        "downstream": [],
        "source": "openalex",
        "fetched_at": date.today().isoformat(),
        "depth": args.depth,
        "per_node": args.per_node,
    }

    seen = {result["seed"]["id"]}
    for direction in ("upstream", "downstream"):
        frontier = [seed]
        for gen in range(1, args.depth + 1):
            nxt = []
            for node in frontier:
                for nb in neighbours(node, direction, args.per_node, key):
                    if not nb["id"] or nb["id"] in seen:
                        continue
                    seen.add(nb["id"])
                    nb["generation"] = gen
                    result[direction].append(nb)
                    nxt.append({"id": nb["id"]})
                time.sleep(0.25)
            sys.stderr.write(f"{direction} gen{gen}: 累计 {len(result[direction])} 条\n")
            if not nxt:
                break
            # 下一代要拿到完整记录才能继续遍历
            full = []
            for item in nxt:
                w = get(f"{API}/works/{item['id']}?select={FULL_SELECT}", key)
                if w:
                    full.append(w)
                time.sleep(0.15)
            frontier = full

    # suspect 汇总：校验规则按方向分别看比值，不让"下游几乎没有引用"的孤岛种子
    # 因为 100% suspect 就被判失败。被标记不等于错，只做排序与提示。
    result["suspect_summary"] = {}
    for direction in ("upstream", "downstream"):
        mark_suspect(result[direction], result["seed"], direction)
        nodes = result[direction]
        flagged = sum(1 for n in nodes if n.get("suspect"))
        clean = len(nodes) - flagged
        result["suspect_summary"][direction] = {
            "total": len(nodes),
            "suspect": flagged,
            "clean": clean,
            "ratio": round(flagged / len(nodes), 3) if nodes else 0.0,
            "clean_gen2": sum(1 for n in nodes if not n.get("suspect") and n.get("generation") == 2),
        }
        if flagged:
            sys.stderr.write(f"{direction}: {flagged}/{len(nodes)} 条被标记 suspect（干净 {clean} 条，"
                             f"其中二代 {result['suspect_summary'][direction]['clean_gen2']} 条），"
                             "先看标记的（见 handoff.md 的 suspect 说明）\n")

    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(payload + "\n")
        sys.stderr.write(f"已写入 {args.out}\n")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
