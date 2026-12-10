#!/usr/bin/env python3
"""把 02-library.bib 灌进本机 Zotero，并让它自己去挂开放获取全文。

原理：Zotero 桌面版自带一套 HTTP 服务（默认 http://127.0.0.1:23119），
浏览器插件就是它的客户端。这套服务里有三个端点够我们用：

    POST /connector/saveItems                  建条目（同时创建一个会话）
    POST /connector/hasAttachmentResolvers     问这篇有没有可用的 OA 全文
    POST /connector/saveAttachmentFromResolver 让 Zotero 自己下载并挂到条目上

关键约束（读 server_connector.js 得到的，踩过坑）：
  · 会话只由 saveItems / saveStandaloneAttachment / import 创建，
    凭空编一个 sessionID 去调别的端点，一律 SESSION_NOT_FOUND
  · saveSingleFile 的 multipart 分支不读 sessionID（只读 JSON 体），别用它
  · hasAttachmentResolvers 返回 true 不代表能下：付费墙文献照样 true，
    但 saveAttachmentFromResolver 会 500。所以 true 只是"值得一试"

所以本脚本能全自动拿到的是**有合法 OA 版**的论文（PLOS、Frontiers、
arXiv 托管版、机构库等）。付费墙文献要机构订阅——那件事脚本做不到，
因为 OA 解析器不带你的校园网登录态；那一步只能人用浏览器 Connector 点。

用法:
    # 先看会做什么，不写库
    python scripts/zotero_ingest.py notes/题目/02-library.bib --dry-run

    # 真灌
    python scripts/zotero_ingest.py notes/题目/02-library.bib

    # 只建条目不挂全文（快，适合先看元数据对不对）
    python scripts/zotero_ingest.py notes/题目/02-library.bib --no-attach

产出:
    <bib 同目录>/zotero-report.csv   逐条状态：attached / no_oa / failed /
                                     skipped_duplicate / no_doi
    拿不到全文的那些行，note 列会写清原因，直接当人工取全文的清单用。

前提：Zotero 桌面版开着。不需要账号、不需要 Web API key、不需要登录。
不依赖第三方库，Python 3.8+。
"""

import argparse
import csv
import json
import os
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

DEFAULT_BASE = "http://127.0.0.1:23119"

# BibTeX 类型 -> Zotero itemType。认不出的走 _fallback_type()。
TYPE_MAP = {
    "article": "journalArticle",
    "inproceedings": "conferencePaper",
    "conference": "conferencePaper",
    "proceedings": "book",
    "book": "book",
    "incollection": "bookSection",
    "inbook": "bookSection",
    "phdthesis": "thesis",
    "mastersthesis": "thesis",
    "techreport": "report",
    "unpublished": "manuscript",
    "misc": "document",
    "online": "webpage",
}

# 各 itemType 里"期刊/会议名"那个字段叫什么
VENUE_FIELD = {
    "journalArticle": "publicationTitle",
    "conferencePaper": "proceedingsTitle",
    "bookSection": "bookTitle",
    "book": "series",
}


def parse_bib(text):
    """极简 BibTeX 解析：够用即可，不处理 @string、crossref。

    与 build_matrix.py 里的同名函数保持一致，两边都保持零依赖、可单独拷走。
    """
    entries = []
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,]+),", text):
        etype = m.group(1).lower()
        if etype in ("string", "comment", "preamble"):
            continue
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
        fields["_type"] = etype
        entries.append(fields)
    return entries


def norm_doi(raw):
    if not raw:
        return ""
    s = raw.strip().strip("{}").strip()
    s = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", s, flags=re.I)
    return s.lower()


def split_authors(raw):
    """'Last, First and Last, First' -> [{creatorType, firstName, lastName}]"""
    out = []
    for n in [x.strip() for x in (raw or "").split(" and ") if x.strip()]:
        n = n.replace("{", "").replace("}", "")
        if "," in n:
            last, first = n.split(",", 1)
        else:
            parts = n.split()
            if len(parts) == 1:
                last, first = parts[0], ""
            else:
                last, first = parts[-1], " ".join(parts[:-1])
        out.append({"creatorType": "author",
                    "lastName": last.strip(),
                    "firstName": first.strip()})
    return out


def pick_type(entry):
    t = TYPE_MAP.get(entry.get("_type", ""), None)
    if t:
        return t
    return "journalArticle" if norm_doi(entry.get("doi")) else "document"


