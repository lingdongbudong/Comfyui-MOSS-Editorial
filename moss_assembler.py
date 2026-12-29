# -*- coding: utf-8 -*-
"""Comfyui-MOSS-Editorial · 中文槽位与 MOSS 原生画框 JSON 组装器。

专为 MOSS-Image（Qwen3.5-9B 中英双语文本编码器）打造：
  - 支持两种输出模式：
      1) 「中文自然语言」：全中文自然语言场景/光影/构图/服装描述（角色名与作品 IP 保留英文以保还原度）。
      2) 「MOSS画框JSON」：MOSS 原生空间布局 JSON（abs_centralized + yxyx 像素坐标），
         支持在面板「④ 画框布局」中先融合母题与人物服装、可视化拖拽与二次编辑中文内容，再按真实分辨率换算坐标出图。
  - 服装与角色特征的英文标签自动经 zh_tags 映射为自然中文。
  - 按母题景别（特写/近景 → 上半身）自动过滤下装/鞋袜，防止模型强行拉远镜头。
"""
from __future__ import annotations

import json
import math
import os
import re

from . import zh_tags as ZT
from . import pose_bridge as P

HERE = os.path.dirname(os.path.abspath(__file__))
SEEDS = os.path.join(HERE, "presets", "seeds_motifs.json")
SEEDS_EXTRA = os.path.join(HERE, "presets", "seeds_extra.json")
CHARS = os.path.join(HERE, "presets", "characters.json")
COSTUMES = os.path.join(HERE, "presets", "costumes.json")

# 1MP 级别 16 倍数默认画布尺寸（未连接 ResolutionSelector 宽高时自动使用）
ASPECT_PIXELS = {
    "9:16": (768, 1360),
    "2:3": (832, 1248),
    "3:4": (880, 1184),
    "4:5": (912, 1136),
    "1:1": (1024, 1024),
    "4:3": (1184, 880),
    "3:2": (1248, 832),
    "16:9": (1360, 768),
}

ASPECT_DESC_ZH = {
    "16:9": "16:9 横屏宽银幕电影构图",
    "3:2": "3:2 横屏风景构图",
    "4:3": "4:3 经典横屏构图",
    "1:1": "1:1 平衡方形构图",
    "4:5": "4:5 竖屏杂志封面构图",
    "3:4": "3:4 竖屏肖像构图",
    "2:3": "2:3 竖屏海报构图",
    "9:16": "9:16 竖屏宽幅构图",
}

COSTUME_TPL_ZH = {
    "ceremonial_formal": "典雅仪式感礼服，修身束腰上衣配不对称层叠短裙摆、精致金属扣饰与轻盈飘带，整体利落高级不显厚重",
    "technical_bodysuit": "修身机能风贴身作战服，带有精致几何走线、轻量护甲片与半透明外搭罩衫，利落贴合身形",
    "layered_drape": "三层半透明轻纱叠穿礼服，配利落硬质衣领与金属扣饰，褶皱清晰飘逸富有层次感",
    "panel_armor": "轻量科幻板片轻甲装，修身内衬外搭简洁悬浮护板与精细铰链细节，兼具机械精度与轻盈感",
    "court_formal": "古典宫廷礼服，高领修身剪裁配燕尾下摆、精致盘扣与腰间宝石飘带，剪裁锋利干练",
    "theatrical_cape": "歌剧舞台风宽披风礼服，硬质肩轭搭配修身内衬、高领与单侧精致胸针，轮廓极具戏剧张力",
    "tailored_suit": "利落收腰西装套装，短款修身剪裁外套配高领内搭、直筒长裤与精致领巾细节，挺括干练",
    "fluid_drape": "流体刀褶礼服，从腰部到裙摆自然展开的立体细褶搭配修身腰封与轻盈垂坠衣袖",
}

LOWER_ONLY_KW = (
    "skirt", "pants", "trousers", "jeans", "shorts", "leggings", "culottes",
    "thighhighs", "thigh-high", "stockings", "pantyhose", "tights", "socks",
    "kneehighs", "boots", "shoes", "heels", "loafers", "sandals", "sneakers",
    "footwear", "barefoot", "garter", "anklet", "hakama", "pleated skirt",
    "miniskirt", "pencil skirt", "long skirt", "shorts under",
)

HAIR_LOCK_ZH = "严格锁定人物原本的发色与高光色调（{hair}），作为稳定纯正的局部发色清晰呈现，保持原有色相与饱和度。"
NO_TEXT_ZH = "纯画面无字构图，画面干净纯粹，仅保留人物、服饰与环境视觉元素。"

