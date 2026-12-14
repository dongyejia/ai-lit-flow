"""上手自检：扫一遍本机配置，输出哪些就绪、哪些缺失、下一步做什么。

只读，不打印任何 key 的内容——只说"已设置 / 未设置"，避免把私密信息
打进对话或日志。AI 引导用户配置时先跑这个，按输出一项一项来。

用法:
    python scripts/check_setup.py
"""
import os
import shutil
import sys
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ENV_KEYS = ["OPENALEX_API_KEY", "PAPER_SEARCH_MCP_OPENALEX_API_KEY",
            "PAPER_SEARCH_MCP_UNPAYWALL_EMAIL", "PAPER_SEARCH_MCP_CORE_API_KEY",
            "PAPER_SEARCH_MCP_SEMANTIC_SCHOLAR_API_KEY", "PAPER_SEARCH_MCP_DOAJ_API_KEY"]

# primary 层（WorkBuddy 原生）需要装好的 skill。缺哪个就提示装哪个，
# 但 primary 缺了不等于跑不动——会自动降级到 fallback 脚本。
PRIMARY_SKILLS = {
    "deep-research": "阶段1 找漏",
    "cnki-retrieval": "阶段1 中文检索",
    "academic-research-cn": "阶段1/3 检索与判定",
    "lit-review-shaper": "阶段2/4 归类矩阵",
    "academic-citation-verification": "阶段2/3 引文核验",
    "nature-paper-xray": "阶段4 单篇精读",
    "research-map-generation": "阶段5 研究地图",
    "hf-papers-research-discovery": "阶段5 新文献雷达",
}


def parse_env(path):
    out = {}
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                out[k.strip()] = v.strip()
    except OSError:
        pass
    return out


def config_sources():
    """按脚本实际读取顺序收集配置值，只看是否非空。"""
    vals = {}
    for k in ENV_KEYS:
        vals[k] = os.environ.get(k, "")
    for p in [REPO / ".env", Path.home() / ".config/paper-search-mcp/.env"]:
        env = parse_env(p)
        for k in ENV_KEYS:
            if not vals[k] and env.get(k):
                vals[k] = env[k]
    return vals


def find_mcp_configs():
    cands = [
        Path.home() / ".workbuddy" / "mcp.json",
        Path.home() / ".cursor" / "mcp.json",
        Path.home() / "AppData" / "Roaming" / "Claude" / "claude_desktop_config.json",
        Path.home() / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json",
        Path.home() / "Library" / "Application Support" / "Cursor" / "mcp.json",
    ]
    found = []
    import json
    for p in cands:
        if not p.exists():
            continue
        try:
            cfg = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        servers = cfg.get("mcpServers", {})
        found.append((p, sorted(k for k in servers if "paper-search" in k or "zotero" in k)))
    return found


def find_skill_dirs():
    """常见客户端的 skill 安装目录，存在才返回。"""
    cands = [
        Path.home() / ".workbuddy" / "skills",
        Path.home() / ".claude" / "skills",
        Path.home() / ".cursor" / "skills",
    ]
    return [p for p in cands if p.is_dir()]


def installed_skills():
    names = set()
    for d in find_skill_dirs():
        try:
            names.update(x.name for x in d.iterdir() if x.is_dir())
        except OSError:
            pass
    return names


def line(label, ok, hint=""):
    mark = "[OK]  " if ok else "[MISS]"
    # 提示语只在缺失时显示，避免就绪项读起来像警告
    print(f"{mark} {label}" + (f"  — {hint}" if not ok and hint else ""))


