"""把手上跑通的测试产物脱敏后复制成 examples/ 参考样例。

用途：仓库分享出去之后，别人（尤其是 AI 助手）能对照一份真实跑完的五阶段产物，
知道每个交接文件该长什么样、颗粒度到哪。样例只作格式参考，不是研究结论。

只复制交接文件 + REPORT，不复制 _raw/ 下的检索中间产物、zh.bib / zh.todo.csv
（那些是过程垃圾和大数据，没有参考价值，还可能带本机信息）。

脱敏：本地绝对路径 -> 占位符；真实邮箱 -> 占位符。选题内容本身保留，
因为那是参考价值的来源；目录用中性名，README 里声明它是历史练习产物。

用法:
    python scripts/make_examples.py                       # 用下面的默认源路径
    python scripts/make_examples.py --round1 <目录> --round2 <目录>
    python scripts/make_examples.py --round1 <目录> --round1 <目录>  # 多轮自定义

可重复运行：覆盖写入，不追加。默认源路径是作者本机的历史练习，别人用自己的
产物重跑时用 --roundN 覆盖，不用改代码。
"""
import argparse
import re
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
EXAMPLES = REPO / "examples"

# (源目录, 目标子目录, 要复制并脱敏的文件)。源目录是作者本机的历史产物，
# 别人重跑时用 --roundN 传自己的目录覆盖。
ROUNDS = [
    (REPO / "notes" / "beat-accent-threshold", "case-01-gap-exercise", [
        "line", "01-gap.md", "02-library.bib", "03-citations.csv",
        "04-matrix.csv", "05-family.json", "REPORT.md",
    ]),
    (Path(r"D:\论文课\2026.12.9\音乐与中国古诗词"), "case-02-full-run", [
        "line", "01-gap.md", "02-library-check.md", "02-library.bib",
        "03-citations.csv", "03-evidence-note.md", "04-matrix.csv",
        "04-matrix-notes.md", "05-family.json", "05-family.md", "REPORT.md",
    ]),
]

# 顺序很重要：先长后短，避免短路径先命中。
SUBSTS = [
    (re.compile(r"D:\\论文课\\2026\.12\.3\\钟表节律与音乐时间_定题汇报\.html"),
     "<课堂材料>/定题汇报.html"),
    (re.compile(r"D:\\论文课\\2026\.12\.9\\音乐与中国古诗词"), "notes/<题目>/"),
    (re.compile(r"D:\\ai-lit-flow"), "<仓库根目录>"),
    (re.compile(r"D:\\论文课\\[^\s`\)\"，。]*"), "<本地工作目录>"),
    (re.compile(r"[A-Za-z]:\\Users\\[^\\\s`\)\"，。]+"), "<本机用户目录>"),
    # 通用邮箱正则，不硬编码任何人的真实地址；别人重跑时也能脱敏自己的
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "<your-email@example.com>"),
]


def scrub(text: str) -> str:
    for pat, rep in SUBSTS:
        text = pat.sub(rep, text)
    return text


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--round1", help="第一轮样例的源目录（默认用作者本机的历史练习）")
    ap.add_argument("--round2", help="第二轮样例的源目录")
    args = ap.parse_args()

    overrides = {0: args.round1, 1: args.round2}
    rounds = []
    for i, (src, dst_name, files) in enumerate(ROUNDS):
        if overrides.get(i):
            src = Path(overrides[i]).expanduser().resolve()
        rounds.append((src, dst_name, files))

    EXAMPLES.mkdir(exist_ok=True)
    for src, dst_name, files in rounds:
        dst = EXAMPLES / dst_name
        dst.mkdir(parents=True, exist_ok=True)
        # 先清掉目标目录里旧的样例文件，避免改名后残留
        for old in dst.glob("*"):
            if old.is_file():
                old.unlink()
        for name in files:
            p = src / name
            if not p.exists():
                print(f"[skip] 缺文件 {p}")
                continue
            raw = p.read_text(encoding="utf-8")
            (dst / name).write_text(scrub(raw), encoding="utf-8")
            print(f"[ok] {dst_name}/{name}  ({len(raw)} chars)")
    # line 文件第二轮可能叫别的，兜底：若缺则补一个 free
    for _, dst_name, _ in ROUNDS:
        line = EXAMPLES / dst_name / "line"
        if not line.exists():
            line.write_text("free\n", encoding="utf-8")
            print(f"[add] {dst_name}/line")


if __name__ == "__main__":
    main()
