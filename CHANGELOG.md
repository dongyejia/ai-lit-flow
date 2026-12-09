# 更新记录

格式参照 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号遵循语义化版本。

规则很简单：**每次换工具、改阶段、改判断标准，都在这里记一行，写清为什么。** 半年后你自己会需要这些理由。

## [Unreleased]

## [1.0.0] - 2026-12-09

### 新增

- 五阶段流程：找漏 → 建库 → 验证据 → 结构化 → 扩展，见 `flow.md`
- `flow.yml`：阶段与工具的机器可读定义，换工具只改这一处
- 五个阶段的提示词模板，见 `prompts/`
- 三个模板：文献矩阵表、选题卡、综述骨架，见 `templates/`
- `AGENTS.md`：给 AI 助手的入口说明
- `UPSTREAM.md`：fork 之后的同步策略与断开时机

### 说明

- 初始工具选型：Undermind（找漏）、ScienceSpace（建库）、Scite（验证据）、Elicit（结构化）、Research Rabbit（扩展）。每个都在 `flow.yml` 里标了平替和替换触发条件。
- 工具的最后核验时间：2026-12。定价与免费额度变动频繁，接手时请自行复核。
