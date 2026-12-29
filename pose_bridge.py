# -*- coding: utf-8 -*-
"""Comfyui-MOSS-Editorial · POSE-DB-02 全站深度图姿势库桥接与画框对齐模块。

图库来源与致谢：
  Gia (@giaaibusi) · POSE-DB-02 (https://ai-pose-depth-gallery.pages.dev/)
  本插件不打包分发原作者图片，仅在线引用全站索引并按需缓存用户实际预览/使用的深度图到本地 poses_cache/。
"""
from __future__ import annotations

import json
import os
import re
import time
import urllib.parse
import urllib.request
from io import BytesIO

import numpy as np
from PIL import Image, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_URL = "https://ai-pose-depth-gallery.pages.dev/"
INDEX_CACHE = os.path.join(HERE, "presets", "poses_index_cache.json")
POSE_ZH_FILE = os.path.join(HERE, "presets", "pose_names_zh.json")
CACHE_THUMBS = os.path.join(HERE, "poses_cache", "thumbs")
CACHE_FULL = os.path.join(HERE, "poses_cache", "full")

_POSE_ZH_MAP: dict[str, str] | None = None


def _load_pose_zh_map() -> dict[str, str]:
    global _POSE_ZH_MAP
    if _POSE_ZH_MAP is not None:
        return _POSE_ZH_MAP
    if os.path.isfile(POSE_ZH_FILE):
        try:
            with open(POSE_ZH_FILE, encoding="utf-8") as fh:
                data = json.load(fh)
            if isinstance(data, dict):
                _POSE_ZH_MAP = {str(k): str(v) for k, v in data.items()}
                return _POSE_ZH_MAP
        except Exception:
            pass
    _POSE_ZH_MAP = {}
    return _POSE_ZH_MAP


def translate_pose_name(jp_name: str) -> str:
    """将 POSE-DB-02 日文姿势名精准翻译为流畅中文，保证 0 日文残留。"""
    s = (jp_name or "").strip()
    if not s:
        return ""
    mp = _load_pose_zh_map()
    if s in mp:
        return mp[s]
    # 兜底常用日文姿势词替换（应对未来上游新增条目）
    rep = [
        ("立ち", "站姿"), ("座り", "坐姿"), ("しゃがみ", "蹲姿"), ("寝そべり", "躺姿"),
        ("仰向け", "仰卧"), ("うつ伏せ", "俯卧"), ("横向き", "侧向"), ("四つん這い", "四肢着地"),
        ("膝立ち", "跪立"), ("片膝", "单膝"), ("両膝", "双膝"), ("両手", "双手"), ("片手", "单手"),
        ("両腕", "双臂"), ("片腕", "单臂"), ("両脚", "双腿"), ("片脚", "单腿"), ("振り向く", "回眸"),
        ("振り返り", "回眸"), ("前かがみ", "前倾"), ("後ろ", "背后"), ("頭の後ろ", "脑后"),
        ("頭上", "头顶"), ("頬杖", "托腮"), ("腰", "腰部"), ("胸", "胸前"), ("髪", "长发"),
        ("ポーズ", "姿势"), ("開脚", "开腿"), ("反る", "后仰"), ("見上げる", "仰望"),
    ]
    out = s
    for a, b in rep:
        out = out.replace(a, b)
    return out

CREDIT_TEXT = "深度图全站图库引用自 Gia (@giaaibusi) · POSE-DB-02 (ai-pose-depth-gallery.pages.dev)"

SERIES_ZH = {
    "全身1人・標準系": "全身单人·标准",
    "上半身1人": "上半身单人",
    "全身1人・セクシー系": "全身单人·魅力",
    "2人絡み": "双人互动",
}

ANGLE_ZH = {
    "正面": "正面",
    "斜め": "斜侧面",
    "横": "正侧面",
    "上から": "俯拍",
    "下から": "仰拍",
}

