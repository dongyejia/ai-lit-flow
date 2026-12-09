# 更新记录

格式参照 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号遵循语义化版本。

规则很简单：**每次换工具、改阶段、改判断标准，都在这里记一行，写清为什么。** 半年后你自己会需要这些理由。

## [Unreleased]

## [1.1.0] - 2026-12-09

### 新增

- `handoff.md`：五个阶段的交接文件规范。每阶段一份文件，写明谁产生、最小格式、校验规则、缺文件时的操作单。目的是让工具退成"数据来源"，流程不依赖任何具体网站
- `SKILL.md`：当 skill 用时的入口，含三条硬约束（不编文献、不替人下判断、每阶段报跑通状态）
- `scripts/build_matrix.py`：阶段 4 从 BibTeX 拉 OpenAlex 元数据，生成矩阵骨架，分析列留空
- `scripts/expand.py`：阶段 5 沿引文双向遍历，走 OpenAlex 的 `referenced_works` 与 `cited_by_api_url`
- `flow.yml` 每个阶段增加 `handoff` 字段，指向该阶段的交接文件

### 说明

- 第 4、5 阶段不再必须依赖 Elicit 和 Research Rabbit。批量抽字段和双向遍历用开放接口几十行脚本即可，且可重复、可存版本。两家仍留在 `flow.yml` 的 tools 列表里，作为有图形界面时的选择
- Semantic Scholar 的 Graph API 字段更细，但免 key 限速严（实测容易 429），脚本默认走 OpenAlex
- 第 1、2、3 阶段仍是半自动：检索、整库对话、citation statement 属各家独家数据，无开放接口，只能人工导出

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
