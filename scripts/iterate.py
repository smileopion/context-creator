#!/usr/bin/env python3
"""
content-creator 自我迭代引擎 (Self-Iteration Engine)

纯 Python 标准库实现，无第三方依赖。功能：
  record    记录一条创作反馈（追加到 JSONL）
  summarize 提炼反馈 -> 更新 learned-patterns.json + 生成迭代报告草稿
  promote   把学到的模式固化为经验库 + 同步到通用 System Prompt
  sync-prompt 把学到的偏好写入 SYSTEM_PROMPT.md 的 LEARNED_PREFERENCES 区
  profile   打印当前学到的偏好（供创作前读取）
  stats     统计概览

设计目的：让每次创作反馈都能沉淀为可复用的模式，实现技能"越用越好"。
"""

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

# ---------- 路径配置 ----------
ROOT = Path(__file__).resolve().parent.parent
FEEDBACK_DIR = ROOT / "assets" / "feedback"
FEEDBACK_LOG = FEEDBACK_DIR / "feedback-log.jsonl"
PATTERNS_FILE = FEEDBACK_DIR / "learned-patterns.json"
CHANGELOG = ROOT / "CHANGELOG.md"
LESSONS = ROOT / "references" / "learned-lessons.md"
SYSTEM_PROMPT = ROOT / "adapters" / "SYSTEM_PROMPT.md"

MARK_START = "<!-- LEARNED_PREFERENCES_START -->"
MARK_END = "<!-- LEARNED_PREFERENCES_END -->"

DIMS = ("fit", "hook", "concrete", "readable", "convert", "compliance")
DIM_CN = {
    "fit": "契合度", "hook": "钩子", "concrete": "具体性",
    "readable": "可读性", "convert": "转化力", "compliance": "合规性",
}


def _now():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _ensure():
    FEEDBACK_DIR.mkdir(parents=True, exist_ok=True)


def _load_entries():
    if not FEEDBACK_LOG.exists():
        return []
    entries = []
    with FEEDBACK_LOG.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                entries.append(json.loads(line))
            except json.JSONDecodeError:
                continue  # 跳过损坏行，保证鲁棒
    return entries


def _empty_patterns():
    return {
        "version": 1,
        "updated_at": None,
        "total_feedback": 0,
        "do_more": [],          # 高频优点 / 应保留
        "avoid": [],            # 高频问题 / 应规避
        "style_preferences": {},  # 场景 -> 偏好风格
        "scene_ratings": {},    # 场景 -> 平均分
        "top_tips": [],         # Top 改进建议
    }