# 9 档画面风格预设（提示词与风格 LoRA 协同控制，默认人物年龄统一为少女）
STYLE_PRESETS = {
    "跟随母题（默认）": {
        "mode": "keep",
        "style_zh": "",
        "qual_zh": "",
        "meta": [],
        "is_cosplay": False,
        "is_lora_only": False,
    },
    "真人 Cosplay · 写实摄影": {
        "mode": "cosplay_photo",
        "style_zh": "真实单反商业人像摄影实拍，全画幅 85mm f/1.4 定焦镜头，浅景深自然虚化，真实细腻的肌肤纹理、自然光影反射、实体服装布料缝线与自然假发丝质感，纯正相机实拍风格。",
        "qual_zh": "真实人像摄影质感，肤色通透自然、眼神清澈有神、双手五指形态自然准确、画面纯净细腻。",
        "meta": ["写实摄影", "Cosplay人像"],
        "is_cosplay": True,
        "is_lora_only": False,
    },
    "日系胶片 · 氛围 Cosplay": {
        "mode": "cosplay_film",
        "style_zh": "日系中画幅胶片人像实拍摄影，富士胶片清透青绿与暖白影调，细微自然胶片颗粒，漫展外景与街头自然光抓拍感，真实肌肤、自然发丝与实体 Cosplay 服装垂坠质感。",
        "qual_zh": "日系胶片人像摄影质感，空气感通透、光影温柔自然、双手与五官自然生动。",
        "meta": ["日系胶片摄影", "Cosplay人像"],
        "is_cosplay": True,
        "is_lora_only": False,
    },
    "2.5D 精美 CG / 手办质感": {
        "mode": "cg_25d",
        "style_zh": "2.5D 半写实游戏 CG 渲染插画，柔和通透的次表面散射肌肤光泽、立体明暗光影雕刻、细腻丝绸与金属材质反射，兼具动漫角色美感与手办级立体细节。",
        "qual_zh": "2.5D CG 立体渲染表现，人物比例协调优美、材质高光分明、双手五指形态准确。",
        "meta": ["2.5D CG", "角色插画"],
        "is_cosplay": False,
        "is_lora_only": False,
    },
    "精致赛璐珞 · 剧场版动漫": {
        "mode": "anime_cel",
        "style_zh": "日式剧场版动画赛璐珞插画，干净纤细的彩色线稿、层次分明的明暗赛璐珞上色、柔和清澈的空气光晕与克制协调的配色层次。",
        "qual_zh": "剧场版动画定格视觉表现，五官清晰灵动、光影层次分明、双手五指准确。",
        "meta": ["动漫插画", "赛璐珞动画"],
        "is_cosplay": False,
        "is_lora_only": False,
    },
    "高光厚涂 · 现代二次元": {
        "mode": "anime_impasto",
        "style_zh": "现代二次元厚涂插画，细腻通透的肌肤与发丝高光、丰富的环境光漫反射、层次分明的笔触过渡与细腻的服饰材质刻画。",
        "qual_zh": "现代二次元厚涂插画表现，神态细腻动人、光影通透立体、双手五指自然准确。",
        "meta": ["动漫插画", "厚涂插画"],
        "is_cosplay": False,
        "is_lora_only": False,
    },
    "90年代复古动画": {
        "mode": "anime_90s",
        "style_zh": "1990年代日式复古剧场版赛璐珞动画截图画风，手工上色柔和颗粒感、轻微复古胶片色差、克制怀旧的电影影调与经典动漫线条。",
        "qual_zh": "90年代复古动画胶片定格质感，怀旧氛围克制自然、画面整洁清晰。",
        "meta": ["动漫插画", "90年代复古动画"],
        "is_cosplay": False,
        "is_lora_only": False,
    },
    "水彩 / 油画艺术插画": {
        "mode": "art_paint",
        "style_zh": "现代水彩与油画融合手绘插画，通透晕染的透明水彩边缘、温润厚重的油画笔触肌理与细腻水彩纸张质感，色彩典雅诗意。",
        "qual_zh": "手绘艺术插画表现，笔触自然流畅、色彩层次温润、神情灵动优雅。",
        "meta": ["手绘插画", "水彩油画"],
        "is_cosplay": False,
        "is_lora_only": False,
    },
    "交给风格 LoRA（不抢画风）": {
        "mode": "lora_only",
        "style_zh": "",
        "qual_zh": "清晰细腻的结构细节、自然协调的人物比例与准确的双手五指形态。",
        "meta": ["角色插画"],
        "is_cosplay": False,
        "is_lora_only": True,
    },
}
STYLE_NAMES = list(STYLE_PRESETS.keys())


def _get_style_cfg(art_style: str) -> dict:
    s = (art_style or "").strip()
    return STYLE_PRESETS.get(s) or STYLE_PRESETS["跟随母题（默认）"]

_SEED_CACHE: dict[str, tuple[tuple[int, int], dict]] = {}


def _load_json_cached(path: str) -> dict:
    try:
        st = os.stat(path)
        key = (st.st_mtime_ns, st.st_size)
    except OSError:
        return {}
    hit = _SEED_CACHE.get(path)
    if hit and hit[0] == key:
        return hit[1]
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except Exception:
        return {}
    _SEED_CACHE[path] = (key, data)
    return data


def all_seeds() -> list[dict]:
    out = list(_load_json_cached(SEEDS).get("seeds") or [])
    out += list(_load_json_cached(SEEDS_EXTRA).get("seeds") or [])
    return out


def find_seed(motif_id: str) -> dict | None:
    if not motif_id:
        seeds = all_seeds()
        return seeds[0] if seeds else None
    for s in all_seeds():
        if s.get("id") == motif_id or s.get("title") == motif_id:
            return s
    return None


def seed_branch(motif_id: str) -> str:
    s = find_seed(motif_id)
    return (s or {}).get("branch") or "moss_scene"


def seed_character(motif_id: str) -> str:
    s = find_seed(motif_id)
    return (s or {}).get("character") or ""


def resolve_dimensions(aspect: str, width: int = 0, height: int = 0) -> tuple[int, int]:
    w = int(width or 0)
    h = int(height or 0)
    if w >= 256 and h >= 256:
        return w, h
    return ASPECT_PIXELS.get(aspect, (832, 1248))


def _filter_tags_by_scope(tags: list[str], scope: str) -> list[str]:
    if not tags or scope != "upper":
        return list(tags)
    kept = []
    for t in tags:
        tl = t.lower()
        if any(k in tl for k in LOWER_ONLY_KW):
            continue
        kept.append(t)
    return kept or list(tags[:6])


def _char_en_label(ch: dict) -> str:
    """保留英文人物名与作品 IP，确保 MOSS 角色一致性最高。"""
    name = (ch.get("name") or ch.get("short") or "").strip()
    work = (ch.get("work") or "").strip()
    if work and work.lower() not in name.lower():
        return f"{name} ({work})"
    return name or "anime character"


def _char_hair_zh(ch: dict) -> str:
    hair_en = (ch.get("hair_desc") or "").strip()
    if not hair_en:
        return ""
    # 常见整句/词组切分翻译
    parts = [p.strip() for p in re.split(r"[,;]+|\band\b", hair_en) if p.strip()]
    zh_parts = [ZT.translate_tag(p) for p in parts]
    return "、".join(p for p in zh_parts if p)


