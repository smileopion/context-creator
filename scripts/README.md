# 脚本说明

本目录含两个纯标准库脚本（Python 3 即可运行）：`style_picker.py`（风格推荐）与 `iterate.py`（自我迭代引擎）。

## 风格推荐 `style_picker.py`

当用户未指定风格时，输出 2~4 个风格小选项（综合场景、主题关键词、已学偏好）。

```bash
python scripts/style_picker.py --scene xiaohongshu --topic "控油喷雾" -n 3 --text   # 可读文本
python scripts/style_picker.py --scene wechat --topic "行业趋势" -n 3              # JSON（喂选项卡UI）
```

- `--scene`：xiaohongshu / wechat / email / speech / video
- `--topic`：主题，用于关键词加权
- `-n`：选项数量（默认 3）
- `--text`：输出可读文本；不加则输出 JSON
- 已学偏好风格会置顶并标记 `is_learned_favorite: true`

## 数据文件

- `assets/feedback/feedback-log.jsonl`：逐条反馈（JSONL，追加写入）
- `assets/feedback/learned-patterns.json`：提炼后的模式库（创作前应先读）

## 四个命令

### 1. 记录反馈 `record`

```bash
python scripts/iterate.py record \
  --scene xiaohongshu \
  --topic "降噪耳机" \
  --style "元气种草" \
  --rating 3.5 \
  --hook 2 --concrete 4 --readable 4 \
  --worked "分点清晰" \
  --failed "开头太啰嗦" \
  --fix "前两行直接给结论"
```

参数说明：
- `--scene`：xiaohongshu / wechat / email / speech / video
- `--rating`：综合评分 0~5
- 六维度可选：`--fit --hook --concrete --readable --convert --compliance`
- `--worked`：做得好的地方；`--failed`：做得不好的地方；`--fix`：期望改法

### 2. 提炼模式 `summarize`

```bash
python scripts/iterate.py summarize
```

读取全部反馈，自动更新 `learned-patterns.json`：
- 各场景平均分 `scene_ratings`
- 各场景偏好风格 `style_preferences`
- 应保留 `do_more` / 应规避 `avoid`
- 改进建议 `top_tips`
并打印迭代报告草稿，可追加到 `CHANGELOG.md`。

### 3. 固化经验 `promote`

```bash
python scripts/iterate.py promote
```

把模式库固化为 `references/learned-lessons.md`（创作时可直接读取执行的经验库），**并自动把偏好同步进 `adapters/SYSTEM_PROMPT.md` 的 LEARNED_PREFERENCES 区**——这样其他 AI 平台复制通用提示词时也能带上已学到的偏好，闭合多 AI 兼容迭代回路。

### 4. 单独同步提示词 `sync-prompt`

```bash
python scripts/iterate.py sync-prompt
```

仅把当前偏好同步进 `adapters/SYSTEM_PROMPT.md`（不重新生成经验库）。`promote` 已包含此步骤，通常无需单独调用。

### 5. 查看偏好 `profile`

```bash
python scripts/iterate.py profile
```

打印当前学到的偏好。**每次创作前应读取此文件/运行此命令**，把学到的模式应用到新文案——这是迭代闭环的关键一步。

### 6. 统计 `stats`

```bash
python scripts/iterate.py stats
```

## 迭代闭环

```
创作 -> 交付 + 征集反馈 -> record 记录 -> （定期）summarize 提炼
   ^                                              |
   |______________________________________________|
        下次创作前读 learned-patterns.json 并应用
```

## 融入工作流的约定

AI 使用本技能时：
1. 创作前：若 `learned-patterns.json` 有内容，读取并在本次创作中遵循 do_more/avoid/风格偏好。
2. 交付时：附一句话征集反馈。
3. 收到反馈后：调用 `record` 落盘；反馈足够多时调用 `summarize`。
4. 重要迭代：在 `CHANGELOG.md` 记录版本变更。