def _load_patterns():
    if PATTERNS_FILE.exists():
        try:
            return json.loads(PATTERNS_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return _empty_patterns()


# ---------- record ----------
def cmd_record(args):
    _ensure()
    entry = {
        "ts": _now(),
        "scene": args.scene or "",
        "topic": args.topic or "",
        "style": args.style or "",
        "rating": args.rating,
        "dims": {},
        "what_worked": args.worked or "",
        "what_failed": args.failed or "",
        "fix": args.fix or "",
        "note": args.note or "",
    }
    for d in DIMS:
        val = getattr(args, d, None)
        if val is not None:
            entry["dims"][d] = val
    with FEEDBACK_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(f"[OK] 已记录反馈 #{_load_entries().__len__()} -> {FEEDBACK_LOG}")
    print("   提示：积累若干条后运行 `iterate.py summarize` 进行提炼。")


# ---------- summarize ----------
def cmd_summarize(args):
    entries = _load_entries()
    if not entries:
        print("[!] 暂无反馈记录，先运行 record 添加。")
        return

    pat = _load_patterns()
    pat["updated_at"] = _now()
    pat["total_feedback"] = len(entries)

    # 1) 场景平均分（rating 或各维度均值）
    scene_groups = defaultdict(list)
    for e in entries:
        score = e.get("rating")
        if score is None and e.get("dims"):
            vals = list(e["dims"].values())
            score = sum(vals) / len(vals) if vals else None
        if score is not None:
            scene_groups[e.get("scene") or "通用"].append(float(score))
    pat["scene_ratings"] = {
        s: round(sum(v) / len(v), 2) for s, v in scene_groups.items()
    }

    # 2) 场景 -> 风格偏好（计数取最高）
    style_groups = defaultdict(Counter)
    for e in entries:
        if e.get("style") and e.get("scene"):
            style_groups[e["scene"]][e["style"]] += 1
    pat["style_preferences"] = {
        scene: counter.most_common(1)[0][0]
        for scene, counter in style_groups.items()
    }

    # 3) 提炼 do_more / avoid（按高分/低分分组词频）
    worked_high, failed_low = [], []
    for e in entries:
        score = e.get("rating") or 0
        if e.get("what_worked"):
            worked_high.append((score, e["what_worked"].strip()))
        if e.get("what_failed"):
            failed_low.append((score, e["what_failed"].strip()))
        if e.get("fix") and (score is not None and score <= 3):
            failed_low.append((score, "应改进：" + e["fix"].strip()))

    def top(pairs, n=8):
        # 以出现次数降序，分数作为次要排序
        c = Counter(text for _, text in pairs)
        return [t for t, _ in c.most_common(n)]

    pat["do_more"] = top(worked_high)
    pat["avoid"] = top(failed_low)
    pat["top_tips"] = _build_tips(pat, entries)

    PATTERNS_FILE.write_text(
        json.dumps(pat, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    report = _make_report(pat, entries)
    print("[OK] 已更新 ->", PATTERNS_FILE)
    print("\n===== 迭代报告草稿 =====")
    print(report)
    print("\n提示：可将报告要点追加到 CHANGELOG.md。")


def _build_tips(pat, entries):
    tips = []
    # 找出评分最低的维度
    dim_scores = defaultdict(list)
    for e in entries:
        for d, v in e.get("dims", {}).items():
            dim_scores[d].append(float(v))
    if dim_scores:
        worst = sorted(
            ((sum(v) / len(v), d) for d, v in dim_scores.items())
        )[0]
        tips.append(f"重点提升维度：**{worst[1]}**（均分 {worst[0]:.2f}）")
    low = [e for e in entries if (e.get("rating") or 5) <= 3]
    if low:
        tips.append(f"累计 {len(low)} 条低分反馈，创作前务必读取 avoid 清单并规避。")
    if pat["style_preferences"]:
        tips.append("已记住各场景偏好风格，创作时优先沿用；用户另有指定时以用户为准。")
    return tips


def _make_report(pat, entries):
    lines = ["## 自动迭代报告", f"- 生成时间：{pat['updated_at']}",
             f"- 累计反馈：{pat['total_feedback']} 条"]
    if pat["scene_ratings"]:
        lines.append("\n### 场景平均分")
        for s, v in sorted(pat["scene_ratings"].items()):
            lines.append(f"- {s}: {v}")
    if pat["do_more"]:
        lines.append("\n### 应保留（do more）")
        lines += [f"- {x}" for x in pat["do_more"]]
    if pat["avoid"]:
        lines.append("\n### 应规避（avoid）")
        lines += [f"- {x}" for x in pat["avoid"]]
    if pat["top_tips"]:
        lines.append("\n### 改进建议")
        lines += [f"- {x}" for x in pat["top_tips"]]
    return "\n".join(lines)


# ---------- sync-prompt ----------
def _preference_block(pat):
    """把模式库渲染成可嵌入 System Prompt 的偏好文本。"""
    if not pat.get("total_feedback"):
        return "(no feedback learned yet)"
    lines = [
        f"Learned from {pat['total_feedback']} feedback item(s), updated {pat['updated_at']}.",
        "Apply the following to every piece unless the user explicitly overrides:",
    ]
    if pat.get("style_preferences"):
        lines.append("Preferred style by scene:")
        for s, st in pat["style_preferences"].items():
            lines.append(f"  - {s}: use '{st}' style")
    if pat.get("do_more"):
        lines.append("Do more (keep these):")
        lines += [f"  + {x}" for x in pat["do_more"]]
    if pat.get("avoid"):
        lines.append("Avoid (do NOT do these):")
        lines += [f"  - {x}" for x in pat["avoid"]]
    if pat.get("top_tips"):
        lines.append("Focus areas:")
        lines += [f"  * {x}" for x in pat["top_tips"]]
    return "\n".join(lines)


def sync_system_prompt(pat=None, verbose=True):
    """把学到的偏好写入 SYSTEM_PROMPT.md 的 LEARNED_PREFERENCES 标记区。"""
    pat = pat or _load_patterns()
    if not SYSTEM_PROMPT.exists():
        if verbose:
            print("[!] 未找到 SYSTEM_PROMPT.md，跳过同步。")
        return False
    text = SYSTEM_PROMPT.read_text(encoding="utf-8")
    if MARK_START not in text or MARK_END not in text:
        if verbose:
            print("[!] SYSTEM_PROMPT.md 缺少 LEARNED_PREFERENCES 标记，跳过。")
        return False
    block = _preference_block(pat)
    pattern = re.compile(
        re.escape(MARK_START) + r".*?" + re.escape(MARK_END), re.DOTALL
    )
    replacement = f"{MARK_START}\n{block}\n{MARK_END}"
    new_text = pattern.sub(replacement, text, count=1)
    SYSTEM_PROMPT.write_text(new_text, encoding="utf-8")
    if verbose:
        print("[OK] 已同步偏好 ->", SYSTEM_PROMPT)
    return True


def cmd_sync_prompt(args):
    pat = _load_patterns()
    if pat["total_feedback"] == 0:
        print("[!] 暂无学习到的偏好（无反馈数据），未改动 System Prompt。")
        return
    sync_system_prompt(pat)


# ---------- promote ----------
def cmd_promote(args):
    """把学到的模式固化为 references/lessons-learned.md（自我迭代落地）。"""
    pat = _load_patterns()
    if pat["total_feedback"] == 0:
        print("[!] 暂无反馈可沉淀，先 record + summarize。")
        return
    lines = [
        "# 经验库 · Lessons Learned（自动生成）",
        "",
        "> 本文件由 `iterate.py promote` 从反馈中自动生成，",
        "> 是技能自我迭代的产物。创作前必须读取并遵循。",
        f"> 累计反馈：{pat['total_feedback']} 条 | 更新：{pat['updated_at']}",
        "",
    ]
    if pat.get("style_preferences"):
        lines += ["## 各场景偏好风格", ""]
        for s, st in pat["style_preferences"].items():
            lines.append(f"- **{s}**：优先采用「{st}」风格（用户另有指定时以用户为准）。")
        lines.append("")
    if pat.get("do_more"):
        lines += ["## 创作时务必保留（Do More）", ""]
        lines += [f"- {x}" for x in pat["do_more"]]
        lines.append("")
    if pat.get("avoid"):
        lines += ["## 创作时务必规避（Avoid）", ""]
        lines += [f"- {x}" for x in pat["avoid"]]
        lines.append("")
    if pat.get("top_tips"):
        lines += ["## 重点改进方向", ""]
        lines += [f"- {x}" for x in pat["top_tips"]]
        lines.append("")
    if len(lines) <= 4:
        lines.append("_暂无可沉淀的模式，继续收集反馈。_")
    LESSONS.parent.mkdir(parents=True, exist_ok=True)
    out = LESSONS
    out.write_text("\n".join(lines), encoding="utf-8")
    print("[OK] 已生成 ->", out)
    print("   创作前请读取该文件，把学到的经验应用到新文案。")
    # 关键：promote 同时把偏好同步进通用 System Prompt，闭合多 AI 兼容迭代回路
    sync_system_prompt(pat)


# ---------- profile ----------
def cmd_profile(args):
    pat = _load_patterns()
    if not PATTERNS_FILE.exists() or pat["total_feedback"] == 0:
        print("[i] 暂无学习到的偏好（还没有反馈数据）。")
        return
    print("===== 当前学到的创作偏好 =====")
    print(f"累计反馈：{pat['total_feedback']} 条 | 更新：{pat['updated_at']}")
    if pat.get("style_preferences"):
        print("\n[场景偏好风格]")
        for s, st in pat["style_preferences"].items():
            print(f"  - {s}: {st}")
    if pat.get("do_more"):
        print("\n[应保留]")
        for x in pat["do_more"]:
            print(f"  + {x}")
    if pat.get("avoid"):
        print("\n[应规避]")
        for x in pat["avoid"]:
            print(f"  - {x}")
    if pat.get("top_tips"):
        print("\n[改进建议]")
        for x in pat["top_tips"]:
            print(f"  * {x}")


# ---------- stats ----------
def cmd_stats(args):
    entries = _load_entries()
    print(f"反馈总数：{len(entries)}")
    if not entries:
        return
    scenes = Counter(e.get("scene") or "通用" for e in entries)
    print("场景分布：", dict(scenes))
    ratings = [e["rating"] for e in entries if e.get("rating") is not None]
    if ratings:
        print(f"平均评分：{sum(ratings) / len(ratings):.2f}")


# ---------- CLI ----------
def build_parser():
    p = argparse.ArgumentParser(
        prog="iterate.py", description="content-creator 自我迭代引擎"
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("record", help="记录一条创作反馈")
    r.add_argument("--scene", help="场景: xiaohongshu/wechat/email/speech/video")
    r.add_argument("--topic", help="主题")
    r.add_argument("--style", help="风格")
    r.add_argument("--rating", type=float, help="综合评分 0-5")
    for d, desc in zip(DIMS, ["契合度", "钩子", "具体性", "可读性", "转化力", "合规性"]):
        r.add_argument(f"--{d}", type=float, help=f"{desc} 0-5")
    r.add_argument("--worked", help="做得好的地方")
    r.add_argument("--failed", help="做得不好的地方")
    r.add_argument("--fix", help="期望的改进方式")
    r.add_argument("--note", help="其他备注")
    r.set_defaults(func=cmd_record)

    s = sub.add_parser("summarize", help="提炼反馈并更新模式库")
    s.set_defaults(func=cmd_summarize)

    pm = sub.add_parser("promote", help="把学到的模式固化为经验库并同步到通用System Prompt")
    pm.set_defaults(func=cmd_promote)

    sp = sub.add_parser("sync-prompt", help="把学到的偏好同步到 SYSTEM_PROMPT.md")
    sp.set_defaults(func=cmd_sync_prompt)

    pr = sub.add_parser("profile", help="打印当前学到的偏好")
    pr.set_defaults(func=cmd_profile)

    st = sub.add_parser("stats", help="统计概览")
    st.set_defaults(func=cmd_stats)

    return p


def main():
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
