# Content Creator · 全能内容创作助手

根据指定的**主题方向 × 受众群体 × 风格偏好**，智能生成多场景高质量文案。内置联网信息增强与自我迭代能力——这是一个"越用越好用"的写作助手。

> 📦 **快速开始**：下载 [`releases/content-creator.zip`](releases/content-creator.zip)，按下方[安装](#-安装)说明放入技能目录即可。
>
> 🌐 **多 AI 兼容**：同时支持 WorkBuddy / Claude Code / ChatGPT / Gemini / Cursor 等，见 [adapters](adapters/README.md)。

## ✨ 核心功能

| 功能 | 说明 |
|------|------|
| 📱 多场景创作 | 小红书种草笔记、公众号深度推文、营销推广邮件、商务汇报演讲稿、短视频口播脚本 |
| 🎯 三维精准控制 | 主题 × 受众 × 风格，风格由五旋钮框架精细调节 |
| 🎨 风格推荐选项 | 未指定风格时自动给出 2~4 个风格小选项一键选，学过的偏好置顶标⭐ |
| 🌐 联网信息增强 | 按需检索热点/数据/竞品/事实，附来源、可核查；无网络时自动降级标注 |
| 🧠 自我迭代 | 记录反馈 → 提炼模式 → 固化经验，下次创作自动应用 |

## 📦 安装

### WorkBuddy / Claude Code（原生 Skill）

把整个 `content-creator/` 目录放入技能目录：

```bash
# WorkBuddy
cp -r content-creator ~/.workbuddy/skills/
# Claude Code
cp -r content-creator ~/.claude/skills/
```

重启后即可自动识别（依据 SKILL.md 的 description 触发）。

### 其他 AI 平台（ChatGPT / Gemini / 文心 / 通义 / DeepSeek 等）

打开 `adapters/SYSTEM_PROMPT.md`，复制全文粘贴到平台的"自定义指令 / 系统提示词 / Project 指令"。详见 `adapters/README.md`。

## 🚀 使用方法

### 触发方式

直接用自然语言提需求，尽量包含 **场景 + 主题 + 受众 + 风格**：

```
写一篇小红书种草笔记，主题是一款降噪耳机，受众是通勤上班族，风格元气种草。
```

```
帮我写一封营销邮件推广新品智能手表，受众是老客户，要专业但不生硬，突出健康监测。
```

```
来一份 10 分钟的商务汇报演讲稿，主题是年度增长复盘，受众是管理层，结论先行。
```

信息不全也没关系：助手只追问真正关键的信息（主题、场景），其余用合理默认值并告知，可直接调整。

**没说风格？会自动给你选项。** 如果你没指定风格，助手不会追问"你想要什么风格"，而是直接给出 2~4 个带说明的风格小选项让你一键选（如"元气种草—热情有梗 / 闺蜜安利—温暖私密 / 干货博主—条理清晰"）。你以前选过的风格会标⭐置顶。懒得选就说"你定"，助手用推荐的首选。

### 想要联网增强时

在需求里加一句即可：

```
结合最近的热点写一篇公众号推文，主题是Citywalk，要有真实数据支撑。
```

助手会先检索，附上参考来源；无法联网时会明确标注"未核查，请发布前复核"。

### 输出内容

每次交付包含：
1. **主稿**（可直接复制使用）
2. **备选标题/开头**（2~3 个，方便 A/B 测试）
3. **创作说明**（策略、来源、已用默认设定）
4. **反馈请求**（一句话）

## 🧠 自我迭代（重点）

这是本技能区别于普通写作提示词的核心。闭环如下：

```
创作 → 交付并征集反馈 → record 记录 → summarize 提炼 → promote 固化
  ↑                                                        │
  └──────────── 下次创作前自动读取经验，应用所学 ──────────────┘
```

### 1. 给出反馈

对结果不满意或满意，直接说：

> "这个开头太啰嗦了，下次前两行直接给结论。"
> "分点加 emoji 这个很好，以后保持。"

### 2. 记录反馈（助手会自动执行，也可手动）

```bash
python scripts/iterate.py record \
  --scene xiaohongshu --style "元气种草" --rating 4 \
  --worked "分点清晰有emoji" --failed "开头太啰嗦" --fix "前两行直接给结论"
```

### 3. 提炼与固化

```bash
python scripts/iterate.py summarize   # 提炼 -> learned-patterns.json
python scripts/iterate.py promote     # 固化 -> references/learned-lessons.md
```

### 4. 自动应用

此后每次创作前，助手都会读取 `learned-patterns.json` 和 `learned-lessons.md`，把学到的 Do More / Avoid / 风格偏好应用到新文案。无需手动操作。

> 查看当前学到的偏好：`python scripts/iterate.py profile`

## 📁 目录结构

```
content-creator/
├── SKILL.md                       # 主控：工作流 + 能力 + 资源索引
├── README.md                      # 本使用说明
├── CHANGELOG.md                   # 版本与迭代记录
├── references/                    # 按需加载的知识库
│   ├── style-framework.md         # 风格五旋钮 + 预设风格包
│   ├── platform-playbooks.md      # 五大平台写作规范
│   ├── research-guide.md          # 联网调研与事实核查
│   ├── quality-rubric.md          # 质量自检清单与评分表
│   └── learned-lessons.md         # 自我迭代产出的经验库（自动生成）
├── assets/
│   ├── templates/                 # 五类可复制文案模板
│   │   ├── xiaohongshu.md
│   │   ├── wechat-article.md
│   │   ├── marketing-email.md
│   │   ├── business-speech.md
│   │   └── video-script.md
│   └── feedback/                  # 迭代数据
│       ├── feedback-log.jsonl     # 反馈日志
│       └── learned-patterns.json  # 提炼后的模式库
├── scripts/
│   ├── style_picker.py            # 风格推荐器（场景+主题+偏好→风格小选项）
│   ├── iterate.py                 # 自我迭代引擎（纯标准库）
│   └── README.md                  # 引擎说明
└── adapters/                      # 多 AI 平台适配
    ├── README.md
    └── SYSTEM_PROMPT.md           # 通用 System Prompt
```

## ❓ 常见问题

- **需要联网吗？** 纯创意类不需要；涉及时效/数据/事实会自动建议联网。无网络也能工作，只是会标注未经核查。
- **自我迭代会改技能文件吗？** 会写入反馈数据和经验库（在 `assets/feedback/` 和 `references/learned-lessons.md`），不改动核心工作流。
- **数据存在哪里？** 全部本地存储在技能目录内，不上传。
- **支持英文创作吗？** 默认中文；需要英文时直接在需求里说明，框架同样适用。

## 📄 许可

MIT License · 自由使用与修改。