def _char_persona_hint(raw_id: str) -> tuple[str, str]:
    """根据角色原作身份词自动判断年龄气质与身形定位，避免把御姐/男角色硬改成少女。"""
    low = (raw_id or "").lower()
    if re.search(r"\b(1boy|young man|male character|handsome man|tall man|boy)\b", low):
        return "男性角色", "男性 Cosplayer"
    if re.search(r"\b(adult aura|adult woman|mature|tall build|tall woman|lady)\b", low):
        return "成年女性角色", "成熟气质东亚女性 Cosplayer"
    if re.search(r"\b(youthful|teen|girl|schoolgirl)\b", low):
        return "少女角色", "青春东亚少女 Cosplayer"
    return "角色", "贴合原作气质的东亚 Cosplayer"


def _char_extra_anchors_zh(raw_id: str, eye_zh: str = "") -> list[str]:
    """提取极具辨识度的二次元角色外观锚点（严格用单词边界匹配，避免把 flowing 误判为 wing）。"""
    low = (raw_id or "").lower()
    out: list[str] = []
    if ("heterochromatic" in low or "heterochromia" in low) and "异色瞳" not in (eye_zh or ""):
        out.append("辨识度鲜明的异色瞳")
    if "beauty mark" in low or "mole under" in low:
        out.append("眼下标志性泪痣")
    if re.search(r"\b(elf ears?|pointed ears?|pointy ears?)\b", low):
        out.append("修长尖耳")
    if re.search(r"\b(horns?|demon horns?|dragon horns?)\b", low):
        out.append("标志性双角")
    if re.search(r"\b(wings?|angel wings?|demon wings?|feathered wings?)\b", low):
        out.append("标志性羽翼")
    if re.search(r"\b(animal ears?|fox ears?|cat ears?|wolf ears?|rabbit ears?|bunny ears?)\b", low):
        out.append("标志性兽耳")
    return out


def _char_identity_zh(ch: dict, style_cfg: dict | None = None) -> str:
    """生成符合 MOSS-Image 动漫描写规范的主体身份句：
    保留英文角色名+作品名，绑定发色发型、瞳色及显著辨识锚点，尊重角色原作年龄与体型。"""
    en_label = _char_en_label(ch)
    hair_zh = _char_hair_zh(ch)
    accent = (ch.get("accent") or "").strip()
    accent_zh = ZT.translate_tag(accent) if accent else ""

    # 从角色词条提取外貌特征锚点
    raw_id = ch.get("identity_plain") or ch.get("identity") or ""
    eye_m = re.search(r"([a-zA-Z\- ]+eyes?)", raw_id, flags=re.I)
    eye_zh = ZT.translate_tag(eye_m.group(1).strip()) if eye_m else ""
    if eye_zh in ("眼眸", "眼睛", "双眸"):
        eye_zh = ""
    persona_zh, cosplay_zh = _char_persona_hint(raw_id)
    extra_anchors = _char_extra_anchors_zh(raw_id, eye_zh=eye_zh)

    details = []
    if hair_zh:
        details.append(f"发型发色为{hair_zh}")
    if eye_zh:
        details.append(f"眼眸为{eye_zh}")
    elif accent_zh:
        details.append(f"主题代表色为{accent_zh}")
    details.extend(extra_anchors)

    feat = f"，{'，'.join(details)}" if details else ""
    short_name = ch.get("short") or en_label
    if style_cfg and style_cfg.get("is_cosplay"):
        return (
            f"画面主体为扮演 {en_label} 的{cosplay_zh}{feat}。"
            f"以真实自然的五官、细腻肌肤纹理、自然假发丝与美瞳还原 {short_name} 的原作气质、发型轮廓与原本的身材比例，"
            "妆容精致贴合、眼神清澈有神、双手真实自然。"
        )
    return (
        f"画面主体为来自原作的{persona_zh} {en_label}{feat}。"
        f"准确呈现 {short_name} 原本的面容特征、眼部神态、发型轮廓与原作身材比例，脸部与双手刻画清晰生动。"
    )


def _build_outfit_zh(
    seed: dict,
    ch: dict | None,
    costume: str,
    outfit_tags: list[str],
    no_outfit: bool,
    log: list[str],
    force_scope: str = "",
) -> str:
    if no_outfit:
        log.append("服装: 已启用 LORA 服装触发词模式，跳过服装段")
        return ""

    zh_slots = seed.get("zh_slots") or {}
    short = (ch or {}).get("short") or "角色"
    shot = (seed.get("shot") or "").strip()
    scope = force_scope or seed.get("outfit_scope") or ("upper" if shot in ("特写", "近景") else "full")

    # 1) 保持母题原服装
    if costume == "keep" and not outfit_tags:
        orig = (zh_slots.get("default_outfit") or seed.get("default_outfit") or "").strip()
        if orig:
            log.append("服装: 保持母题原服装")
            return orig.replace("{char}", short).replace("{short}", short)
        log.append("服装: 母题无单独服装段，随场景保持原样")
        return ""

    # 2) 指定了角色官方服装或服装库单品 → 映射为中文
    if outfit_tags:
        filtered = _filter_tags_by_scope(outfit_tags, scope)
        zh_items = ZT.translate_tags(filtered, limit=16)
        item_str = "、".join(zh_items)
        if costume not in ("auto", "keep", ""):
            tpl_zh = COSTUME_TPL_ZH.get(costume, "")
            log.append(f"服装: 版型「{costume}」+ 中文映射单品 {len(zh_items)} 条（scope={scope}）")
            if tpl_zh:
                return f"身穿{tpl_zh}，并自然融合以下服装单品：{item_str}。材质、褶皱、衣边与光影和场景完全统一。"
        if scope == "upper":
            log.append(f"服装: 上半身中文映射单品 {len(zh_items)} 条（景别={shot or '近景'}，已过滤下装）")
            return f"上半身精准穿着：{item_str}。清晰刻画衣领、袖口、剪裁缝线与自然垂坠褶皱，贴合当前场景光影。"
        log.append(f"服装: 完整中文映射单品 {len(zh_items)} 条（scope={scope}）")
        return f"全身精准穿着：{item_str}，仅呈现上述完整搭配，自然刻画布料质感、缝线、衣摆褶皱与真实光影。"

    # 3) 仅选了通用版型
    if costume not in ("auto", "keep", ""):
        tpl_zh = COSTUME_TPL_ZH.get(costume, "")
        if tpl_zh:
            log.append(f"服装: 通用版型「{costume}」")
            return f"身穿{tpl_zh}，色彩与材质自然融入场景光影。"

    # 4) auto 回落：母题默认服装
    orig = (zh_slots.get("default_outfit") or seed.get("default_outfit") or "").strip()
    if orig:
        log.append("服装: 自动回落母题默认服装")
        return orig.replace("{char}", short).replace("{short}", short)
    return ""


