---
name: ai-synapse-guide
description: >-
  Turns ultra-short, vague 2-to-10-character beginner prompts (like "我想学理财"
  or "我要做一个小游戏") into a clear conversation starter and an interactive
  offline neural conversation web. Use immediately whenever a non-technical user
  wants to learn a domain or build/complete a task, types only a few hesitant
  words, or asks how to start and continue talking to AI to get great results.
---

# 智网引路 · `ai-synapse-guide`

> 专为**「想做一件事或学某个领域、但对着 AI 半天只蹦出寥寥几个字」**的普通人设计：  
> 不把你扔进术语和长文档里，而是直接帮你**把对话开展起来**——立刻给 3 个破冰开场、展开清晰神经元对话网、每颗神经元都配好三轮聊天泡泡，照着复制改两个词就能一路聊到做出成品。

## 何时必须触发

只要用户满足以下任意一条，立即启用本 Skill：
- 只发了 **2–10 个模糊字**（如 `我想学理财`、`我要做一个小游戏`、`想学剪视频`、`我要做汇报`、`想搞懂基金`）；
- 明确说「**不知道从哪下手 / 不知怎么跟 AI 开口 / AI 回了一堆但不知道下一句发啥 / 想做得更好**」；
- 希望把模糊想法展开成可视化的知识点关系网与可复用的 AI 提问对话流。

## 5 步执行流（聚焦“怎么开展对话”，短平快不绕弯）

1. **按需读规范**：阅读 [references/methodology.md](./references/methodology.md) 与 [references/prompt_patterns.md](./references/prompt_patterns.md)；严格按 [references/schema.json](./references/schema.json) 构造数据。
2. **接住寥寥几个字，绝不反问考倒用户**：
   - 不管用户输入多短，立刻拆出 **`conversation_openers`（3 个最常见破冰入口）**：每个入口对应一种普通人真实需求，并自带 **1 句现在就能直接发的第 1 句话（`first_message`）**；
   - 选定一个默认主推入口写入 `anchor.first_prompt_copy`，让用户 3 秒内就能迈出第一步。
3. **构建精炼「神经元对话网」JSON**（写到当前目录 `<slug>_network.json`，节点控制在 **10–14 颗**，保证单屏不拥挤）：
   - `core`（1 颗）：直接接住用户的几个字原话，点明这事真正要做成什么；
   - `foundation`（3–4 颗）：先听懂的人话概念，强制用「生活比喻 + 划掉黑话」；
   - `action`（3–5 颗）：从破冰聊到落地/跑出成品的清晰步骤；
   - `upgrade`（2–4 颗）：从「凑合能看 60 分」到「真好用/拿得出手 95 分」的关键对话动作；
   - `edges`（`11–26` 条）+ `journey`（推荐开聊路线）+ `failure_boundaries`（至少 2 条大实话边界：哪些事实 AI 猜不到、哪些决定不能替人拍板）。
   - **对话气泡质量门禁**：除 `core` 外，每颗节点必须有 **2–3 轮接力话术 `prompts`**（按 `starter` 第 1 句破冰开场 → `advance` 第 2 句顺着推进 → `polish` 第 3 句逼它做得更好排列），每条话术**必须**包含：
     - `message`：大白话口吻 + `[橙底填空括号]`（只留 1–3 个极简填空）；
     - `expected_reply`：用一句话预告「发完这句，AI 大概会回你什么」，消除不知所措感；
     - `why_works`：一句话点破为什么这样聊更有效；
     - 同时配备精简 `better_guide`（`score_60` / `score_95` / `check_item`）。
4. **确定性校验 + 秒级离线渲染**（严禁手写 HTML）：
   ```bash
   python scripts/validate_network.py <slug>_network.json
   python scripts/render_neural_web.py <slug>_network.json --out-dir <输出目录>
   ```
5. **干脆明了交付（绝不堆长篇说教）**：
   - **第一行先接住用户**：用一句话确认「别慌，只打这几个字就够了，我帮你把对话铺好了」；
   - **直接给 3 个破冰入口 + 现在就能复制的第 1 句话**；
   - **给出生成的文件完整路径**：`<主题>_神经元对话网.html`（双击即可点击节点、一键复制聊天泡泡、点亮进度）与 `<主题>_对话手册.md`；
   - **附 1 句大实话边界提醒**。

> 网页端（豆包/Kimi/DeepSeek）无法运行脚本时，直接引导复制仓库根目录的 `STANDALONE_PROMPT.md`。