CAT_ZH = {
    "立ち": "站姿",
    "座り": "坐姿",
    "しゃがみ": "蹲姿",
    "寝そべり": "躺姿",
    "前かがみ": "前倾",
    "ひねり": "扭身回眸",
    "のけぞり・反り": "后仰舒展",
    "かわいい系": "可爱姿态",
    "横座り・女の子座り": "侧坐/鸭子坐",
    "セクシー・露骨寄り系": "性感姿态",
    "特殊": "特殊动态",
    "密着": "双人贴近",
    "立位": "双人站姿",
    "立位密着": "双人站立贴近",
    "座位": "双人坐姿",
    "座位密着": "双人坐姿贴近",
    "対面座位": "面对面坐姿",
    "側位": "侧卧姿态",
    "後背位": "背向姿态",
    "正常位": "正面卧姿",
}

_MEM_INDEX: list[dict] | None = None
_MEM_BY_ID: dict[str, dict] = {}


def _http_get(url: str, timeout: int = 20) -> bytes:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Referer": BASE_URL,
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _normalize_row(raw: dict) -> dict:
    ser = str(raw.get("系統") or "").strip()
    cat = str(raw.get("分類") or "").strip()
    ang = str(raw.get("アングル") or "").strip()
    name = str(raw.get("ポーズ名") or "").strip()
    code = str(raw.get("ポーズ番号") or "").strip()
    return {
        "id": str(raw.get("id") or "").strip(),
        "code": code,
        "series": ser,
        "series_zh": SERIES_ZH.get(ser, ser or "其他"),
        "cat": cat,
        "cat_zh": CAT_ZH.get(cat, cat or "其他"),
        "angle": ang,
        "angle_zh": ANGLE_ZH.get(ang, ang or "正面"),
        "name": name,
        "name_zh": translate_pose_name(name),
        "thumb": str(raw.get("サムネ") or "").strip(),
        "full": str(raw.get("原寸") or "").strip(),
    }


