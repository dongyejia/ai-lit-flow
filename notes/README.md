# notes

你的工作区。每跑一个题目，在这里建一个文件夹。

文件名与阶段编号绑定，**不要改名**——下游脚本和 `handoff.md` 的校验规则都按名字找：

```
notes/
└─ 2026-12-题目简称/
   ├─ line              这轮走哪条线：free 或 paid
   ├─ 01-gap.md         缺口陈述（四段：陈述 / 依据 / 可靠性自评 / 反证条件）
   ├─ 02-library.bib    文献库（BibTeX）
   ├─ 03-citations.csv  攻击清单（cited_paper,doi,year,stance,evidence）
   ├─ 04-matrix.csv     文献矩阵
   └─ 05-family.json    引用族谱
```

格式细节以 `handoff.md` 为准。这个目录**默认不入库**（`.gitignore` 里排除了 `notes/*`，只保留本文件）。原因是里面通常有未发表的选题、未核实的判断、别人的研究材料，不适合公开。

所以：fork 之后，你在 `notes/` 里的所有工作都只存在本地，不会被推上去，也不会出现在你的公开提交历史里。

如果你想要版本管理，单独给 `notes/` 建一个私有仓库，用 submodule 或者干脆另开一个目录。