def main():
    print("=== ai-lit-flow 上手自检 ===\n")
    print("[说明] 本脚本只读配置是否填了，不打印任何 key 的内容。\n")

    # Python
    v = sys.version_info
    line("Python 3.8+", (v.major, v.minor) >= (3, 8), f"{v.major}.{v.minor}.{v.micro}")
    if sys.platform == "darwin":
        print("[INFO] macOS：文档里的 python 命令请用 python3（脚本本身跨平台，无需改代码）")

    # 四个脚本
    scripts = ["build_matrix.py", "expand.py", "zh_harvest.py", "zotero_ingest.py"]
    missing = [s for s in scripts if not (REPO / "scripts" / s).exists()]
    line("四个脚本齐全", not missing, "缺 " + ", ".join(missing) if missing else "")

    # primary 层：WorkBuddy 原生 skill
    print("\n-- primary 层（原生优先，装了即用） --")
    skills = installed_skills()
    if not find_skill_dirs():
        print("[INFO] 没找到常见 skill 目录；若你的客户端支持 skill，确认装到 ~/.workbuddy/skills")
    missing_skills = [s for s in PRIMARY_SKILLS if s not in skills]
    for s, use in PRIMARY_SKILLS.items():
        line(f"{s}（{use}）", s in skills, "未装；可降级 fallback，或去技能市场装")
    if missing_skills:
        print(f"[INFO] primary 缺 {len(missing_skills)} 个；缺了不影响跑，会自动降级到 fallback 脚本")

    # fallback 层：凭据
    print("\n-- 凭据（fallback 免费线用，只看是否设置） --")
    vals = config_sources()
    line("OpenAlex key", bool(vals["OPENALEX_API_KEY"] or vals["PAPER_SEARCH_MCP_OPENALEX_API_KEY"]),
         "未配则无法翻页，批量遍历会 429")
    line("Unpaywall 邮箱", bool(vals["PAPER_SEARCH_MCP_UNPAYWALL_EMAIL"]), "可选，找 OA 全文用")
    extras = [k for k in ENV_KEYS if k not in ("OPENALEX_API_KEY", "PAPER_SEARCH_MCP_OPENALEX_API_KEY",
                                                "PAPER_SEARCH_MCP_UNPAYWALL_EMAIL")]
    n_extra = sum(1 for k in extras if vals[k])
    print(f"[INFO] 其余可选数据源 key 已配 {n_extra}/{len(extras)} 个")

    # uvx
    print("\n-- 工具 --")
    uvx = shutil.which("uvx")
    line("uvx 可用", bool(uvx), uvx or "找不到，MCP 需要它")

    mcps = find_mcp_configs()
    if not mcps:
        line("MCP 配置文件", False, "未找到常见客户端配置；手动确认客户端是否支持 MCP")
    else:
        for p, names in mcps:
            line(f"MCP: {p.name}", bool(names),
                 ", ".join(names) if names else "没有 paper-search / zotero 条目")
        have_ps = any("paper-search" in n for _, ns in mcps for n in ns)
        have_zo = any("zotero" in n for _, ns in mcps for n in ns)
        if have_ps:
            print("[注意] 检查 paper-search-mcp 的 args 里有没有 --with mcp<2，漏了会报 fastmcp 错误")
        if have_zo:
            print("[注意] 检查 zotero-mcp 的 env 里有没有 ZOTERO_LOCAL=true，漏了会去找 Web API key")
        if sys.platform == "darwin":
            print("[注意] macOS GUI 客户端若报找不到 uvx，用 which uvx 的绝对路径替换 command")

    # Zotero
    print("\n-- Zotero --")
    try:
        with urllib.request.urlopen("http://127.0.0.1:23119/api/users/0/items?limit=1", timeout=2) as r:
            ok = r.status == 200
    except Exception:
        ok = False
    line("Zotero 本机 API", ok,
         "开着且本机 API 开关已勾才通；只做找漏/矩阵可跳过" if not ok else "")

    # 工作区
    print("\n-- 工作区 --")
    notes = REPO / "notes"
    lines = sorted(p for p in notes.iterdir() if p.is_dir()) if notes.exists() else []
    if lines:
        print(f"[INFO] notes/ 下有 {len(lines)} 个题目目录")
    else:
        print("[INFO] notes/ 还是空的——第一次跑先按 SKILL.md 第 0 步选工具层")

    print("\n=== 下一步 ===")
    print("primary 层只要装了 skill 就能用；缺的 skill 去技能市场装，或让它自动降级 fallback。")
    print("fallback 免费线里只有 Python 是硬门槛，其余凭据按 ONBOARDING.md 第三节配。")
    print("配完重跑本脚本确认。详细引导让 AI 读 ONBOARDING.md 第一节。\n")


if __name__ == "__main__":
    main()
