#!/usr/bin/env python3
"""
风格推荐器 (Style Picker)

当创作请求未指定风格时，按 场景 + 主题关键词 推荐 2-4 个风格小选项，
供用户快速选择（选项可直接喂给平台的 AskUserQuestion / 选项卡 UI）。

纯标准库实现。输出 JSON（默认）或可读文本。
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATTERNS_FILE = ROOT / "assets" / "feedback" / "learned-patterns.json"

# 预设风格包：名称 -> (一句话定位, 语气, 人称, 情绪, 专业度, 适用场景)
STYLES = {
    "元气种草": ("热情有梗、情绪拉满", "亲切", "第一人称", "高亢", "大众", ["美妆", "护肤", "好物", "零食", "穿搭"]),
    "闺蜜安利": ("温暖私密、像朋友分享", "亲切", "第一人称", "温暖", "大众", ["母婴", "护肤", "健康", "生活方式"]),
    "干货博主": ("条理清晰、可抄作业", "中性", "第二人称", "冷静", "平衡", ["教程", "知识", "效率", "数码", "职场"]),
    "行业洞察": ("客观权威、趋势判断", "正式", "第三人称", "冷静", "专业", ["行业", "趋势", "财经", "报告", "商业"]),
    "转化催单": ("利益直给、制造紧迫", "中性", "第二人称", "高亢", "大众", ["促销", "活动", "大促", "限时", "转化"]),
    "高管汇报": ("结论先行、严谨克制", "正式", "第一人称复数", "冷静", "专业", ["汇报", "董事会", "战略", "年度"]),
    "故事叙事": ("有画面感、情感共鸣", "亲切", "第一人称", "温暖", "大众", ["品牌故事", "人物", "经历", "情感"]),
}

# 场景 -> 推荐风格优先级（前面的优先）
SCENE_STYLES = {
    "xiaohongshu": ["元气种草", "闺蜜安利", "干货博主", "故事叙事"],
    "wechat": ["干货博主", "行业洞察", "故事叙事", "元气种草"],
    "email": ["转化催单", "干货博主", "高管汇报"],
    "speech": ["高管汇报", "行业洞察", "故事叙事"],
    "video": ["元气种草", "干货博主", "故事叙事", "转化催单"],
}

SCENE_CN = {
    "xiaohongshu": "小红书种草笔记", "wechat": "公众号深度推文",
    "email": "营销推广邮件", "speech": "商务汇报演讲稿", "video": "短视频脚本",
}


def _load_pref():
    if PATTERNS_FILE.exists():
        try:
            data = json.loads(PATTERNS_FILE.read_text(encoding="utf-8"))
            return data.get("style_preferences", {})
        except json.JSONDecodeError:
            pass
    return {}


def _topic_scores(topic):
    """主题关键词 -> 风格加权分（命中适用场景 +2）。"""
    scores = {s: 0 for s in STYLES}
    if not topic:
        return scores
    for style, meta in STYLES.items():
        kws = meta[5]
        for kw in kws:
            if kw in topic:
                scores[style] += 2
    return scores


def recommend(scene, topic="", n=3):
    """返回风格小选项列表（含首选标记与推荐理由）。"""
    prefs = _load_pref()
    learned = prefs.get(scene) if scene else None
    tscores = _topic_scores(topic)

    pool = SCENE_STYLES.get(scene, ["元气种草", "干货博主", "行业洞察", "故事叙事"])
    if scene is None:
        pool = ["元气种草", "干货博主", "行业洞察", "转化催单", "故事叙事"]

    # 排序：学习偏好 > 主题关键词命中 > 场景默认优先
    def rank(style):
        learned_bonus = 100 if style == learned else 0
        return -(learned_bonus + tscores.get(style, 0)) - (len(pool) - pool.index(style) if style in pool else 0)

    ranked = sorted(dict.fromkeys([learned] + pool if learned else pool), key=rank)
    ranked = [s for s in ranked if s in STYLES][:n]

    results = []
    for style in ranked:
        meta = STYLES[style]
        reason = []
        if style == learned:
            reason.append("你上次选过")
        if tscores.get(style, 0) > 0:
            reason.append("贴合主题关键词")
        reason.append(f"适配{SCENE_CN.get(scene, '该场景')}")
        results.append({
            "name": style,
            "desc": meta[0],
            "dials": f"语气{meta[1]} / {meta[2]} / 情绪{meta[3]} / {meta[4]}",
            "reason": "；".join(reason),
            "is_learned_favorite": style == learned,
        })
    return results


def main():
    p = argparse.ArgumentParser(prog="style_picker.py", description="风格推荐器")
    p.add_argument("--scene", choices=list(SCENE_STYLES.keys()), help="创作场景")
    p.add_argument("--topic", default="", help="主题（用于关键词匹配）")
    p.add_argument("-n", type=int, default=3, help="推荐数量（默认3）")
    p.add_argument("--text", action="store_true", help="输出可读文本而非 JSON")
    args = p.parse_args()

    recs = recommend(args.scene, args.topic, args.n)
    if args.text:
        print(f"为「{SCENE_CN.get(args.scene, '通用')}」推荐的风格选项：\n")
        for i, r in enumerate(recs, 1):
            star = " ⭐你上次选过" if r["is_learned_favorite"] else ""
            print(f"  {i}. {r['name']}{star}")
            print(f"     {r['desc']}")
            print(f"     {r['dials']}")
            print(f"     理由：{r['reason']}\n")
    else:
        print(json.dumps({"scene": args.scene, "topic": args.topic, "options": recs},
                         ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
