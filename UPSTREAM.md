# 跟上游同步

你 fork 或 template 之后，原仓库还会继续改。这份文档讲清楚三件事：怎么同步、哪里会冲突、什么时候该停止同步。

## 先说一个前提

**同步不是必须的。** 这套流程的价值在于你按自己的条件改到能用。如果你的工具、学科、写作习惯跟原仓库差得远，同步回来只会增加噪音。

先想清楚你是哪一种：

- **想长期跟着改** → 用 Fork，按下面第 1 节加 upstream
- **只想拿走一版自己维护** → 用 Use this template 或 Download ZIP，**不需要同步**，直接跳到第 4 节
- **还没想好** → 先按 1 节配好，放在那儿不用也没成本

## 1. 加一个 upstream 远程

如果是 fork 来的：

```bash
git remote add upstream https://github.com/dongyejia/ai-lit-flow.git
git remote -v          # 应该看到 origin 和 upstream 两个
```

如果是用 template 生成的，**两个仓库的历史是无关的**（template 生成的是全新历史），直接 merge 会要求 `--allow-unrelated-histories`，冲突会非常多。这种情况建议不要 merge，改用第 3 节的"精确摘取"。

## 2. 拉取更新

```bash
git fetch upstream
git log --oneline HEAD..upstream/main      # 先看有什么新东西，不合并
git diff HEAD..upstream/main --stat        # 看改了哪些文件
```

想合并的时候：

```bash
git merge upstream/main
```

**先看再合。** 直接 merge 不看内容，冲突糊在一起之后，你分不清哪些是上游的改动、哪些是你自己的。

## 3. 精确摘取（推荐给已经有本地改动的人）

如果 `flow.yml` 和 `README.md` 你已经改过，整仓 merge 一定会冲突在关键位置。更省事的做法是按文件挑：

```bash
git checkout upstream/main -- prompts/3-evidence.md
git commit -m "sync: 更新阶段 3 提示词"
```

只拿你要的那几个文件，`flow.yml` 自己手动对照改。这样永远不会产生冲突，代价是每次要多花五分钟看 diff。

## 4. 什么时候该断开

出现下面任一情况，同步的成本就超过收益了，建议直接断开（`git remote remove upstream`）：

- 你改过的文件超过一半
- 你的五阶段结构和上游已经不一样（增删了阶段、调了顺序）
- 连续两次 merge 都花了半小时以上处理冲突
- 你已经开始在 `notes/` 里积累真实研究了——那时候你更需要稳定，不需要新功能

断开之后仍然可以"读"上游：偶尔去看一眼 `CHANGELOG.md`，觉得某条提示词写得好，手动复制过来。这比 merge 便宜得多。

## 5. 冲突高发区

按经验排序，这几处最容易撞：

| 文件 | 为什么容易冲突 | 建议 |
|---|---|---|
| `flow.yml` | 每个人换的工具都不一样 | **永远不 merge 这个文件**，手动对照改 |
| `README.md` | 你会改"怎么拿走"那几节，加自己的署名 | 手动挑改动 |
| `.gitignore` | 每个人想排除的东西不同 | 手动挑改动 |
| `prompts/*.md` | 你会按自己学科改措辞 | 一般能自动合并，冲突了优先保留你的 |
| `flow.md` | 方法论正文，改动频率低 | 通常可以安全合并 |

一条经验：**离"你的个人条件"越近的文件，越不要 merge。** `flow.yml`、`README.md`、`.gitignore` 都属于这一类；`flow.md` 和 `prompts/` 相对通用，可以跟着上游走。