def _default_normalized_layout(seed: dict) -> dict:
    """若母题未手写 layout 字段，按官方规范仅生成主体人物框（背景与光影写入 summary.caption，不强塞全图空框）。"""
    if isinstance(seed.get("layout"), dict) and seed["layout"].get("items"):
        return seed["layout"]
    shot = (seed.get("shot") or "").strip()
    if shot in ("特写", "近景"):
        char_box = [0.06, 0.12, 0.96, 0.88]
    elif shot == "远景":
        char_box = [0.20, 0.22, 0.92, 0.78]
    else:
        char_box = [0.10, 0.16, 0.95, 0.84]
    return {
        "canvas": "single",
        "items": [
            {"id": "char_main", "label": "character", "role": "character", "bbox": char_box, "caption": "{character_full}"},
        ],
    }


def build_layout_data(
    motif_id: str,
    char_key: str = "miku",
    aspect: str = "9:16",
    costume: str = "auto",
    char_obj: dict | None = None,
    outfit_tags: list[str] | None = None,
    display_text: str = "",
    no_text: bool = False,
    no_outfit: bool = False,
    hair_lock: bool = False,
    display_mode: str = "all",
    pose_id: str = "",
    pose_mode: str = "精准深度",
    art_style: str = "跟随母题（默认）",
) -> tuple[dict, list[str]]:
    """融合母题 + 角色 + 服装 + 画面风格，生成归一化（0~1）中文画框布局对象，供面板二次编辑与 JSON 渲染。"""
    seed = find_seed(motif_id)
    if seed is None:
        raise ValueError(f"母题不存在：{motif_id}")

    log: list[str] = [f"母题: {seed.get('zh') or seed.get('title') or seed.get('id')}"]
    outfit_tags = list(outfit_tags or [])
    zh = seed.get("zh_slots") or {}
    style_cfg = _get_style_cfg(art_style)
    if style_cfg["mode"] != "keep":
        log.append(f"画面风格: {art_style}")

    keep_char = (not char_key) or char_key in ("keep", "保持母题原样")
    if keep_char:
        short = "少女"
        en_label = "少女"
        char_id_text = (zh.get("default_character") or seed.get("default_character") or "一位青春少女角色").strip()
        log.append("角色: 保持母题原角色")
    else:
        if char_obj is None:
            raise ValueError(f"角色数据缺失：{char_key}")
        short = char_obj.get("short") or char_obj.get("name") or char_key
        en_label = _char_en_label(char_obj)
        char_id_text = _char_identity_zh(char_obj, style_cfg=style_cfg)
        log.append(f"角色: 替换为 {char_obj.get('zh') or short}（{en_label}）")
        if hair_lock and char_obj.get("hair_desc"):
            char_id_text += " " + HAIR_LOCK_ZH.format(hair=_char_hair_zh(char_obj) or char_obj["hair_desc"])
            log.append("发色: 已开启 🔒 锁定发色")

    pose_scope = ("upper" if (pose_id or "").startswith("upper") else "full") if (pose_id or "").strip() else ""
    outfit_zh = _build_outfit_zh(seed, None if keep_char else char_obj, costume, outfit_tags, no_outfit, log, force_scope=pose_scope)

    asp_zh = ASPECT_DESC_ZH.get(aspect, f"{aspect} 构图")
    has_pose = bool((pose_id or "").strip())
    pmode = (pose_mode or "精准深度").strip()
    if pmode not in ("精准深度", "宽松深度", "仅转画框"):
        pmode = "精准深度"
    pose_boxes_info = None
    if has_pose:
        # 启用姿势参考时，母题原姿势与强绑定场景自动让路，并将姿势日文名全面转为流畅中文
        po = P.get_pose(pose_id) or {}
        p_angle = po.get("angle_zh") or ""
        p_cat = po.get("cat_zh") or ""
        p_name_zh = po.get("name_zh") or P.translate_pose_name(po.get("name") or "")
        p_detail = f"（{p_angle}{p_cat}：{p_name_zh}）" if p_name_zh else (f"（{p_angle}{p_cat}）" if (p_angle or p_cat) else "")
        style_zh = "日式剧场版动漫插画，干净纤细的彩色线稿、层次分明的赛璐珞上色与通透自然光影。"
        if pmode == "仅转画框":
            rw, rh = resolve_dimensions(aspect, 0, 0)
            pose_boxes_info = P.extract_pose_layout_boxes(pose_id, rw, rh)
            part_hints = " ".join(pt["hint"] for pt in (pose_boxes_info.get("parts") or []) if pt.get("hint"))
            comp_zh = f"人物位于{pose_boxes_info['pos_hint']}，采用{p_angle or '自然'}机位与{asp_zh}{p_detail}，留出完整肢体边距。"
            pose_zh = (
                f"{en_label}自然摆出精准肢体与手部姿势{p_detail}，"
                f"{part_hints + ' ' if part_hints else ''}"
                "身材曲线与头身比完全遵循角色原作设定与当前画风，体态柔和灵动，神情自然生动，发丝与衣摆随动作自然飘逸。"
            )
            scene_zh = "简洁干净且富有氛围感的柔和背景环境，前景与远景层次通透，自然衬托人物主体与姿态。"
            light_zh = "柔和主光从画布侧上方照亮近侧脸颊、肩颈与服装纹理，远侧保留轻柔冷色过渡阴影，发丝边缘带清晰轮廓光。"
            qual_zh = "动漫插画表现清晰整洁，角色比例还原原作，双手五指形态自然准确。"
            log.append(f"姿势转画框: 已将「{pose_id}」{p_detail}转为精准人物定位框与中文动作描述（单人物单框符合官方规范，深度强度已归零）")
        elif pmode == "宽松深度":
            comp_zh = f"采用{asp_zh}，参考柔化深度图的人物大致姿势、身体朝向与镜头视角{p_detail}，放松轮廓束缚，自然呈现角色原作的头身比与身材比例。"
            pose_zh = (
                f"{en_label}参考柔化深度图摆出大致肢体与手部姿势{p_detail}，"
                "保持动作朝向与手部位置自然准确，同时完整保留角色原本的优美身材比例与柔美线条美感，体态轻盈流畅，神情自然生动。"
            )
            scene_zh = "简洁干净且富有氛围感的柔和背景环境，前景与远景层次通透，自然衬托人物主体与姿态。"
            light_zh = "柔和主光从侧上方照亮近侧脸颊与服装材质，远侧保留轻柔阴影层次，发丝与肩部带柔和轮廓光。"
            qual_zh = "动漫插画线条干净、比例协调优美、双手五指形态准确。"
            log.append(f"宽松深度: 已启用柔化深度图「{pose_id}」{p_detail}（建议工作流 MOSSImageControl 的 end_percent 设为 0.25~0.35）")
        else:
            comp_zh = f"采用{asp_zh}，严格遵循参考深度图的人物构图、镜头视角与空间透视关系{p_detail}。"
            pose_zh = (
                f"{en_label}严格按照参考深度图摆出精准肢体与手部姿势{p_detail}，"
                "双手、手臂与双腿位置严格贴合深度图轮廓，双手自然空手舒展、画面主体简洁纯粹，神情自然生动，发丝与衣摆随动作自然舒展。"
            )
            scene_zh = "简洁干净且富有氛围感的柔和背景环境，层次通透，自然衬托人物主体与姿态轮廓。"
            light_zh = "柔和主光从侧上方照亮人物面部与服装表面，暗部保留通透过渡阴影，发丝边缘带自然轮廓光。"
            qual_zh = "动漫插画结构清晰、比例准确、双手五指形态自然。"
            log.append(f"姿势让路: 已启用精准深度图「{pose_id}」{p_detail}，母题原场景与原姿势自动让路")
    else:
        style_zh = (zh.get("style") or seed.get("style") or "日式剧场版动漫插画，细腻赛璐珞上色与通透自然光影氛围。").strip()
        comp_zh = (zh.get("composition") or seed.get("composition") or "").strip().replace("{char}", en_label).replace("{short}", short)
        pose_zh = (zh.get("pose_action") or seed.get("pose_action") or "").strip().replace("{char}", en_label).replace("{short}", short)
        scene_zh = (zh.get("scene") or seed.get("scene") or "").strip().replace("{char}", en_label).replace("{short}", short)
        light_zh = (zh.get("lighting") or seed.get("lighting") or "").strip().replace("{char}", en_label).replace("{short}", short)
        qual_zh = (zh.get("quality") or seed.get("quality") or "").strip()

    # 应用用户指定的「画面风格」覆盖（非默认时，全面替换媒介/画风/画质词，避免和写实摄影或外部 LoRA 打架）
    if style_cfg["mode"] != "keep":
        if style_cfg["is_lora_only"]:
            style_zh = ""
            qual_zh = style_cfg["qual_zh"]
        else:
            style_zh = style_cfg["style_zh"]
            qual_zh = style_cfg["qual_zh"]
            if style_cfg["is_cosplay"]:
                # 写实 Cosplay 时清掉姿势描述里可能残留的“二次元”字眼
                comp_zh = comp_zh.replace("二次元原作", "真实人像").replace("二次元", "写实")
                pose_zh = pose_zh.replace("二次元", "写实")

    char_full = " ".join(x for x in (char_id_text, pose_zh, outfit_zh) if x).strip()

    # 官方画风独立首句规则：画风始终为 summary.caption 第一句，其次接构图/画幅、场景、光影与视觉表现
    summary_parts: list[str] = []
    if style_zh:
        summary_parts.append(style_zh)
    if comp_zh:
        summary_parts.append(comp_zh if (asp_zh in comp_zh or has_pose) else f"{asp_zh}。{comp_zh}")
    else:
        summary_parts.append(f"{asp_zh}。")
    if scene_zh:
        summary_parts.append(scene_zh)
    if light_zh:
        summary_parts.append(light_zh)
    if no_text:
        summary_parts.append(NO_TEXT_ZH)
        log.append("文字: 禁止画面出现文字")
    if qual_zh:
        summary_parts.append(qual_zh)

    if has_pose:
        # 严格遵守 MOSS-Image 官方 Layout 规范：
        # 1) 同一人物仅使用 1 个 character 框（不拆分头部/上肢/下肢叠加框）；
        # 2) 背景环境与全局光照已写入 summary.caption，不硬塞全图 [0,0,1,1] 空 object 框。
        char_bb = (pose_boxes_info["char_bbox"] if (pmode == "仅转画框" and pose_boxes_info)
                   else [0.06, 0.14, 0.96, 0.86])
        base_layout = {
            "canvas": "single",
            "meta": ["动漫插画"],
            "palette": [],
            "items": [
                {"id": "pose_char", "label": "character", "role": "character", "bbox": char_bb, "caption": "{character_full}"},
            ],
        }
    else:
        base_layout = _default_normalized_layout(seed)
    items_out: list[dict] = []
    has_text_box = False

    for idx, it in enumerate(base_layout.get("items") or []):
        label = it.get("label") or "object"
        role = it.get("role") or label
        bbox = list(it.get("bbox") or [0.1, 0.1, 0.9, 0.9])
        cap = (it.get("caption") or "").strip()

        if "{character_full}" in cap or (role == "character" and not cap):
            cap = cap.replace("{character_full}", char_full) if cap else char_full
        else:
            cap = (cap
                   .replace("{char}", en_label)
                   .replace("{short}", short)
                   .replace("{identity}", char_id_text)
                   .replace("{pose}", pose_zh)
                   .replace("{outfit}", outfit_zh)
                   .replace("{scene}", scene_zh)
                   .replace("{lighting}", light_zh))
            # 如果母题的 character 框写了特定动作但未显式占位，自动拼入替换后的角色与服装
            if label == "character" and not keep_char and en_label not in cap:
                cap = f"{char_id_text} {cap} {outfit_zh}".strip()

        item_obj = {
            "id": it.get("id") or f"box_{idx + 1}",
            "label": label,
            "caption": cap.strip(),
            "bbox": [round(max(0.0, min(1.0, float(v))), 4) for v in bbox[:4]],
        }
        if label == "text":
            has_text_box = True
            item_obj["text"] = (display_text.strip() if display_text.strip() else (it.get("text") or ""))
            if no_text:
                continue
        items_out.append(item_obj)

    # 若用户填写了画面文字且当前母题没有 text 框，自动在上方留白处添加一个可编辑文字框
    dt = (display_text or "").strip()
    if dt and not no_text and not has_text_box:
        items_out.append({
            "id": "title_text",
            "label": "text",
            "caption": ("主标题排版文字，清晰醒目地融入画面上方留白区，与人物面部错落排布、视觉通透。"
                        if display_mode == "title"
                        else "自然融入构图留白区域的精致排版文字，边缘清晰可读，与人物主体和谐留白。"),
            "text": dt,
            "bbox": [0.04, 0.12, 0.16, 0.88],
        })
        log.append(f'文字: 自动添加文字框 "{dt}"')

    layout_meta = (list(base_layout.get("meta") or ["动漫插画"]) if has_pose
                   else list(zh.get("meta") or base_layout.get("meta") or ["动漫插画"]))
    if style_cfg["mode"] != "keep" and style_cfg.get("meta"):
        layout_meta = list(style_cfg["meta"])
    layout_data = {
        "motif_id": "" if has_pose else (seed.get("id") or motif_id),
        "motif_zh": (f"姿势参考·{pmode}" if has_pose else (seed.get("zh") or seed.get("title") or motif_id)),
        "char_key": char_key,
        "aspect": aspect,
        "canvas": base_layout.get("canvas") or "single",
        "meta": layout_meta,
        "palette": list(base_layout.get("palette") or []),
        "summary": " ".join(p for p in summary_parts if p).strip(),
        "items": items_out,
    }
    return layout_data, log


