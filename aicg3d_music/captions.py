# -*- coding: utf-8 -*-
"""把「音乐设计台」的选择组装成模型可读的风格描述（caption）。

两种输出：
- 标签式：英文逗号标签，扩散/文本编码模型最稳，推荐默认。
- 描述式：中文自然语言，适合带大语言模型文本编码器的模型（如 ACE-Step 1.5 / ACE Music）。
"""

import random

from . import data

# 维度顺序：越靠前权重越高的描述习惯
_ORDER = ["genre", "subgenre", "fusion", "vocal", "texture", "lead", "aux1", "aux2",
          "rhythm", "mood", "groove", "production", "era", "space"]

_CN_NAMES = {
    "genre": "风格", "subgenre": "细分", "fusion": "融合", "vocal": "人声",
    "texture": "音色", "lead": "主奏", "aux1": "配器一", "aux2": "配器二",
    "rhythm": "节奏组", "mood": "情绪", "groove": "律动", "production": "制作",
    "era": "年代", "space": "空间",
}


def random_selection(seed, bpm_auto=True, bpm=100):
    """按种子随机搭配一套风格（用于「随机搭配」灵感模式）。"""
    rng = random.Random(int(seed) & 0x7FFFFFFF)

    def pick(pool):
        return rng.choice([tag for _, tag in pool if tag])

    sel = {
        "genre": pick(data.GENRES),
        "subgenre": pick(data.SUBGENRES),
        "fusion": pick(data.FUSIONS) if rng.random() < 0.35 else "",
        "vocal": pick(data.VOCALS),
        "texture": pick(data.TEXTURES) if rng.random() < 0.6 else "",
        "lead": pick(data.LEAD_INSTRUMENTS),
        "aux1": pick(data.AUX_INSTRUMENTS),
        "aux2": pick(data.AUX_INSTRUMENTS) if rng.random() < 0.7 else "",
        "rhythm": pick(data.RHYTHMS),
        "mood": pick(data.MOODS),
        "groove": pick(data.GROOVES) if rng.random() < 0.6 else "",
        "production": pick(data.PRODUCTIONS),
        "era": pick(data.ERAS) if rng.random() < 0.5 else "",
        "space": pick(data.SPACES) if rng.random() < 0.5 else "",
    }

    # 去重（主奏与配器可能撞车）
    if sel["aux1"] == sel["lead"]:
        sel["aux1"] = ""
    if sel["aux2"] in (sel["lead"], sel["aux1"]):
        sel["aux2"] = ""

    # 纯旋律/无鼓时清掉鼓类配器，避免自相矛盾
    drum_tags = {"acoustic drums", "electronic drums", "808 drums", "percussion", "timpani",
                 "snare", "claps", "tambourine", "shaker", "Chinese big drum", "taiko",
                 "djembe", "conga", "brush drums", "808 bass and drums", "acoustic drum kit"}
    if sel["rhythm"] == "drumless" or not sel["rhythm"]:
        if sel["aux1"] in drum_tags:
            sel["aux1"] = ""
        if sel["aux2"] in drum_tags:
            sel["aux2"] = ""
        sel["rhythm"] = "drumless"

    if bpm_auto:
        base = data.GENRE_BPM.get(sel["genre"], 100)
        sel["bpm"] = max(40, min(220, int(round(base * rng.uniform(0.9, 1.1)))))
    else:
        sel["bpm"] = int(bpm)
    return sel


def preset_selection(preset_name, bpm_auto=True, bpm=100):
    preset = data.PRESETS.get(preset_name)
    if not preset:
        return None
    sel = {k: preset.get(k, "") for k in _ORDER}
    sel["bpm"] = data.GENRE_BPM.get(sel["genre"], 100) if bpm_auto else int(bpm)
    if preset.get("bpm") and bpm_auto:
        sel["bpm"] = int(preset["bpm"])
    return sel


def _dedup(tags):
    seen, out = set(), []
    for t in tags:
        t = (t or "").strip()
        if not t:
            continue
        key = t.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(t)
    return out


def _clean_extra(extra):
    text = (extra or "").replace("，", ",").replace("、", ",").replace("；", ",").replace(";", ",")
    return ", ".join([x.strip() for x in text.split(",") if x.strip()])


def build_caption(tags, cn_labels=None, mode="标签式", extra="", bpm=None,
                  keyscale=None, timesignature=None):
    """tags: {维度: 英文标签}；cn_labels: {维度: 中文名} 用于描述式输出。"""
    cn_labels = cn_labels or {}
    ordered = _dedup([tags.get(k, "") for k in _ORDER])

    if mode.startswith("描述"):
        parts, used = [], set()
        for k in _ORDER:
            cn = (cn_labels.get(k) or "").strip()
            tag = (tags.get(k) or "").lower()
            if not cn or (tag and tag in used):
                continue
            if tag:
                used.add(tag)
            parts.append(f"{_CN_NAMES[k]}：{cn}")
        if bpm:
            parts.append(f"速度：{int(bpm)} BPM")
        if keyscale:
            parts.append(f"调性：{keyscale}")
        if timesignature:
            parts.append(f"拍号：{timesignature}")
        tail = _clean_extra(extra)
        if tail:
            parts.append("补充：" + tail)
        return "；".join(parts) + "。"

    caption = ", ".join(ordered)
    tail = _clean_extra(extra)
    if tail:
        caption = (caption + ", " + tail).strip(", ") if caption else tail
    return caption


def describe_preset(tags, cn_labels=None, bpm=None):
    """给节点 UI 显示的一行摘要。"""
    cn_labels = cn_labels or {}
    bits = [cn_labels.get(k) for k in ("genre", "subgenre", "vocal", "mood") if cn_labels.get(k)]
    if bpm:
        bits.append(f"{int(bpm)}BPM")
    return " · ".join(bits)