def to_zotero_item(entry, conn_id):
    """BibTeX 条目 -> saveItems 要的 item 对象。conn_id 是会话内唯一键。"""
    itype = pick_type(entry)
    doi = norm_doi(entry.get("doi"))
    item = {"id": conn_id, "itemType": itype, "title": entry.get("title", "")}
    creators = split_authors(entry.get("author"))
    if creators:
        item["creators"] = creators

    venue = entry.get("journal") or entry.get("booktitle") or entry.get("journaltitle") or ""
    vfield = VENUE_FIELD.get(itype)
    if vfield and venue:
        item[vfield] = venue
    if itype == "thesis" and entry.get("school"):
        item["university"] = entry["school"]
    if itype == "report" and entry.get("institution"):
        item["institution"] = entry["institution"]

    date = entry.get("date") or entry.get("year") or ""
    if date:
        item["date"] = date
    for src, dst in (("volume", "volume"), ("number", "issue"),
                     ("issue", "issue"), ("pages", "pages"),
                     ("publisher", "publisher"), ("issn", "ISSN"),
                     ("isbn", "ISBN"), ("language", "language")):
        if entry.get(src) and dst not in item:
            item[dst] = entry[src]
    if doi:
        item["DOI"] = doi
        item["url"] = "https://doi.org/" + doi
    elif entry.get("url"):
        item["url"] = entry["url"]
    item["libraryCatalog"] = "ai-lit-flow"
    return item


def http_json(base, path, payload=None, timeout=60):
    """返回 (status, body_text)。网络错误抛 RuntimeError。"""
    url = base + path
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers,
                                 method="POST" if payload is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "ignore")
    except urllib.error.URLError as e:
        raise RuntimeError(f"连不上 Zotero（{base}）：{e.reason}") from e
    except TimeoutError:
        return 0, "timeout"


def check_alive(base):
    try:
        status, _ = http_json(base, "/api/users/0/items?limit=1", timeout=8)
    except RuntimeError as e:
        print(f"[错误] {e}")
        print("       请先打开 Zotero 桌面版，确认「设置 → 高级」里"
              "「允许此计算机上的其他应用程序与 Zotero 通信」已勾选。")
        return False
    if status != 200:
        print(f"[错误] Zotero 本地 API 返回 {status}。多半是上面那个开关没勾。")
        return False
    return True


def existing_keys(base, cap=2000):
    """把库里已有的 DOI 和规范化题名收集起来，用来跳过重复灌入。"""
    dois, titles, start = set(), set(), 0
    while start < cap:
        status, body = http_json(base, f"/api/users/0/items?limit=100&start={start}", timeout=30)
        if status != 200:
            break
        try:
            rows = json.loads(body)
        except ValueError:
            break
        if not rows:
            break
        for r in rows:
            d = r.get("data") or {}
            if d.get("itemType") == "attachment":
                continue
            if d.get("DOI"):
                dois.add(norm_doi(d["DOI"]))
            if d.get("title"):
                titles.add(re.sub(r"\W+", "", d["title"].lower()))
        start += len(rows)
        if len(rows) < 100:
            break
    return dois, titles


def new_session():
    return "ailit-%d-%04x" % (int(time.time()), random.randint(0, 0xFFFF))


def ingest_one(base, item, attach=True, timeout=200):
    """建条目 + 尝试挂 OA 全文。返回 (status, attachment, note)。"""
    sid = new_session()
    status, body = http_json(base, "/connector/saveItems",
                             {"sessionID": sid, "uri": item.get("url", ""),
                              "items": [item]}, timeout=120)
    if status == 409:
        return "failed", "", "SESSION_EXISTS（换一次重跑即可）"
    if status != 201:
        return "failed", "", f"saveItems {status} {body[:80]}".strip()
    if not attach:
        return "attached_metadata_only", "", "按 --no-attach 跳过全文"

    status, body = http_json(base, "/connector/hasAttachmentResolvers",
                             {"sessionID": sid, "itemID": item["id"]}, timeout=120)
    if status != 200:
        return "no_oa", "", f"hasAttachmentResolvers {status}"
    if body.strip().lower() != "true":
        return "no_oa", "", "解析器没找到合法 OA 版"

    status, body = http_json(base, "/connector/saveAttachmentFromResolver",
                             {"sessionID": sid, "itemID": item["id"]}, timeout=timeout)
    if status == 201:
        return "attached", body.strip(), ""
    if status == 500:
        return "failed", "", "有链接但下不到（多半是付费墙）"
    return "failed", "", f"saveAttachmentFromResolver {status} {body[:80]}".strip()