def render_layout_json(layout_data: dict, width: int = 0, height: int = 0,
                       aspect: str = "9:16") -> str:
    """将归一化（0~1）画框布局编译为 MOSS-Image 官方最终模型输入格式：
    - 根字段严格仅包含 summary / items / bbox_coord_space("abs_centralized") / bbox_format("yxyx")（省略 width/height）
    - 像素边界遵循官方 compile_prompt.py：左上向下取整、右下向上取整，夹紧画布并保证正面积，再减画布中心转为整数 yxyx
    - 单行紧凑 JSON 输出（无多余换行缩进）"""
    w, h = resolve_dimensions(aspect or layout_data.get("aspect") or "9:16", width, height)
    # 官方规范：画布宽高应为 16 的正整数倍
    w = max(256, int(round(w / 16.0)) * 16)
    h = max(256, int(round(h / 16.0)) * 16)
    half_w = w // 2
    half_h = h // 2

    canvas = layout_data.get("canvas") or "single"
    if canvas not in ("single", "multi_panel", "collage"):
        canvas = "single"
    summary_obj: dict = {
        "caption": (layout_data.get("summary") or "").strip(),
        "canvas": canvas,
    }
    meta_clean = [str(m).strip() for m in (layout_data.get("meta") or []) if str(m).strip()]
    if meta_clean:
        summary_obj["meta"] = meta_clean
    pal_clean = [str(p).strip() for p in (layout_data.get("palette") or []) if str(p).strip()]
    if pal_clean:
        summary_obj["palette"] = pal_clean

    items_rendered: list[dict] = []
    for it in (layout_data.get("items") or []):
        bb = it.get("bbox") or [0.1, 0.1, 0.9, 0.9]
        if len(bb) != 4:
            continue
        y1, x1, y2, x2 = [float(v) for v in bb]
        # 归一化比例（0~1）→ 官方像素边界（左上 floor、右下 ceil）→ 中心化整数 yxyx
        if -0.01 <= y1 <= 1.01 and -0.01 <= x1 <= 1.01 and -0.01 <= y2 <= 1.01 and -0.01 <= x2 <= 1.01:
            ny1, ny2 = min(y1, y2), max(y1, y2)
            nx1, nx2 = min(x1, x2), max(x1, x2)
            py1 = max(0, min(h - 1, math.floor(ny1 * h))) - half_h
            px1 = max(0, min(w - 1, math.floor(nx1 * w))) - half_w
            py2 = max(1, min(h, math.ceil(ny2 * h))) - half_h
            px2 = max(1, min(w, math.ceil(nx2 * w))) - half_w
        else:
            py1 = max(-half_h, min(half_h - 1, math.floor(min(y1, y2))))
            px1 = max(-half_w, min(half_w - 1, math.floor(min(x1, x2))))
            py2 = max(-half_h + 1, min(half_h, math.ceil(max(y1, y2))))
            px2 = max(-half_w + 1, min(half_w, math.ceil(max(x1, x2))))
        if py2 <= py1:
            py2 = min(half_h, py1 + 1)
        if px2 <= px1:
            px2 = min(half_w, px1 + 1)

        lbl = str(it.get("label") or "object").strip()
        if lbl not in ("character", "object", "text"):
            lbl = "object"
        cap = (it.get("caption") or "").strip()
        if not cap:
            continue

        entry: dict = {
            "label": lbl,
            "caption": cap,
            "bbox": [int(py1), int(px1), int(py2), int(px2)],
        }
        if lbl == "text":
            txt_val = str(it.get("text") or "").strip()
            if not txt_val:
                continue
            entry["text"] = txt_val
        if isinstance(it.get("tags"), list) and it["tags"]:
            entry["tags"] = [str(t).strip() for t in it["tags"] if str(t).strip()]
        if isinstance(it.get("palette"), list) and it["palette"]:
            entry["palette"] = [str(p).strip() for p in it["palette"] if str(p).strip()]
        items_rendered.append(entry)

    moss_obj = {
        "summary": summary_obj,
        "items": items_rendered,
        "bbox_coord_space": "abs_centralized",
        "bbox_format": "yxyx",
    }
    return json.dumps(moss_obj, ensure_ascii=False, separators=(",", ":"))


