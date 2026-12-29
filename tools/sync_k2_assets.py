# -*- coding: utf-8 -*-
"""从 Comfyui-K2-Editorial 独立同步 93 个精选手写角色、对应缩略图以及最新 anima 快照到 Comfyui-MOSS-Editorial。"""
from __future__ import annotations

import json
import os
import shutil

K2 = r"S:\AI_workV5\ComfyUI\custom_nodes\Comfyui-K2-Editorial"
MS = r"S:\AI_workV5\ComfyUI\custom_nodes\Comfyui-MOSS-Editorial"


def main():
    # 1. 复制 presets/characters.json（93 个精选手写角色）
    src_chars = os.path.join(K2, "presets", "characters.json")
    dst_chars = os.path.join(MS, "presets", "characters.json")
    shutil.copy2(src_chars, dst_chars)
    chars = json.load(open(dst_chars, encoding="utf-8")).get("characters") or {}

    # 2. 复制这 93 个角色对应的缩略图到 MS/thumbs/
    os.makedirs(os.path.join(MS, "thumbs"), exist_ok=True)
    copied_thumbs = 0
    for k, v in chars.items():
        t = (v.get("thumb") or "").strip()
        if not t:
            continue
        cand1 = os.path.join(K2, "thumbs", f"{t}.webp")
        cand2 = os.path.join(K2, "thumbs", "anima", f"{t}.webp")
        src_t = cand1 if os.path.isfile(cand1) else (cand2 if os.path.isfile(cand2) else "")
        if src_t:
            shutil.copy2(src_t, os.path.join(MS, "thumbs", f"{t}.webp"))
            copied_thumbs += 1

    # 3. 复制 presets/anima/ 数据快照（独立兜底，有 Anima 实时库时仍优先读实时最新 275 套）
    src_anima = os.path.join(K2, "presets", "anima")
    dst_anima = os.path.join(MS, "presets", "anima")
    os.makedirs(dst_anima, exist_ok=True)
    copied_anima = 0
    for fn in ("anima_v4_characters.json", "character_outfits.json", "outfit_library.json", "_bundle.json"):
        p = os.path.join(src_anima, fn)
        if os.path.isfile(p):
            shutil.copy2(p, os.path.join(dst_anima, fn))
            copied_anima += 1

    print(f"[sync_k2_assets] 已同步精选角色 {len(chars)} 个、角色缩略图 {copied_thumbs} 张、anima 快照 {copied_anima} 个文件")


if __name__ == "__main__":
    main()
