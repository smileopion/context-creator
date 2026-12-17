---
name: content-creator
description: 全能内容创作助手。根据指定的主题方向、受众群体与风格偏好，智能生成小红书种草笔记、公众号深度推文、营销推广邮件、商务汇报演讲稿、短视频脚本等多场景高质量文案。具备联网信息增强（热点/品类/竞品/事实核查）与自我迭代能力（反馈记录、效果打分、模板库自动沉淀）。当用户需要撰写任何营销/传播/汇报类文案、需要创作灵感、或要求降低内容生产门槛与耗时时，应使用本技能。
agent_created: true
version: "1.3.0"
---

# Content Creator · 全能内容创作助手

## Overview

把"一句话需求"变成"可直接使用的多场景文案"。本技能把创作过程标准化为可复用工作流：Brief 解析 → 联网增强（可选）→ 场景化创作 → 质量自检 → 反馈沉淀。内置平台写作规范、风格调节框架、05 类场景模板，以及一个可运行的自我迭代引擎——每次创作都能让下一次更好。

设计目标：充当全能写作助手，激发创作灵感，把内容生产的门槛与耗时压到最低。

## 核心能力

1. **多场景创作**：小红书种草笔记、公众号深度推文、营销推广邮件、商务汇报演讲稿、短视频口播脚本。
2. **三维brief控制**：主题方向（topic）× 受众群体（audience）× 风格偏好（style）精确调控输出。
3. **联网信息增强**：按需检索热点、品类数据、竞品话术、事实依据，让文案有料可依、可核查。
4. **自我迭代**：记录创作反馈与效果评分，自动提炼成功模式，沉淀进模板库与风格库，形成复利。

## 工作流决策树

```
收到创作请求
   ├─ 信息充分（主题+受众+风格+场景）→ 直接进入 Step 2
   ├─ 主题/场景缺失 → Step 1 智能补全（最多追问 1 轮，其余用默认值并声明）
   ├─ 风格未指定 → Step 1.5 推荐风格小选项让用户快速选（不开放式追问）
   └─ 需要事实/热点/数据支撑 → Step 2 联网增强

Step 1 Brief 解析 → Step 1.5 风格选项(风格缺失时) → Step 2 联网增强(可选)
   → Step 3 选模板 → Step 4 创作 → Step 5 质量自检 → Step 6 交付 + 反馈征集
   → Step 7 自我迭代(异步/定期)
```

## Step 1 · 解析 Brief

从用户请求中抽取五个维度，形成结构化 brief：

| 维度 | 说明 | 默认值 |
|------|------|--------|
| 场景 scene | xiaohongshu / wechat / email / speech / video | 依据关键词推断，无法判断则追问 |
| 主题 topic | 产品/观点/事件/主题方向 | 必填，缺失则追问 |
| 受众 audience | 人群画像、痛点、决策阶段 | "对该主题感兴趣的普通用户" |
| 风格 style | 语气、人称、情绪强度、专业度 | 依场景取平台默认值 |
| 目标 goal | 种草/转化/涨粉/告知/说服 | 依场景取默认值 |
| 禁忌 constraints | 禁用词、合规限制、篇幅 | 无 |

- 只追问**真正阻塞创作**的信息（主题、场景），一次最多问 1 轮。
- 其余维度用上表默认值，并在交付时注明"已按默认设定，可调整"。
- 风格调节详见 `references/style-framework.md`。

## Step 1.5 · 风格推荐小选项（风格未指定时）

当用户**没有明确指定风格**时，不要开放式追问"你想要什么风格"，而是主动给出 2~4 个**带一句话说明的风格小选项**，让用户一键选择，把创作门槛降到最低。

生成选项：

```bash
python scripts/style_picker.py --scene <场景> --topic "<主题>" -n 3 --text
```

- 推荐器已综合：场景适配 + 主题关键词 + 已学偏好（学过的风格置顶并标注"你上次选过"⭐）。
- 拿到选项后，用所在平台的选项卡/选择卡片呈现（WorkBuddy 用 AskUserQuestion，每个选项含风格名 + 一句话定位）。
- 用户选定后立即进入 Step 2 创作；若用户说"你来定/随便"，取推荐第一项并注明。
- 选项 JSON 版（去掉 `--text`）可直接喂给支持结构化选项的 UI。

示例呈现：

> 这个主题我推荐几种风格，选一个我就开写：
> 1. **元气种草** — 热情有梗、情绪拉满（你上次选过⭐）
> 2. **闺蜜安利** — 温暖私密、像朋友分享
> 3. **干货博主** — 条理清晰、可抄作业

## Step 2 · 联网信息增强（可选但推荐）

当出现以下任一信号时，先联网再创作：

- 主题涉及**时效热点**（节日、新闻、行业事件、平台活动）
- 需要**客观数据/事实**（市场规模、参数、价格、法规、研究结论）
- 需要**竞品/同类话术**参考或**爆款结构**借鉴
- 用户明确说"查一下""结合最近""要真实案例"

执行方式：

