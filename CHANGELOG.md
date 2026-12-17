# 更新日志 CHANGELOG

本技能遵循语义化版本。所有版本变更由自我迭代流程驱动：创作 → 反馈 → 提炼 → 固化。

## [1.3.0] - 2026-12-17

### Added
- **风格推荐小选项**：用户未指定风格时，不再开放式追问，而是主动给出 2~4 个带一句话说明的风格选项供一键选择，大幅降低创作门槛。
- 新增 `scripts/style_picker.py`：按 场景 + 主题关键词 + 已学偏好 推荐风格，输出文本或 JSON（可直接喂选项卡 UI）；学过的偏好风格置顶并标注"你上次选过⭐"。
- SKILL.md 新增 Step 1.5「风格推荐小选项」工作流与决策树分支。
- 通用 System Prompt 同步加入 1b「Style options」规则，多 AI 平台同样具备风格推荐能力。
- style-framework.md 新增「场景→推荐风格」决策表。

## [1.2.1] - 2026-12-17

### Fixed
- 通用 System Prompt 的 `LEARNED_PREFERENCES` 区不再停留在"(no feedback learned yet)"——已填入当前学到的偏好，其他 AI 平台复制后即可继承迭代成果。

### Added（自我迭代产出）
- 迭代引擎新增 `sync-prompt` 命令：把偏好写入 `adapters/SYSTEM_PROMPT.md` 的标记区。
- `promote` 现自动调用同步，闭合"跨 AI 平台"的迭代回路：一次提炼，原生 skill 与通用提示词同步更新。

## [1.2.0] - 2026-12-17

### Added（自我迭代产出）
- 迭代引擎新增 `promote` 命令：把学到的模式自动固化为 `references/learned-lessons.md`，让反馈真正改变后续创作，闭合"学习→应用"回路。
- 新增 `references/learned-lessons.md` 经验库：由真实反馈（2 条）生成，含场景风格偏好、Do More / Avoid 清单、重点改进方向。
- 新增六维度评分（契合度/钩子/具体性/可读性/转化力/合规性），反馈可精确到维度。
- 新增多 AI 平台适配目录 `adapters/`（Claude / ChatGPT / Gemini / Cursor）。

### Changed
- SKILL.md：创作前强制读取 `learned-patterns.json` 与 `learned-lessons.md`，确立迭代闭环入口。
- 迭代引擎重构：模块化为 record / summarize / promote / profile / stats 五命令，增强鲁棒性（跳过损坏 JSONL 行）。

## [1.1.0] - 2026-12-17

### Added
- 联网信息增强工作流：热点/数据/竞品/事实核查检索策略，可信度分级与无法联网时的降级方案。
- 自我迭代引擎 `iterate.py` 初版（record / summarize / profile / stats）。

## [1.0.0] - 2026-12-17

### Added
- 初始版本：小红书/公众号/邮件/演讲稿/短视频五场景模板。
- 风格调节五旋钮框架与七套预设风格包。
- 平台写作规范与质量自检清单。
