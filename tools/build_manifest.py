# -*- coding: utf-8 -*-
"""生成 Comfyui-MOSS-Editorial 面板数据层 presets/manifest.json 并下载/压缩 480px webp 缩略图。"""
from __future__ import annotations

import json
import os
import urllib.request
from io import BytesIO

from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEEDS_FILE = os.path.join(HERE, "presets", "seeds_motifs.json")
SEEDS_EXTRA_FILE = os.path.join(HERE, "presets", "seeds_extra.json")
COSTUMES_FILE = os.path.join(HERE, "presets", "costumes.json")
OUT_MANIFEST = os.path.join(HERE, "presets", "manifest.json")
MOTIF_THUMBS = os.path.join(HERE, "thumbs", "motifs")
THUMB_W = 480

TAG_ZH = {
    "interior": "室内", "exterior": "室外", "night": "夜间", "day": "白昼",
    "nature": "自然", "street": "街道", "season": "季节", "sitting": "坐姿",
    "cyberpunk": "赛博", "architecture": "建筑", "urban": "都市",
}
GENRE_ZH = {
    "urban": "城市", "daily": "日常", "nature": "自然", "fantasy": "奇幻",
    "industrial": "工业", "hall": "殿堂", "other": "其他",
}
SERIES_ZH = {
    "k2_curated": "K2 精选构图",
    "ref": "人物参考图",
    "editorial_poster": "潮流海报",
    "cinema_banner": "电影横幅",
    "sacred_art": "圣堂典藏",
    "ukiyo_modern": "现代浮世",
    "cyber_retro": "复古赛博",
    "cinema_daily": "电影日常",
    "oriental_art": "东方美学",
    "civitai_extra": "社区精选",
}


def _load(path: str) -> dict:
    if not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _download_thumb(mid: str, url: str) -> str:
    os.makedirs(MOTIF_THUMBS, exist_ok=True)
    out_path = os.path.join(MOTIF_THUMBS, f"{mid}.webp")
    if os.path.isfile(out_path) and os.path.getsize(out_path) > 1000:
        return out_path
    if not url:
        return ""
    try:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Referer": "https://civitai.red/",
            },
        )
        with urllib.request.urlopen(req, timeout=25) as resp:
            raw = resp.read()
        im = Image.open(BytesIO(raw)).convert("RGB")
        w, h = im.size
        if w > THUMB_W:
            nh = max(1, int(round(h * THUMB_W / w)))
            im = im.resize((THUMB_W, nh), Image.LANCZOS)
        im.save(out_path, "WEBP", quality=84, method=4)
        print(f"  [thumb] {mid}.webp ({im.size[0]}x{im.size[1]})")
        return out_path
    except Exception as exc:
        print(f"  [thumb] WARN {mid}: {exc}")
        return ""


def build() -> None:
    seeds = list(_load(SEEDS_FILE).get("seeds") or [])
    seeds += list(_load(SEEDS_EXTRA_FILE).get("seeds") or [])
    cos = _load(COSTUMES_FILE)

    tag_counts: dict[str, int] = {}
    genre_counts: dict[str, int] = {}
    series_counts: dict[str, int] = {}
    shot_counts: dict[str, int] = {}
    motifs: list[dict] = []

    for s in seeds:
        mid = s["id"]
        tpath = _download_thumb(mid, s.get("image_url", ""))
        thumb_rel = f"thumbs/motifs/{mid}.webp" if tpath and os.path.isfile(tpath) else ""
        thumb_v = int(os.path.getmtime(tpath)) if tpath and os.path.isfile(tpath) else 0

        tags = list(s.get("tags") or [])
        genre = s.get("genre") or "other"
        series = s.get("series") or "civitai_extra"
        shot = s.get("shot") or "中景"

        for t in tags:
            tag_counts[t] = tag_counts.get(t, 0) + 1
        genre_counts[genre] = genre_counts.get(genre, 0) + 1
        series_counts[series] = series_counts.get(series, 0) + 1
        shot_counts[shot] = shot_counts.get(shot, 0) + 1

        zh_s = s.get("zh_slots") or {}
        para_fields = ("style", "composition", "pose_action", "scene", "lighting", "default_character", "default_outfit", "quality")
        paras = sum(1 for k in para_fields if (zh_s.get(k) or s.get(k) or "").strip())
        words = len(" ".join((zh_s.get(k) or s.get(k) or "") for k in para_fields).split())
        if words < 15:
            # 中文按字数统计
            words = sum(len((zh_s.get(k) or s.get(k) or "").strip()) for k in para_fields)
        motifs.append({
            "id": mid,
            "title": s.get("title") or mid,
            "zh": s.get("zh") or s.get("title") or mid,
            "thumb": thumb_rel,
            "v": thumb_v,
            "words": words,
            "paras": paras,
            "aspect": s.get("aspect") or "portrait",
            "ratio": s.get("ratio") or "2:3",
            "branch": s.get("branch") or "moss_scene",
            "shot": shot,
            "tags": tags,
            "genre": genre,
            "series": series,
            "ref": s.get("ref") or "",
            "reactions": s.get("reactions", 0),
            "source_url": s.get("source_url", ""),
        })

    manifest = {
        "_meta": {
            "note": "Comfyui-MOSS-Editorial 面板数据层（自动生成）",
            "counts": {
                "motifs": len(motifs),
                "costumes": len(cos.get("templates") or []),
            },
        },
        "tags": [{"key": k, "zh": TAG_ZH.get(k, k), "count": v}
                 for k, v in sorted(tag_counts.items(), key=lambda x: -x[1])],
        "genres": [{"key": k, "zh": GENRE_ZH.get(k, k), "count": v}
                   for k, v in sorted(genre_counts.items(), key=lambda x: -x[1])],
        "series": [{"key": k, "zh": SERIES_ZH.get(k, k), "count": v}
                   for k, v in sorted(series_counts.items(), key=lambda x: -x[1])],
        "shots": [{"key": k, "zh": k, "count": v}
                  for k, v in sorted(shot_counts.items(), key=lambda x: -x[1])],
        "costume_templates": [
            {"id": t["id"], "zh": t["zh"], "desc": t.get("desc", "")}
            for t in (cos.get("templates") or [])
        ],
        "motifs": motifs,
    }

    with open(OUT_MANIFEST, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=1)
    print(f"[MOSS-Editorial] manifest.json 已生成：{len(motifs)} 条母题")


if __name__ == "__main__":
    build()
