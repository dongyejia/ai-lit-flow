#!/usr/bin/env python3
"""阶段 4 · 结构化（元数据部分）。

读 02-library.bib，用 OpenAlex 补齐元数据，生成 04-matrix.csv 的骨架。
分析类字段（研究问题、设计、效应量、局限、支持/反对）留空——那是要读原文填的，
空着的格子本身就是缺口候选。

用法:
    python scripts/build_matrix.py notes/题目/02-library.bib
    python scripts/build_matrix.py notes/题目/02-library.bib --out notes/题目/04-matrix.csv

阶段 1 回流：如果 01-gap.md 的缺口涉及模板里没有的变量（例如"音乐与诗词结构对齐度"），
用 --add-column 把那一列加进去，否则缺口在表上没有格子可落，阶段 4 会白做：
    python scripts/build_matrix.py notes/题目/02-library.bib \\
        --add-column music_alignment --out notes/题目/04-matrix.csv
可重复给多个 --add-column，追加在 my_note 之前。

不依赖第三方库。建议配一个免费的 OpenAlex API key（环境变量 OPENALEX_API_KEY 或 .env），
不配也能跑，但没有 key 时额度小、易撞 429。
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

API = "https://api.openalex.org"
UA = "ai-lit-flow/1.0 (https://github.com/dongyejia/ai-lit-flow)"

# 与 templates/literature-matrix.csv 的列保持一致。改这里也要改模板。
COLUMNS = [
    "id", "doi", "year", "author", "title", "journal",
    "research_question", "population", "sample_size", "design",
    "manipulation", "dose_level", "experience_years",
    "main_result", "effect_size", "limitation", "supports", "opposes",
    "method_borrowable", "my_note",
]
# 脚本只填前六列，其余留空等人工
FILLED = COLUMNS[:6]

# --add-column 追加的自定义列插在 my_note 之前（my_note 始终留最后一列）
CUSTOM_BEFORE = "my_note"


def parse_bib(text):
    """极简 BibTeX 解析：够用即可，不处理 @string、crossref。"""
    entries = []
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,]+),", text):
        body_start = m.end()
        depth, i = 0, body_start
        while i < len(text):
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                if depth == 0:
                    break
                depth -= 1
            i += 1
        body = text[body_start:i]
        fields = {}
        for fm in re.finditer(r"(\w+)\s*=\s*", body):
            name = fm.group(1).lower()
            j = fm.end()
            if j >= len(body):
                continue
            if body[j] == "{":
                d, k = 0, j
                while k < len(body):
                    if body[k] == "{":
                        d += 1
                    elif body[k] == "}":
                        d -= 1
                        if d == 0:
                            break
                    k += 1
                val = body[j + 1:k]
            elif body[j] == '"':
                k = body.find('"', j + 1)
                val = body[j + 1:k] if k > 0 else ""
            else:
                k = body.find(",", j)
                val = body[j:k if k > 0 else len(body)]
            fields[name] = re.sub(r"\s+", " ", val).strip()
        entries.append(fields)
    return entries


def clean_author(raw):
    """'Last, First and Last, First' -> 'Last et al.' 或两人并列。"""
    if not raw:
        return ""
    names = [n.strip() for n in raw.split(" and ") if n.strip()]
    last = []
    for n in names:
        last.append(n.split(",")[0].strip() if "," in n else n.split()[-1])
    if not last:
        return ""
    if len(last) == 1:
        return last[0]
    if len(last) == 2:
        return f"{last[0]} & {last[1]}"
    return f"{last[0]} et al."


def load_key():
    """取 OpenAlex API key：环境变量 > .env 文件。都没有返回 None。"""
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
            return None
        except Exception:
            if i < tries - 1:
                time.sleep(2 * (i + 1))
                continue
            return None
    return None


def norm_doi(raw):
    s = (raw or "").strip()
    for p in ("https://doi.org/", "http://doi.org/", "doi:"):
        if s.lower().startswith(p):
            s = s[len(p):]
    return s if s.startswith("10.") else ""


def lookup(entry, api_key=None):
    doi = norm_doi(entry.get("doi", ""))
    if doi:
        w = get(f"{API}/works/doi:{urllib.parse.quote(doi)}"
                "?select=id,doi,title,publication_year,cited_by_count,primary_location,authorships",
                api_key)
        if w:
            venue = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
            auth = [a.get("author", {}).get("display_name", "") for a in (w.get("authorships") or [])]
            auth = [a for a in auth if a]
            author = auth[0].split()[-1] if len(auth) == 1 else (
                f"{auth[0].split()[-1]} & {auth[1].split()[-1]}" if len(auth) == 2 else
                (f"{auth[0].split()[-1]} et al." if auth else ""))
            return {
                "title": w.get("title") or entry.get("title", ""),
                "year": w.get("publication_year") or entry.get("year", ""),
                "author": author or clean_author(entry.get("author", "")),
                "journal": venue or entry.get("journal", ""),
                "doi": doi,
                "cited_by": w.get("cited_by_count"),
                "source": "openalex",
            }
    return {
        "title": entry.get("title", ""),
        "year": entry.get("year", ""),
        "author": clean_author(entry.get("author", "")),
        "journal": entry.get("journal", "") or entry.get("booktitle", ""),
        "doi": doi,
        "cited_by": None,
        "source": "bib",
    }


def main():
    ap = argparse.ArgumentParser(description="从 BibTeX 生成文献矩阵骨架")
    ap.add_argument("bib", help="02-library.bib 的路径")
    ap.add_argument("--out", default=None, help="输出 CSV 路径，默认标准输出")
    ap.add_argument("--api-key", default=None,
                    help="OpenAlex API key；不填则读环境变量 OPENALEX_API_KEY，再读 .env")
    ap.add_argument("--add-column", action="append", default=[], metavar="NAME",
                    help="追加一列阶段 1 缺口变量（如 music_alignment）；可重复给。"
                         "列追加在 my_note 之前，脚本只建空列，内容由人工/模型回填")
    args = ap.parse_args()

    key = args.api_key or load_key()

    columns = list(COLUMNS)
    extras = [c.strip() for c in args.add_column if c.strip()]
    if extras:
        pos = columns.index(CUSTOM_BEFORE) if CUSTOM_BEFORE in columns else len(columns)
        for c in extras:
            if c in columns:
                sys.stderr.write(f"! 列 {c} 已存在，跳过\n")
                continue
            columns.insert(pos, c)
            pos += 1
        sys.stderr.write(f"追加自定义列：{', '.join(extras)}（对应 01-gap.md 的缺口变量）\n")

    try:
        with open(args.bib, encoding="utf-8") as f:
            text = f.read()
    except UnicodeDecodeError:
        with open(args.bib, encoding="utf-8-sig") as f:
            text = f.read()

    entries = parse_bib(text)
    if not entries:
        sys.stderr.write("没有解析到任何条目，确认文件是 BibTeX 格式\n")
        return 1

    rows = []
    for i, e in enumerate(entries, 1):
        info = lookup(e, key)
        row = {c: "" for c in columns}
        row.update({
            "id": i,
            "doi": info["doi"],
            "year": info["year"],
            "author": info["author"],
            "title": info["title"],
            "journal": info["journal"],
            "my_note": f"来源 {info['source']}" + (
                f"；被引 {info['cited_by']}" if info["cited_by"] is not None else ""),
        })
        rows.append(row)
        sys.stderr.write(f"[{i}/{len(entries)}] {str(info['title'])[:50]}\n")
        time.sleep(0.15)

    out = args.out
    if out:
        with open(out, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=columns)
            w.writeheader()
            w.writerows(rows)
        filled = sum(1 for r in rows for c in columns if r[c] != "")
        sys.stderr.write(f"已写入 {out}：{len(rows)} 行，{filled} 个非空格 / {len(rows) * len(columns)} 格\n")
    else:
        w = csv.DictWriter(sys.stdout, fieldnames=columns)
        w.writeheader()
        w.writerows(rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
