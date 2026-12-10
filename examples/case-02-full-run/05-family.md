# 阶段 5 · 引用族谱（给人看的那张图）

主种子：Dong 等 2022《The effect of Chinese pop background music on Chinese poetry reading comprehension》。脚本产出：`05-family.json`（上游 38 / 下游 63，各两代）。另跑了 4 个种子，结果在 `_raw/family_*.json`。

```text
上游二代                    上游一代                  本体                  下游一代
────────────────────────────────────────────────────────────────────────────────
[The Psychophysiology of Extraversion ─┐
 and Neuroticism 1981]                ├──→ [VirSchool 2011] ─────┐
[Musical distraction × 内外向 1999] ───┘   （背景音乐×沉浸显示   │
                                              对事实记忆）        │
[Test anxiety 1980] ──────────────────────→ [Dong 2022] ─────────┼──→ [歌词语言×阅读 2024]  竞争性解释
                                            （背景音乐×诗词解码） ├──→ [屏幕教师情绪/图片 2025] 混淆变量
                                                                  └─→ [2代：数字阅读分心 meta 2025] 负面证据

[普通话韵律边界声学 2002] ──┐
[汉语声调/重音理论 1973-1994] ─┼──→ [Dynamic Prosodic Grouping 2026]
[英语重音韵律理论 1968-1986] ─┘        （句读边界可被风格/句长改变）
                                          ↑ 旁支：与 Dong 2022 无共同作者，术语隔离

[阅读流畅性/短语边界 1983-2010] ─→ [Ni & Zheng 2026]（停顿干预改善古诗理解）
                                          ↑ 旁支：与韵律声学传统几乎不互引

[韵律生成旋律 2025] ─────────────────→ [LivePoem 2024] ──→ [GenAI 辅助古诗阅读 2026] 竞争性解释
                                          （音乐分镜保持理解）      └→ 分心 +1.40，理解无差异
```

## 新发现且必须引的文献

1. **The influence of musical distraction of varying complexity on the cognitive performance of extroverts and introverts**（1999, DOI 10.1002/(sici)1099-0984(199901/02)13:1<27::aid-per318>3.0.co;2-r）——Dong 2022 的上游二代。24 名内向 + 24 名外向，在复杂/简单音乐/安静条件下做阅读理解、观察与记忆测验，**记忆同时测了即时与 6 分钟延迟**，复杂音乐与人格有显著交互。这正好补上我阶段 1 缺的"延迟记忆 + 调节变量"两个位置，之前完全不知道，必须引。
2. **VirSchool: The effect of background music and immersive display systems on memory for facts learned in an educational virtual environment**（2011, DOI 10.1016/j.compedu.2011.09.002）——上游一代。直接是"背景音乐 × 沉浸显示 × 事实记忆"，与 LivePoem 的多媒体分镜是同一问题的不同材料；OpenAlex 无摘要，需全文核。
3. **Acoustic correlates of hierarchical prosodic boundary in Mandarin**（2002, DOI 10.21437/speechprosody.2002-162）——张等 2026 的上游一代。给出普通话韵律边界的声学相关物（前界延长、音高重置、停顿），可直接拿来操作化我所说的"句读边界对齐"，必须引。
4. **Distractions in digital reading: a meta-analysis of attentional interference effects**（2025, DOI 10.3389/fpsyg.2025.1671214）——下游二代。32 项研究的 meta 分析，Hedges' g = -0.6411，注意干扰显著损害理解；给"无关背景音乐损害难诗"提供了更大的证据底座。
5. **Statistical learning and rhythmic ability in ADHD**（2026, DOI 10.1016/j.actpsy.2026.107622）——下游二代。41 名 ADHD + 118 名对照，考察节奏能力与统计学习；支持把音乐训练/节奏能力作为调节变量 M。

## suspect 实况与规范冲突

| 种子 | 上游 | 上游 suspect | 下游 | 下游 suspect |
|---|---:|---:|---:|---:|
| Dong 2022（主） | 38 | 34（89%） | 63 | 52（83%） |
| Zhang & Wang 2025 | 62 | 41（66%） | 11 | 11（100%） |
| Liang 2024 | 64 | 50（78%） | 2 | 2（100%） |
| Ni & Zheng 2026 | 64 | 16（25%） | 0 | — |
| Zhang 等 2026 | 43 | 11（26%） | 0 | — |

`handoff.md` 规定 suspect 超过 40% 就换种子。换了 4 个之后发现：**有下游的种子 suspect 全都超 40%；suspect 低的种子下游为 0**。这条规则在本领域当前无解，不能靠换种子满足。主族谱保留全部 suspect 标记、不删除，按"先看标记项"使用；具体冲突写进 `REPORT.md`。

## 主干与死胡同

- 主干：背景音乐/韵律 → 注意与工作记忆 → 理解/记忆，横跨心理学、语音学、阅读教育三支。
- 旁支：诗乐关系史与艺术歌曲赏析（中文侧）与实验传统几乎不互引，是术语隔离造成的死胡同，除非作为材料来源，否则不沿它扩展。
- 死胡同：Sonification / 古诗生成类计算机论文，有方法无学习结果，只提供"韵律→旋律"的技术路径。