def main():
    ap = argparse.ArgumentParser(
        description="把 BibTeX 灌进本机 Zotero，并让 Zotero 自己挂开放获取全文")
    ap.add_argument("bib", help="02-library.bib 的路径")
    ap.add_argument("--base", default=os.environ.get("ZOTERO_BASE", DEFAULT_BASE),
                    help=f"Zotero 本地服务地址，默认 {DEFAULT_BASE}")
    ap.add_argument("--report", default="", help="报告 CSV 路径，默认与 bib 同目录")
    ap.add_argument("--dry-run", action="store_true", help="只列计划，不写库")
    ap.add_argument("--no-attach", action="store_true", help="只建条目，不尝试挂全文")
    ap.add_argument("--force", action="store_true", help="不跳过库里已存在的条目")
    ap.add_argument("--limit", type=int, default=0, help="最多处理多少条（0=全部）")
    args = ap.parse_args()

    if not os.path.exists(args.bib):
        sys.exit(f"[错误] 找不到 {args.bib}")
    entries = parse_bib(open(args.bib, encoding="utf-8").read())
    if args.limit:
        entries = entries[:args.limit]
    if not entries:
        sys.exit("[错误] bib 里没解析出条目")

    print(f"[1/3] 解析 {len(entries)} 条")

    if not args.dry_run:
        if not check_alive(args.base):
            sys.exit(1)
        have_dois, have_titles = existing_keys(args.base)
        print(f"      库里已有 {len(have_dois)} 个 DOI / {len(have_titles)} 个题名")
    else:
        have_dois, have_titles = set(), set()

    rows, stats = [], {}
    t0 = time.time()
    for idx, e in enumerate(entries, 1):
        doi = norm_doi(e.get("doi"))
        title = e.get("title", "")
        key = re.sub(r"\W+", "", title.lower())
        status, att, note = "", "", ""

        if not doi and not title:
            status, note = "failed", "bib 条目缺 doi 也缺题名"
        elif not args.force and ((doi and doi in have_dois) or (key and key in have_titles)):
            status, note = "skipped_duplicate", "库里已有（--force 可强制再灌）"
        elif not doi:
            status, note = "no_doi", "没 DOI，OA 解析器无法工作"
        elif args.dry_run:
            status, note = "dry_run", "未写库"
        else:
            item = to_zotero_item(e, "p1")
            status, att, note = ingest_one(args.base, item, attach=not args.no_attach)
            if status == "attached" and doi:
                have_dois.add(doi)

        stats[status] = stats.get(status, 0) + 1
        rows.append({"idx": idx, "doi": doi, "title": title[:90],
                     "item_type": pick_type(e), "status": status,
                     "attachment": att, "note": note})
        mark = {"attached": "+", "no_oa": "~", "failed": "x",
                "skipped_duplicate": "=", "no_doi": "-",
                "dry_run": "?", "attached_metadata_only": "+"}.get(status, "?")
        print(f"  {mark} [{idx:>2}] {status:<24} {(title or doi)[:58]}"
              + (f"  <- {note}" if note and status in ("failed",) else ""))

    report = args.report or os.path.join(os.path.dirname(os.path.abspath(args.bib)),
                                         "zotero-report.csv")
    with open(report, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["idx", "doi", "title", "item_type",
                                          "status", "attachment", "note"])
        w.writeheader()
        w.writerows(rows)

    print(f"\n[2/3] 报告 -> {report}")
    print("[3/3] 汇总：" + "，".join(f"{k} {v}" for k, v in sorted(stats.items()))
          + f"（{time.time() - t0:.0f}s）")

    todo = [r for r in rows if r["status"] in ("no_oa", "failed", "no_doi")]
    if todo:
        print(f"\n这 {len(todo)} 条拿不到全文，去机构库或浏览器 Connector 补：")
        for r in todo[:15]:
            print(f"  · {r['doi'] or '(无 DOI)'}  {r['title'][:60]}")
        if len(todo) > 15:
            print(f"  … 其余见报告 CSV")


if __name__ == "__main__":
    main()