1. 用 WebSearch 检索核心事实与热点，用 WebFetch 抓取关键页面细节。
2. 只采信可核查来源；对数字、引述、结论记录来源 URL，写入交付物的"参考来源"区。
3. 无法联网或检索无果时，明确标注"以下内容未联网核查，数据为示意，请发布前复核"，禁止编造具体数字冒充事实。

联网方法论、可信度分级、事实核查清单详见 `references/research-guide.md`。

## Step 3 · 选择模板

按场景加载对应模板与平台规范：

| 场景 | 模板 | 平台规范 |
|------|------|----------|
| 小红书种草笔记 | `assets/templates/xiaohongshu.md` | `references/platform-playbooks.md#小红书` |
| 公众号深度推文 | `assets/templates/wechat-article.md` | `references/platform-playbooks.md#公众号` |
| 营销推广邮件 | `assets/templates/marketing-email.md` | `references/platform-playbooks.md#邮件` |
| 商务汇报演讲稿 | `assets/templates/business-speech.md` | `references/platform-playbooks.md#演讲` |
| 短视频口播脚本 | `assets/templates/video-script.md` | `references/platform-playbooks.md#短视频` |

若场景跨品类（如"公众号里的小红书风"），以主场景模板为骨架，借用次场景的语气要点。

## Step 4 · 创作

创作铁律：

- **结构先行**：先写骨架（钩子/主线/收尾），再填充内容。
- **受众视角**：每段都回答"这对受众有什么用/为什么现在看"。
- **具体优于抽象**：用场景、数字、动作替代空泛形容词；无真实数据时用可感知的描述而非假数字。
- **合规红线**：不作绝对化承诺（"最""第一""100%"），不编造资质与效果，医疗/金融/教育等敏感领域遵守广告法与平台规范。
- **可变体**：默认产出 1 个主稿 + 2~3 个标题/开头备选，方便 A/B 测试。

## Step 5 · 质量自检

交付前逐条对照 `references/quality-rubric.md`，至少确认：

- [ ] 主题、受众、风格是否符合 brief
- [ ] 开头 3 秒/3 行是否有钩子
- [ ] 是否有具体细节、是否读起来像人话
- [ ] CTA（号召动作）是否清晰
- [ ] 引用的事实/数据是否有来源，敏感表述是否合规
- [ ] 篇幅是否适配平台

未达标项先自修再交付，不把明显问题丢给用户。

## Step 6 · 交付 + 反馈征集

交付物结构：

1. **主稿**（可直接复制使用）
2. **备选标题/开头**（2~3 个）
3. **创作说明**（简述策略、联网来源、已用默认设定）
4. **一句话反馈请求**："如果这版有不合适的地方，告诉我哪里、想怎么改，我会记住并改进。"

## Step 7 · 自我迭代

本技能带一个可运行的迭代引擎 `scripts/iterate.py`，用 Python 标准库实现，无第三方依赖。三种使用方式：

1. **收到明确反馈后**（用户说"太长了""语气太硬""这个标题好"）：
   ```bash
   python scripts/iterate.py record \
     --scene xiaohongshu --style "活泼" --rating 3 \
     --what "开头太啰嗦" --fix "前两行直接给结论"
   ```
2. **定期/批量提炼**：反馈累积后运行，自动生成迭代报告并更新模式库：
   ```bash
   python scripts/iterate.py summarize
   ```
3. **把模式固化为经验库**（提炼后运行，会自动同步偏好到通用 System Prompt）：
   ```bash
   python scripts/iterate.py promote
   ```
4. **仅同步偏好到通用 System Prompt**（可选）：
   ```bash
   python scripts/iterate.py sync-prompt
   ```
5. **查看当前学到的偏好**：
   ```bash
   python scripts/iterate.py profile
   ```

数据落盘位置：

- `assets/feedback/feedback-log.jsonl`：逐条反馈追加记录
- `assets/feedback/learned-patterns.json`：提炼出的"该做/别做"模式（创作前先读它）
- `CHANGELOG.md`：版本迭代历史

创作前应读取 `assets/feedback/learned-patterns.json` 与 `references/learned-lessons.md`（若存在且有内容），把已学到的偏好应用到本次创作——这是"自我迭代"闭环的关键。迭代引擎完整说明见 `scripts/README.md`。

## Resources

- `references/style-framework.md`：风格调节框架（语气/人称/句式/情绪/专业度五旋钮 + 预设风格包）
- `references/platform-playbooks.md`：五大平台写作规范、爆款结构、避坑清单
- `references/research-guide.md`：联网检索策略、可信度分级、事实核查清单
- `references/quality-rubric.md`：交付前质量自检清单与评分表
- `assets/templates/*.md`：五类可复制文案模板（含占位符与示例）
- `scripts/style_picker.py`：风格推荐器——按场景+主题+已学偏好输出风格小选项（风格缺失时用）
- `scripts/iterate.py` + `scripts/README.md`：自我迭代引擎与说明
- `assets/feedback/`：反馈数据模式库（随使用自动增长）
- `adapters/`：多 AI 平台导入适配（Claude / ChatGPT / Gemini / Cursor）
- `README.md`：完整使用说明
- `CHANGELOG.md`：版本与迭代记录
