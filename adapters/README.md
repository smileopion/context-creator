# 多 AI 平台适配指南

本技能原生为 Skill 格式（`SKILL.md`，WorkBuddy / Claude 可直接识别）。其他 AI 平台通过本目录适配。

## 适配对照表

| 平台 | 机制 | 导入方式 | 联网 | 记忆/迭代 |
|------|------|----------|------|-----------|
| WorkBuddy | Skill | 整个 `content-creator/` 放入 `~/.workbuddy/skills/` | WebSearch/WebFetch | iterate.py 完整支持 |
| Claude (Claude Code) | Skill | 放入 `~/.claude/skills/`，SKILL.md 原生识别 | WebSearch/WebFetch | iterate.py 完整支持 |
| ChatGPT | GPTs / Project 指令 | 复制 `SYSTEM_PROMPT.md` 全文到自定义指令 | Browse（若开启） | 依赖 GPT Memory |
| Gemini | Gems / 系统指令 | 复制 `SYSTEM_PROMPT.md` 全文到 Gem 指令 | Google Search grounding | 会话内记忆 |
| Cursor / Windsurf | `.cursorrules` / Rules | 把 `SYSTEM_PROMPT.md` 内容放入规则文件或 `AGENTS.md` | 依编辑器能力 | 依编辑器能力 |
| 其他（文心/通义/DeepSeek 等） | 系统提示词 | 复制 `SYSTEM_PROMPT.md` 到系统提示词框 | 依平台能力 | 依平台记忆功能 |

## 通用使用（所有平台）

1. 打开 `adapters/SYSTEM_PROMPT.md`，复制全文。
2. 粘贴到目标平台的"自定义指令 / 系统提示词 / 角色设定 / Project 指令"中。
3. 直接提需求，例如：
   - "写一篇小红书种草笔记，主题是降噪耳机，受众是通勤上班族，风格元气种草。"
   - "帮我写一封营销邮件推广我们的新品，受众是老客户，要专业但不生硬。"
   - "来一份 10 分钟的商务汇报演讲稿，主题是年度增长复盘，受众是管理层。"

## 把学到的偏好注入通用 Prompt

`SYSTEM_PROMPT.md` 中的 `LEARNED_PREFERENCES_START/END` 区域已填入当前学到的偏好，且会随迭代自动更新：运行 `python scripts/iterate.py promote` 或 `sync-prompt` 即可把最新偏好同步进去。因此任何平台复制 `SYSTEM_PROMPT.md` 时都会带上迭代记忆。WorkBuddy/Claude 用户无需手动操作，技能会自动读取并同步。

## 平台差异提示

- **联网**：只有具备搜索能力的平台才能真正联网；无搜索能力时通用 Prompt 已内置"标注未核查、禁止编造数字"的降级规则。
- **自我迭代**：完整跨会话迭代依赖文件读写能力（iterate.py）。无文件能力的平台只能做到会话内记忆，需用户手动把反馈规则补进系统提示词。
- **Skill 格式**：`SKILL.md` 的 YAML frontmatter（name/description/agent_created）仅 WorkBuddy/Claude 体系识别；其他平台忽略 frontmatter，用 `SYSTEM_PROMPT.md`。
