# 阶段 1 · 找漏

> 练习题来源：`<课堂材料>/定题汇报.html` 里的新矛盾。
> 本文件只放结论与依据，检索原始数据在 `_oa_matrix.json`、`_oa_targeted.json`、`_pubmed_matrix.json`。

## 缺口陈述

等时序列里，使听者报告的**重拍位置**从默认位置翻转到物理重音位置所需的强度增量，以及该阈值随音乐训练年限的变化，尚无定量研究报告。

## 判断依据

**检索范围**：OpenAlex（带 key，双过滤器布尔）、PubMed（`[tiab]` 布尔）。中文库（CNKI）无访问，未检索。

**主矩阵**（7 个现象词 × 5 个操作词，35 组，`_oa_matrix.json`）。与"强度"直接相关的几组：

| 组合 | 命中 |
|---|---|
| beat perception × accent strength | 0 |
| subjective accentuation × accent strength | 0 |
| perceptual center × accent strength | 0 |
| intensity accent × accent strength / reversal / threshold / psychometric / music training | 全 0 |
| metrical accent × accent strength | 1 |
| pitch accent × accent strength | 1 |

**零结果不能直接当缺口，理由有二，必须先说清**：

1. **术语污染。** `accent` 在英文里同时是"口音""音高重音"。矩阵里 `pitch accent` 组命中 14 条，几乎全是英语、日语、巴斯克语的韵律研究；`beat perception` 组里混进"heart beat perception"（心跳内感受）。所以上表的 0 有一部分是"词被别的领域占用了"，不是"没人做"。
2. **词表漏了关键说法。** 真正最接近的一篇用的是 `accent limen` 和 `JND`，不在矩阵词表里，是靠 12 组定向补查（`_oa_targeted.json`）才捞到的。

**定向补查后，最近的三篇（都不是这个缺口）**：

- **Walls 1994**（`10.2307/3345335`）：7 音等时军鼓序列，测"accent limen"——80% 判据下察觉某一声被加重所需的强度增量；51 名非音乐专业女性；结论是 accent limen 与年龄相关、与强度 JND 无关。**测的是"察觉有重音"，不是"重拍位置翻转"。**
- **Ellis & Jones 2009**（`10.1037/a0013482`）：13 音旋律，变化 melodic accent 与 temporal accent 的**幅度**，让被试评"节拍清晰度"；结论是幅度越大越清晰。**变量是幅度，结局是清晰度评分，没有翻转位置，也没测强度型重音。**
- **Bouwer et al. 2018**（`10.1371/journal.pone.0190322`）：重音的**有无与位置**（拍上/拍外）× 音乐训练，测"找拍子的难度"评分；结论是拍上重音对专家帮助更大。**已触及训练调节，但操作的是位置而非强度量级。**

三篇合起来说明：**强度差能不能造出重音（能）、重音在不在拍上影不影响找拍（影响）、专家更吃重音（是）——这三件事都有答案；"多大强度才把重拍位置翻过去"这一格是空的。**

**可靠性判断（我的判断，附我的错法）**：我认为这个缺口成立，置信度中等偏上，不是确证。如果我错，最可能错在两处：一是存在用 `accent limen` + `beat shift` 组合表述、但摘要里没同时出现这两个词的论文，我的布尔检索抓不到；二是中文文献里可能已经有人做过心理物理曲线，我没检索 CNKI。

## 反证条件

出现下列任一情况，这句话不成立，缺口作废或收窄：

1. 任何一篇报告了"强度增量—报告重拍位置"的心理物理曲线，哪怕只测了一个速度、一组被试。
2. 任何一篇把 accent limen 与 beat position shift 直接挂钩的研究——出现即收窄为只剩"训练年限是否调节该阈值"这一半。
3. 中文核心期刊里已有同题研究（本次未检索 CNKI，这是本陈述最大的外部风险）。
