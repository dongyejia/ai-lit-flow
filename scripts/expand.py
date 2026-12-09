#!/usr/bin/env python3
"""阶段 5 · 扩展。用 OpenAlex 沿引文关系双向遍历，生成 05-family.json。

用法:
    python scripts/expand.py 10.1038/nature14539
    python scripts/expand.py W2741809807 --depth 2 --per-node 40
    python scripts/expand.py 10.1038/nature14539 --out notes/题目/05-family.json

不带 --out 时输出到标准输出。不依赖第三方库，只要 Python 3.8+ 和能访问 api.openalex.org 的网络。
"""

import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date

API = "https://api.openalex.org"
UA = "ai-lit-flow/1.0 (https://github.com/dongyejia/ai-lit-flow)"
SELECT = "id,doi,title,publication_year,cited_by_count"
FULL_SELECT = SELECT + ",referenced_works,cited_by_api_url"


def get(url, mailto=None, tries=3):
    """GET 一个 OpenAlex 端点，失败重试。返回 dict，彻底失败返回 None。"""
    if mailto:
        sep = "&" if "?" in url else "?"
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
    return {
        "id": (w.get("id") or "").rsplit("/", 1)[-1],
        "title": w.get("title") or w.get("display_name") or "",
        "year": w.get("publication_year"),
        "doi": (w.get("doi") or "").replace("https://doi.org/", "") or None,
        "cited_by_count": w.get("cited_by_count"),
    }


def neighbours(work, direction, per_node):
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
            page = get(f"{API}/works?filter=openalex_id:{chunk}&per-page=50&select={SELECT}")
            if page:
                out.extend(brief(w) for w in page.get("results", []))
            time.sleep(0.2)
        return out

    url = (work.get("cited_by_api_url")
           or f"{API}/works?filter=cites:{wid}")
    sep = "&" if "?" in url else "?"
    page = get(f"{url}{sep}per-page={per_node}&select={SELECT}")
    return [brief(w) for w in (page or {}).get("results", [])]


def main():
    ap = argparse.ArgumentParser(description="沿引文关系双向遍历，生成引用族谱")
    ap.add_argument("seed", help="DOI、OpenAlex Work ID，或 doi.org 链接")
    ap.add_argument("--depth", type=int, default=2, help="向上/向下各走几代（默认 2）")
    ap.add_argument("--per-node", type=int, default=25, help="每个节点最多取多少条邻居（默认 25）")
    ap.add_argument("--mailto", default=None, help="填邮箱可进 OpenAlex 的 polite pool，速率更宽松")
    ap.add_argument("--out", default=None, help="输出路径，默认打到标准输出")
    args = ap.parse_args()

    seed = get(normalize(args.seed), args.mailto)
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
                for nb in neighbours(node, direction, args.per_node):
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
                w = get(f"{API}/works/{item['id']}?select={FULL_SELECT}", args.mailto)
                if w:
                    full.append(w)
                time.sleep(0.15)
            frontier = full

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