def assemble(
    motif_id: str,
    char_key: str = "miku",
    aspect: str = "9:16",
    costume: str = "auto",
    char_obj: dict | None = None,
    outfit_tags: list[str] | None = None,
    display_text: str = "",
    no_text: bool = False,
    no_outfit: bool = False,
    hair_lock: bool = False,
    display_mode: str = "all",
    output_mode: str = "MOSS画框JSON",
    custom_layout: str = "",
    width: int = 0,
    height: int = 0,
    pose_id: str = "",
    pose_mode: str = "精准深度",
    art_style: str = "跟随母题（默认）",
) -> tuple[str, list[str]]:
    """统一组装入口：支持「MOSS画框JSON」与「中文自然语言」两种模式。"""
    # 若用户开启 MOSS 画框 JSON 模式
    if output_mode == "MOSS画框JSON":
        custom_str = (custom_layout or "").strip()
        if custom_str:
            try:
                parsed = json.loads(custom_str)
                if isinstance(parsed, dict) and isinstance(parsed.get("items"), list):
                    # 校验自定义画框是否仍对应当前角色与母题（若角色/母题已换则自动丢弃旧画框重新融合）
                    ctx = parsed.get("_ctx") or {}
                    ctx_ok = True
                    if isinstance(ctx, dict) and ctx:
                        if ctx.get("motif") and ctx.get("motif") != motif_id:
                            ctx_ok = False
                        if ctx.get("char") and ctx.get("char") != char_key:
                            ctx_ok = False
                    if ctx_ok:
                        w, h = resolve_dimensions(aspect, width, height)
                        text = render_layout_json(parsed, w, h, aspect)
                        log = [
                            f"模式: MOSS画框JSON（已应用画框二次编辑，{len(parsed['items'])} 个框，画布 {w}×{h}）",
                        ]
                        return text, log
            except Exception:
                pass

        layout_data, log = build_layout_data(
            motif_id=motif_id, char_key=char_key, aspect=aspect,
            costume=costume, char_obj=char_obj, outfit_tags=outfit_tags,
            display_text=display_text, no_text=no_text,
            no_outfit=no_outfit, hair_lock=hair_lock,
            display_mode=display_mode, pose_id=pose_id,
            pose_mode=pose_mode, art_style=art_style,
        )
        w, h = resolve_dimensions(aspect, width, height)
        text = render_layout_json(layout_data, w, h, aspect)
        log.insert(0, f"模式: MOSS画框JSON（自动融合，{len(layout_data['items'])} 个框，画布 {w}×{h}）")
        return text, log

    # 中文自然语言模式（严格遵循官方画风首句 + 姿势让路 + 双引号文本渲染规范）
    seed = find_seed(motif_id)
    if seed is None:
        raise ValueError(f"母题不存在：{motif_id}")

    log = ["模式: 中文自然语言", f"母题: {seed.get('zh') or seed.get('title') or seed.get('id')}"]
    outfit_tags = list(outfit_tags or [])
    zh = seed.get("zh_slots") or {}
    paras: list[str] = []

    keep_char = (not char_key) or char_key in ("keep", "保持母题原样")
    if keep_char:
        short = "人物"
        en_label = "人物"
    else:
        if char_obj is None:
            raise ValueError(f"角色数据缺失：{char_key}")
        short = char_obj.get("short") or char_obj.get("name") or char_key
        en_label = _char_en_label(char_obj)

    style_cfg = _get_style_cfg(art_style)
    if style_cfg["mode"] != "keep":
        log.append(f"画面风格: {art_style}")

    has_pose = bool((pose_id or "").strip())
    pmode = (pose_mode or "精准深度").strip()
    if pmode not in ("精准深度", "宽松深度", "仅转画框"):
        pmode = "精准深度"

    asp_zh = ASPECT_DESC_ZH.get(aspect, f"{aspect} 构图")
    if has_pose:
        po = P.get_pose(pose_id) or {}
        p_angle = po.get("angle_zh") or ""
        p_cat = po.get("cat_zh") or ""
        p_name_zh = po.get("name_zh") or P.translate_pose_name(po.get("name") or "")
        p_detail = f"（{p_angle}{p_cat}：{p_name_zh}）" if p_name_zh else (f"（{p_angle}{p_cat}）" if (p_angle or p_cat) else "")
        default_style = "日式剧场版动漫插画，干净纤细的彩色线稿、层次分明的赛璐珞上色与通透自然光影。"
        if pmode == "仅转画框":
            comp_zh = f"采用{asp_zh}与{p_angle or '自然'}视角{p_detail}，留出完整肢体边距。"
            pose_zh = f"{en_label}自然摆出精准肢体与手部姿势{p_detail}，身材曲线与头身比完全遵循角色原作设定，体态柔和灵动，神情自然生动。"
            log.append(f"姿势转画框(自然语言): 「{pose_id}」{p_detail}")
        elif pmode == "宽松深度":
            comp_zh = f"采用{asp_zh}，参考柔化深度图的人物大致姿势、身体朝向与镜头视角{p_detail}。"
            pose_zh = f"{en_label}参考柔化深度图摆出大致肢体与手部姿势{p_detail}，完整保留角色原本的优美身材比例与柔美线条，神情自然生动。"
            log.append(f"宽松深度(自然语言): 「{pose_id}」{p_detail}")
        else:
            comp_zh = f"采用{asp_zh}，严格遵循参考深度图的人物构图、镜头视角与空间透视关系{p_detail}。"
            pose_zh = f"{en_label}严格按照参考深度图摆出精准肢体与手部姿势{p_detail}，双手自然空手舒展、画面主体简洁纯粹，神情自然生动。"
            log.append(f"姿势让路(自然语言): 「{pose_id}」{p_detail}")
        scene_zh = "简洁干净且富有氛围感的柔和背景环境，层次通透，自然衬托人物主体与姿态。"
        light_zh = "柔和主光从侧上方照亮近侧脸颊与服装材质，远侧保留轻柔阴影层次，发丝边缘带清晰轮廓光。"
        default_qual = "动漫插画线条干净、比例协调、双手五指形态自然准确。"
    else:
        default_style = (zh.get("style") or seed.get("style") or "日式剧场版动漫插画，细腻赛璐珞上色与通透自然光影氛围。").strip()
        comp_zh = (zh.get("composition") or seed.get("composition") or "").strip().replace("{char}", en_label).replace("{short}", short)
        pose_zh = (zh.get("pose_action") or seed.get("pose_action") or "").strip().replace("{char}", en_label).replace("{short}", short)
        scene_zh = (zh.get("scene") or seed.get("scene") or "").strip().replace("{char}", en_label).replace("{short}", short)
        light_zh = (zh.get("lighting") or seed.get("lighting") or "").strip().replace("{char}", en_label).replace("{short}", short)
        default_qual = (zh.get("quality") or seed.get("quality") or "").strip()

    if style_cfg["mode"] == "keep":
        style_zh = default_style
        qual_zh = default_qual
    elif style_cfg["is_lora_only"]:
        style_zh = ""
        qual_zh = style_cfg["qual_zh"]
    else:
        style_zh = style_cfg["style_zh"]
        qual_zh = style_cfg["qual_zh"]
        if style_cfg["is_cosplay"]:
            comp_zh = comp_zh.replace("二次元原作", "真实人像").replace("二次元", "写实")
            pose_zh = pose_zh.replace("二次元", "写实")

    # 官方画风独立首句规则：先写画风，再接构图与主体
    head_bits = [b for b in (style_zh, comp_zh if (asp_zh in comp_zh or has_pose) else f"{asp_zh}。{comp_zh}" if comp_zh else f"{asp_zh}。") if b]
    paras.append(" ".join(head_bits))
    log.append(f"画幅: {aspect}")

    if keep_char:
        orig_char = (zh.get("default_character") or seed.get("default_character") or "").strip()
        if orig_char:
            paras.append(f"主体人物：{orig_char}")
        log.append("角色: 保持母题原角色")
    else:
        paras.append(f"主体人物：{_char_identity_zh(char_obj, style_cfg=style_cfg)}")
        log.append(f"角色: 替换为 {char_obj.get('zh') or short}（{en_label}）")
        if hair_lock and char_obj.get("hair_desc"):
            paras.append(HAIR_LOCK_ZH.format(hair=_char_hair_zh(char_obj) or char_obj["hair_desc"]))
            log.append("发色: 已开启 🔒 锁定发色")

    if pose_zh:
        paras.append(f"姿态与神情：{pose_zh}")

    pose_scope = ("upper" if (pose_id or "").startswith("upper") else "full") if has_pose else ""
    outfit_zh = _build_outfit_zh(seed, None if keep_char else char_obj, costume, outfit_tags, no_outfit, log, force_scope=pose_scope)
    if outfit_zh:
        paras.append(f"服装细节：{outfit_zh}")

    if scene_zh:
        paras.append(f"场景与环境：{scene_zh}")

    if light_zh:
        paras.append(f"光影与氛围：{light_zh}")

    dt = (display_text or "").strip()
    if no_text:
        paras.append(NO_TEXT_ZH)
        log.append("文字: 禁止画面出现文字")
    elif dt:
        if display_mode == "title":
            paras.append(f'画面排版文字：在画面留白处呈现清晰醒目的主标题文字 "{dt}"，版面干净通透，与人物面部错落排布。')
            log.append(f'文字: 主标题 "{dt}"')
        else:
            paras.append(f'画面排版文字：将清晰可读的文字 "{dt}" 自然融入构图留白中，与人物主体和谐留白。')
            log.append(f'文字: 嵌入文字 "{dt}"')

    if qual_zh:
        paras.append(qual_zh)

    text = "\n\n".join(p.strip() for p in paras if p and p.strip())
    return text, log


def validate(text: str, char_key: str | None = None, branch: str = "moss_scene",
             orig_char: str = "") -> dict:
    raw = (text or "").strip()
    is_json = raw.startswith("{") and raw.endswith("}")
    words = len(re.findall(r"[A-Za-z0-9'\-]+|[\u4e00-\u9fff]", raw))
    issues: list[str] = []
    mode_tag = "MOSS中文"
    if not raw:
        issues.append("输出为空")
        paras = 0
    elif is_json:
        try:
            obj = json.loads(raw)
            n_items = len(obj.get("items") or [])
            paras = n_items + 1
            mode_tag = f"JSON·{n_items}框"
            if n_items == 0:
                issues.append("画框数量为 0")
        except Exception as exc:
            issues.append(f"JSON 格式无效：{exc}")
            paras = 1
    else:
        paras = len([p for p in raw.split("\n\n") if p.strip()])
        if words < 25:
            issues.append(f"提示词偏短（{words} 字/词）")
        if words > 3500:
            issues.append(f"提示词过长（{words} 字/词），接近 MOSS 4K token 上限")

    return {
        "words": words,
        "paras": paras,
        "pct_sum": mode_tag,
        "issues": issues,
    }
