# 智网引路 · `ai-synapse-guide`

> **想做一件事，或想学一个新领域，不知从何下手、对着 AI 半天只蹦出寥寥几个字？**  
> 这个 Skill 专门帮你**把 2–10 个模糊汉字，直接展开成「可点击的神经元对话网」和三轮现成消息**——第 1 句怎么破冰、第 2 句怎么往下推、第 3 句怎么逼 AI 做得更好，一眼看穿并一键复制。

---

## 一、让你的 AI Agent 自动部署（最省事，复制一句话就行）

直接把下面这句话发给你的 **Codex / Claude Code / Antigravity / OpenCode**（仓库公开后即可一键识别安装）：

```text
帮我从 https://github.com/zhimingai2-cpu/omnipotent-talk 自动安装 ai-synapse-guide 这个 skill
```

或者在终端里直接用 `skills` CLI 一键安装：

```bash
npx skills add zhimingai2-cpu/omnipotent-talk
```

### 想装完立刻试？（对 Agent 说寥寥几个字就行）
- 学新领域：*`我想学理财`*
- 做一件具体事：*`我要做一个小游戏`*
- 改职场难题：*`我要做季度汇报`*

---

## 二、只用豆包 / Kimi / DeepSeek 网页版？（免安装纯对话版）

如果你电脑上没装 Agent 工具，打开本仓库的 [STANDALONE_PROMPT.md](./STANDALONE_PROMPT.md)，全选复制整段提示词，把最后一行的 `[这里替换成你只打得出几个字的想法]` 改成你的几个字，直接发给网页版 AI 即可使用。

---

## 三、它到底解决什么痛点？

普通人卡住的地方往往不是“AI 不够强”，而是：
1. **对着输入框发呆**：脑袋里只有 `我想学理财`、`我要做一个小游戏` 这几个字，不知道第一句该怎么开口；
2. **收到长篇大论就关掉**：裸问 AI 往往直接吐出几千字干巴巴的清单或黑话，不知道下一句怎么接着聊；
3. **不知道怎么把事做到更好**：勉强能用和做出彩之间，缺的是「第 2 句喂什么、第 3 句怎么挑刺」。

`ai-synapse-guide` 做三件事：
- **接住极简输入**：哪怕只输入 2–10 个字，先给出 **3 个最常见的破冰开场方向** 和 **第 1 句现在就能发的现成话术**；
- **展开神经元对话网**：把整件事拆成 `核心锚点 → 先懂概念 → 推进步骤 → 做得更好` 四个层级（10–15 颗清晰节点），点开任意一颗神经元，右侧像聊天气泡一样排好「**第 1 句开场 → 第 2 句推进 → 第 3 句做得更好**」与「**AI 大概会回你什么**」，填好橙底括号就能直接复制粘贴继续聊；
- **AI 拆解 + 确定性秒级渲染**：模型只负责拆解结构化 JSON，本地 Python 脚本（无任何外部网络依赖）秒级校验并生成 100% 离线单文件 `*_神经元对话网.html` 和 `*_对话手册.md`。

---

## 四、仓库结构与本地验证

```text
ai-synapse-guide/
├── README.md
├── LICENSE
├── STANDALONE_PROMPT.md                  # 豆包/Kimi/DeepSeek 免安装纯对话版
├── examples/                             # 实测案例（我想学理财 / 我要做一个小游戏）
└── skills/
    └── ai-synapse-guide/
        ├── SKILL.md                      # Agent 自动发现与执行协议
        ├── references/
        │   ├── schema.json               # JSON 结构强约束
        │   ├── methodology.md            # 对话展开与去黑话规范
        │   └── prompt_patterns.md        # 三轮聊天气泡接力配方
        ├── scripts/
        │   ├── validate_network.py       # 结构与连通性校验
        │   └── render_neural_web.py      # 离线交互 HTML + MD 渲染器
        └── assets/
            └── neural_template.html      # 零外部依赖交互前端模板
```

手动验证命令：

```bash
python skills/ai-synapse-guide/scripts/validate_network.py <your_network.json>
python skills/ai-synapse-guide/scripts/render_neural_web.py <your_network.json> --out-dir ./out
```

---

## 五、诚实边界声明

- AI 看不到你没发给它的真实前提（如你自己的真实收支账本、公司内部报销/汇报口径、具体的体检报告）；遇到这类问题，知识网会标红提醒你必须补充真实材料；
- 涉及真金白银投资下单、合同法律签字、医疗用药诊断，AI 只能帮你理清思路和准备要问专业人士的问题，不能替代本人和持证专业人士拍板。