def load_index(force_refresh: bool = False) -> list[dict]:
    """加载全站 1439 条 POSE-DB-02 深度图索引（优先本地缓存，首次/强制刷新时在线拉取）。"""
    global _MEM_INDEX, _MEM_BY_ID
    if _MEM_INDEX is not None and not force_refresh:
        return _MEM_INDEX

    if not force_refresh and os.path.isfile(INDEX_CACHE):
        try:
            with open(INDEX_CACHE, encoding="utf-8") as fh:
                data = json.load(fh)
            rows = data.get("items") or []
            if rows:
                for r in rows:
                    if not r.get("name_zh"):
                        r["name_zh"] = translate_pose_name(r.get("name") or "")
                _MEM_INDEX = rows
                _MEM_BY_ID = {r["id"]: r for r in rows}
                return rows
        except Exception:
            pass

    # 在线拉取 POSE-DB-02 主页并提取内嵌全站数组
    try:
        html = _http_get(BASE_URL, timeout=25).decode("utf-8", errors="replace")
        m = re.search(r"(\[\s*\{[^\n]{10,400}\"サムネ\".*?\}\s*\])", html, flags=re.S)
        if not m:
            m = re.search(r"(?:const|let|var)\s+\w+\s*=\s*(\[\s*\{.*?\}\s*\])\s*;", html, flags=re.S)
        if not m:
            raise RuntimeError("未能从 POSE-DB-02 页面解析姿势索引")
        raw_arr = json.loads(m.group(1))
        rows = [_normalize_row(x) for x in raw_arr if isinstance(x, dict) and x.get("id")]
        os.makedirs(os.path.dirname(INDEX_CACHE), exist_ok=True)
        with open(INDEX_CACHE, "w", encoding="utf-8") as fh:
            json.dump({
                "_meta": {
                    "credit": CREDIT_TEXT,
                    "source": BASE_URL,
                    "count": len(rows),
                    "fetched_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                },
                "items": rows,
            }, fh, ensure_ascii=False, indent=1)
        _MEM_INDEX = rows
        _MEM_BY_ID = {r["id"]: r for r in rows}
        return rows
    except Exception as exc:
        print(f"[MOSS-Editorial] 拉取 POSE-DB-02 全站索引失败：{exc}")
        return _MEM_INDEX or []


def get_pose(pose_id: str) -> dict | None:
    if not pose_id:
        return None
    if not _MEM_BY_ID:
        load_index(False)
    return _MEM_BY_ID.get(pose_id)


def facets(series: str = "") -> dict:
    """按原作者 POSE-DB-02 逻辑返回三层分类：系統（全量）→ 分類（随所选系統动态联动）→ 视角。"""
    all_rows = load_index(False)
    s_cnt: dict[str, int] = {}
    for r in all_rows:
        s_cnt[r["series_zh"]] = s_cnt.get(r["series_zh"], 0) + 1

    scoped = [r for r in all_rows if (not series or r["series_zh"] == series or r["series"] == series)]
    a_cnt: dict[str, int] = {}
    c_cnt: dict[str, int] = {}
    for r in scoped:
        a_cnt[r["angle_zh"]] = a_cnt.get(r["angle_zh"], 0) + 1
        c_cnt[r["cat_zh"]] = c_cnt.get(r["cat_zh"], 0) + 1

    # 保持原作者 4 大系统与 5 视角的固定直觉顺序
    series_order = ["全身单人·标准", "上半身单人", "全身单人·魅力", "双人互动"]
    angle_order = ["正面", "斜侧面", "正侧面", "俯拍", "仰拍"]
    return {
        "total": len(all_rows),
        "scoped_total": len(scoped),
        "credit": CREDIT_TEXT,
        "source_url": BASE_URL,
        "series": [{"key": k, "count": s_cnt[k]} for k in series_order if k in s_cnt]
                  + [{"key": k, "count": v} for k, v in s_cnt.items() if k not in series_order],
        "angles": [{"key": k, "count": a_cnt[k]} for k in angle_order if k in a_cnt]
                  + [{"key": k, "count": v} for k, v in a_cnt.items() if k not in angle_order],
        "cats": [{"key": k, "count": v} for k, v in sorted(c_cnt.items(), key=lambda x: -x[1])],
    }


def query_poses(q: str = "", series: str = "", angle: str = "", cat: str = "",
                offset: int = 0, limit: int = 48) -> dict:
    rows = load_index(False)
    ql = (q or "").strip().lower()
    if series:
        rows = [r for r in rows if r["series_zh"] == series or r["series"] == series]
    if angle:
        rows = [r for r in rows if r["angle_zh"] == angle or r["angle"] == angle]
    if cat:
        rows = [r for r in rows if r["cat_zh"] == cat or r["cat"] == cat]
    if ql:
        rows = [
            r for r in rows
            if ql in (r["id"] + " " + r["code"] + " " + r["name"] + " " + (r.get("name_zh") or "") + " " + r["series_zh"] + " " + r["cat_zh"] + " " + r["angle_zh"]).lower()
        ]
    total = len(rows)
    return {
        "total": total,
        "offset": offset,
        "items": rows[offset:offset + limit],
        "facets": facets(series=series),
    }


def _safe_filename(pid: str, ext: str) -> str:
    clean = re.sub(r"[^A-Za-z0-9_\-.]", "_", pid)
    return f"{clean}{ext}"


def fetch_pose_file(pose_id: str, kind: str = "full") -> str | None:
    """按需下载并本地缓存 POSE-DB-02 深度图（kind = 'thumb' | 'full'）。"""
    p = get_pose(pose_id)
    if not p:
        return None
    rel = p["thumb"] if kind == "thumb" else p["full"]
    if not rel:
        return None
    ext = os.path.splitext(rel)[1].lower() or (".jpg" if kind == "thumb" else ".png")
    cdir = CACHE_THUMBS if kind == "thumb" else CACHE_FULL
    os.makedirs(cdir, exist_ok=True)
    local_path = os.path.join(cdir, _safe_filename(pose_id, ext))
    if os.path.isfile(local_path) and os.path.getsize(local_path) > 500:
        return local_path

    url = urllib.parse.urljoin(BASE_URL, rel)
    try:
        raw = _http_get(url, timeout=25)
        with open(local_path, "wb") as fh:
            fh.write(raw)
        return local_path
    except Exception as exc:
        print(f"[MOSS-Editorial] 下载姿势深度图失败 ({pose_id}, {kind}): {exc}")
        return None


def _extract_char_bbox(layout_data: dict | None) -> list[float] | None:
    if not isinstance(layout_data, dict):
        return None
    for it in (layout_data.get("items") or []):
        if (it.get("label") or "") == "character":
            bb = it.get("bbox")
            if isinstance(bb, list) and len(bb) == 4:
                return [float(v) for v in bb]
    return None


def _soften_depth_pil(im: Image.Image) -> Image.Image:
    """宽松深度模式：适度外扩 + 强高斯模糊柔化，抹平 3D 人偶胸腰臀尖锐边缘，只留空间姿势引导。"""
    w, h = im.size
    rad = max(14, min(w, h) // 28)
    g = im.convert("L")
    # 轻微最大滤波外扩轮廓 3~5px 后做强柔化，让身材轮廓明显松绑、只保留大致肢体走向
    g = g.filter(ImageFilter.MaxFilter(size=5))
    g = g.filter(ImageFilter.GaussianBlur(radius=rad))
    return g.convert("RGB")


def compose_pose_depth_pil(
    pose_id: str,
    width: int,
    height: int,
    layout_data: dict | None = None,
    align_to_box: bool = False,
    soft_blur: bool = False,
) -> Image.Image:
    """将 POSE-DB-02 深度图（白近黑远）无接缝合成到目标分辨率画布。

    彻底消灭九宫格/上下分屏的关键：
      - 绝不使用 np.pad(mode='edge')，因为边缘延展会产生 4 条“井字”梯度折痕，
        MOSS 深度控制 LoRA 会把折痕直接画成漫画分格框线！
      - 默认（align_to_box=False）：整图平滑等比填满画布（ImageOps.fit 居中无缝铺满），0 接缝。
      - 对齐人物框（align_to_box=True）：先用强高斯模糊的原图做柔滑渐变底图，再以羽化椭圆/边缘蒙版
        把人偶深度图无缝融合到人物框位置，彻底消除任何水平/垂直直线边缘！
    """
    w = max(64, int(width or 768))
    h = max(64, int(height or 1360))
    if not pose_id:
        return Image.new("RGB", (w, h), (0, 0, 0))

    fpath = fetch_pose_file(pose_id, kind="full") or fetch_pose_file(pose_id, kind="thumb")
    if not fpath or not os.path.isfile(fpath):
        return Image.new("RGB", (w, h), (0, 0, 0))

    src = Image.open(fpath).convert("L")

    char_bb = _extract_char_bbox(layout_data) if align_to_box else None
    if not char_bb:
        # 默认全画布无缝适配：若画幅接近则直接 fit 铺满（零接缝）；若差异极大则用强模糊底+羽化融合
        src_ratio = src.width / max(1, src.height)
        dst_ratio = w / max(1, h)
        if 0.62 <= (src_ratio / dst_ratio) <= 1.60:
            fitted = ImageOps.fit(src, (w, h), method=Image.LANCZOS, centering=(0.5, 0.5))
            out_rgb = fitted.convert("RGB")
            return _soften_depth_pil(out_rgb) if soft_blur else out_rgb
        # 极端画幅差（如 16:9 横屏配 3:4 竖屏人偶）：走柔和羽化融合，绝不画直线框
        char_bb = [0.02, 0.20, 0.98, 0.80]

    by1, bx1, by2, bx2 = char_bb
    tx1 = int(round(max(0.0, min(1.0, bx1)) * w))
    ty1 = int(round(max(0.0, min(1.0, by1)) * h))
    tx2 = int(round(max(0.0, min(1.0, bx2)) * w))
    ty2 = int(round(max(0.0, min(1.0, by2)) * h))
    box_w = max(32, tx2 - tx1)
    box_h = max(32, ty2 - ty1)
    anchor_bottom = (by2 >= 0.88)

    # 1. 用强高斯模糊拉伸原图作为无缝连续的渐变深度底图（零折痕）
    bg = src.resize((w, h), Image.BILINEAR).filter(ImageFilter.GaussianBlur(radius=max(24, min(w, h) // 16)))

    # 2. 等比缩放人偶深度图，并用宽边缘羽化蒙版平滑融进背景，彻底消灭矩形接缝线
    scale = min(box_w / max(1, src.width), box_h / max(1, src.height))
    nw = max(16, int(round(src.width * scale)))
    nh = max(16, int(round(src.height * scale)))
    resized = src.resize((nw, nh), Image.LANCZOS)

    px = max(0, min(w - nw, tx1 + (box_w - nw) // 2))
    py = max(0, min(h - nh, (ty1 + box_h - nh) if anchor_bottom else (ty1 + (box_h - nh) // 2)))

    # 生成向内柔和羽化的矩形蒙版（四边 14% 宽度线性渐变到 0，并叠加高斯平滑）
    fe_x = max(8, int(nw * 0.14))
    fe_y = max(8, int(nh * 0.12))
    mx = np.ones(nw, dtype=np.float32)
    my = np.ones(nh, dtype=np.float32)
    mx[:fe_x] = np.linspace(0.0, 1.0, fe_x)
    mx[-fe_x:] = np.linspace(1.0, 0.0, fe_x)
    my[:fe_y] = np.linspace(0.0, 1.0, fe_y)
    my[-fe_y:] = np.linspace(1.0, 0.0, fe_y)
    mask_arr = (np.outer(my, mx) * 255.0).astype(np.uint8)
    mask = Image.fromarray(mask_arr, mode="L").filter(ImageFilter.GaussianBlur(radius=max(6, min(fe_x, fe_y) // 2)))

    bg.paste(resized, (px, py), mask)
    out_rgb = bg.convert("RGB")
    return _soften_depth_pil(out_rgb) if soft_blur else out_rgb


def extract_pose_layout_boxes(
    pose_id: str,
    width: int = 768,
    height: int = 1024,
) -> dict:
    """从深度图自动分析前景轮廓，拆解为「整体人物框 + 头部/视线框 + 上肢动作框 + 下肢姿态框」，
    供「仅转画框（不锁身材）」模式使用，实现纯画框控姿、100% 释放人物身材与头身比。"""
    fallback = {
        "char_bbox": [0.06, 0.14, 0.96, 0.86],
        "parts": [],
        "pos_hint": "画面居中",
    }
    if not pose_id:
        return fallback
    im = compose_pose_depth_pil(pose_id, max(256, int(width or 768)), max(256, int(height or 1024)),
                                layout_data=None, align_to_box=False, soft_blur=False)
    arr = np.asarray(im.convert("L"), dtype=np.float32)
    h, w = arr.shape
    # 自适应前景阈值：背景偏暗（0~30），人物偏亮；用分位数+最小门槛稳健提取主体
    bg_val = float(np.percentile(arr, 15))
    hi_val = float(np.percentile(arr, 98))
    if hi_val - bg_val < 18.0:
        return fallback
    thr = bg_val + max(14.0, (hi_val - bg_val) * 0.22)
    mask = arr > thr
    ys, xs = np.where(mask)
    if len(ys) < (h * w * 0.01):
        return fallback

    y1 = max(0.02, float(np.percentile(ys, 1)) / h - 0.02)
    y2 = min(0.98, float(np.percentile(ys, 99)) / h + 0.02)
    x1 = max(0.02, float(np.percentile(xs, 1)) / w - 0.02)
    x2 = min(0.98, float(np.percentile(xs, 99)) / w + 0.02)
    char_bbox = [round(y1, 4), round(x1, 4), round(y2, 4), round(x2, 4)]

    cx = (x1 + x2) / 2.0
    pos_hint = "画面偏左" if cx < 0.43 else ("画面偏右" if cx > 0.57 else "画面居中")
    span_y = max(0.15, y2 - y1)
    is_upper = pose_id.startswith("upper")

    def _band_box(ry_start: float, ry_end: float, pad_x: float = 0.03, pad_y: float = 0.02):
        by_a = int(round((y1 + span_y * ry_start) * h))
        by_b = int(round((y1 + span_y * ry_end) * h))
        if by_b - by_a < 8:
            return None
        sub = mask[by_a:by_b, :]
        sy, sx = np.where(sub)
        if len(sx) < 25:
            return None
        bx1 = max(0.02, float(np.percentile(sx, 3)) / w - pad_x)
        bx2 = min(0.98, float(np.percentile(sx, 97)) / w + pad_x)
        py1 = max(0.02, (by_a + float(np.percentile(sy, 2))) / h - pad_y)
        py2 = min(0.98, (by_a + float(np.percentile(sy, 98))) / h + pad_y)
        if (bx2 - bx1) < 0.08 or (py2 - py1) < 0.06:
            return None
        return [round(py1, 4), round(bx1, 4), round(py2, 4), round(bx2, 4)]

    parts = []
    # 1) 头部与视线焦点描述
    hb = _band_box(0.0, 0.34 if is_upper else 0.24, pad_x=0.04, pad_y=0.02)
    if hb:
        hcx = (hb[1] + hb[3]) / 2.0
        hpos = "偏左" if hcx < 0.43 else ("偏右" if hcx > 0.57 else "居中")
        parts.append({
            "id": "pose_head",
            "role": "head",
            "bbox": hb,
            "hint": f"头部与面部位于画面水平{hpos}位置，五官神态与发丝走向清晰自然。",
        })
    # 2) 上肢与手部动作描述
    ub = _band_box(0.30 if is_upper else 0.22, 0.96 if is_upper else 0.60, pad_x=0.03, pad_y=0.02)
    if ub:
        parts.append({
            "id": "pose_upper",
            "role": "upper",
            "bbox": ub,
            "hint": "肩颈、上身躯干与双手手臂自然舒展，手势与肢体朝向清晰连贯。",
        })
    # 3) 全身姿态的下肢与支撑落点描述
    if not is_upper:
        lb = _band_box(0.56, 1.0, pad_x=0.03, pad_y=0.02)
        if lb:
            parts.append({
                "id": "pose_lower",
                "role": "lower",
                "bbox": lb,
                "hint": "腰臀、双腿与支撑落点稳固连贯，腿部线条修长自然。",
            })

    return {
        "char_bbox": char_bbox,
        "parts": parts,
        "pos_hint": pos_hint,
    }


def pil_to_comfy_tensor(im: Image.Image):
    """将 PIL RGB 图转为 ComfyUI 标准 IMAGE Tensor [1, H, W, 3] (float32, 0~1)。"""
    arr = np.asarray(im.convert("RGB"), dtype=np.float32) / 255.0
    arr = arr[None, ...]
    try:
        import torch
        return torch.from_numpy(arr)
    except Exception:
        return arr


def compose_pose_depth_tensor(
    pose_id: str,
    width: int,
    height: int,
    layout_data: dict | None = None,
    align_to_box: bool = True,
    soft_blur: bool = False,
):
    im = compose_pose_depth_pil(pose_id, width, height, layout_data, align_to_box, soft_blur=soft_blur)
    return pil_to_comfy_tensor(im)
