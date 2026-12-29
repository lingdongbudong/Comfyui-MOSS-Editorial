# -*- coding: utf-8 -*-
"""MOSS 提示词 · 场景换装节点（方案 A：结构化槽位组装）。

与 Comfyui-K2-Editorial 共存零冲突：
  - 节点类名：MOSSEditorialBuilder
  - 路由前缀：/mossed
  - 角色库/服装库：通过 anima_bridge 自动共享本地 Anima 或 Comfyui-K2-Editorial 词库与缩略图
  - 元数据字段：mossed_prompt
"""
from __future__ import annotations

import asyncio
import json
import os
import random
import tempfile

from io import BytesIO

from . import anima_bridge as B
from . import moss_assembler as A
from . import pose_bridge as P
from . import zh_tags as ZT

HERE = os.path.dirname(os.path.abspath(__file__))


def _code_stamp():
    t = 0.0
    for f in ("mossed_node.py", "moss_assembler.py", "zh_tags.py", "pose_bridge.py", "anima_bridge.py"):
        try:
            t = max(t, os.path.getmtime(os.path.join(HERE, f)))
        except OSError:
            pass
    return round(t, 3)


THUMBS = os.path.join(HERE, "thumbs")
SEEDS_FILE = os.path.join(HERE, "presets", "seeds_motifs.json")
SEEDS_EXTRA_FILE = os.path.join(HERE, "presets", "seeds_extra.json")
CHARS_FILE = os.path.join(HERE, "presets", "characters.json")
COSTUMES_FILE = os.path.join(HERE, "presets", "costumes.json")
MANIFEST = os.path.join(HERE, "presets", "manifest.json")
FAVS_FILE = os.path.join(HERE, "presets", "user_favs.json")
LOCK_FILE = os.path.join(HERE, "presets", "user_char_outfit.json")
POOLS_FILE = os.path.join(HERE, "presets", "user_random_pools.json")
MOTIF_ASPECT_FILE = os.path.join(HERE, "presets", "user_motif_aspect.json")

NODE_NAME = "MOSSEditorialBuilder"
ASPECTS = ["9:16", "2:3", "3:4", "4:5", "1:1", "4:3", "3:2", "16:9"]
AUTO = "自动（跟随母题）"
KEEP = "保持母题原样"

RAND_OFF = "关闭"
CHAR_POOLS = [RAND_OFF, "收藏角色", "指定作品"]
MOTIF_POOLS = [RAND_OFF, "收藏场景", "勾选场景"]

_JSON_CACHE: dict = {}


def _load_json(path: str, default):
    try:
        st = os.stat(path)
        key = (st.st_mtime_ns, st.st_size)
    except OSError:
        return default
    hit = _JSON_CACHE.get(path)
    if hit and hit[0] == key:
        return hit[1]
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except Exception:
        return default
    _JSON_CACHE[path] = (key, data)
    return data


def _write_json(path: str, obj) -> None:
    d = os.path.dirname(path)
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".mossed_", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(obj, fh, ensure_ascii=False, indent=1)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def seed_choices() -> list[str]:
    ids = [s["id"] for s in _load_json(SEEDS_FILE, {}).get("seeds", [])]
    ids += [s["id"] for s in _load_json(SEEDS_EXTRA_FILE, {}).get("seeds", [])]
    return ids or ["moss_default_scene"]


def costume_ids() -> list[str]:
    d = _load_json(COSTUMES_FILE, {})
    return [t["id"] for t in (d.get("templates") or [])]


def resolve_char(key: str):
    local = _load_json(CHARS_FILE, {}).get("characters", {})
    if key in local:
        return local[key]
    return B.char_entry(key)


def auto_official_tags(char_key: str, motif: str, costume: str,
                       tags: list[str]) -> tuple[list[str], str]:
    """换角色且未手选服装/版型时，自动套用该角色的官方服装预设。"""
    if tags or costume != "auto" or not char_key or char_key in ("keep", AUTO, KEEP):
        return tags, ""
    outs = B.char_outfits(char_key)
    if not outs:
        return tags, ""
    oid = next((o["id"] for o in outs if o.get("id") == "default"), outs[0]["id"])
    got = B.outfit_tags("char", oid, char_key)
    if not got:
        return tags, ""
    return got, f"服装: 自动套用「{char_key}」官方服装（{oid}，{len(got)} 条）"


def _file_stamp(path: str) -> tuple:
    try:
        st = os.stat(path)
        return (st.st_mtime_ns, st.st_size)
    except OSError:
        return (0, 0)


def _favs_all() -> dict:
    d = _load_json(FAVS_FILE, {}) or {}
    return {k: list(d.get(k) or [])
            for k in ("characters", "costumes", "motifs", "works")}


def pool_state() -> dict:
    d = _load_json(POOLS_FILE, {}) or {}
    out = {"motif": [x for x in (d.get("motif") or []) if isinstance(x, str)]}
    out["last"] = d.get("last") or {}
    return out


def save_pool_state(data: dict) -> None:
    try:
        _write_json(POOLS_FILE, {"motif": data.get("motif") or [],
                                 "last": data.get("last") or {}})
    except Exception as exc:
        print(f"[MOSS-Editorial] 随机池写入失败：{exc}")


MOTIF_ASPECT_CYCLE = ("portrait", "landscape", "square")
MOTIF_ASPECT_ZH = {"portrait": "竖屏", "landscape": "横屏",
                   "both": "通用", "square": "方屏"}


def motif_aspect_user() -> dict:
    d = _load_json(MOTIF_ASPECT_FILE, {}) or {}
    a = d.get("aspects")
    return dict(a) if isinstance(a, dict) else {}


def save_motif_aspect(mid: str, aspect: str) -> dict:
    cur = motif_aspect_user()
    if aspect == "both":
        cur.pop(mid, None)
    else:
        cur[mid] = aspect
    _write_json(MOTIF_ASPECT_FILE, {
        "_meta": {"note": "场景卡片默认画幅的用户覆盖层", "values": MOTIF_ASPECT_ZH},
        "aspects": cur,
    })
    return cur


def merge_motif_aspect(man: dict) -> dict:
    ov = motif_aspect_user()
    if ov:
        man["motifs"] = [(dict(m, aspect=ov[m["id"]]))
                         if isinstance(m, dict) and m.get("id") in ov else m
                         for m in (man.get("motifs") or [])]
    man["aspect_overrides"] = len(ov)
    return man


_ID_CACHE: dict = {}


def char_index() -> list[dict]:
    stamp = []
    for kind, d in B.sources():
        p = os.path.join(d, "anima_v4_characters.json")
        if os.path.isfile(p):
            stamp.append((kind, _file_stamp(p)))
    key = tuple(stamp)
    hit = _ID_CACHE.get("index")
    if hit and hit[0] == key:
        return hit[1]
    rows = B.index()
    _ID_CACHE["index"] = (key, rows)
    return rows


def all_char_ids() -> list[str]:
    ids = list((_load_json(CHARS_FILE, {}).get("characters") or {}).keys())
    seen = set(ids) | set(B.alias_targets())
    for r in char_index():
        if r["id"] not in seen:
            ids.append(r["id"])
            seen.add(r["id"])
    return ids


def char_pool(mode: str, work: str = "") -> tuple[list[str], str]:
    mode = (mode or RAND_OFF).strip()
    if mode == RAND_OFF:
        return [], ""
    if mode == "指定作品":
        w = (work or "").strip().lower()
        if w:
            ids = [r["id"] for r in char_index()
                   if (r.get("work_en") or "").lower() == w]
            if ids:
                return ids, f"作品 {w}（{len(ids)} 人）"
        return all_char_ids(), f"⚠ 作品「{w or '未指定'}」无角色，回退全库"
    valid = set(all_char_ids())
    fav = [i for i in _favs_all()["characters"] if i in valid]
    if fav:
        return fav, f"收藏角色（{len(fav)} 人）"
    return all_char_ids(), "⚠ 收藏角色为空，回退全库"


def motif_pool(mode: str) -> tuple[list[str], str]:
    mode = (mode or RAND_OFF).strip()
    if mode == RAND_OFF:
        return [], ""
    valid = seed_choices()
    vset = set(valid)
    if mode == "收藏场景":
        ids = [i for i in _favs_all()["motifs"] if i in vset]
        if ids:
            return ids, f"收藏场景（{len(ids)} 条）"
        return valid, "⚠ 收藏场景为空，回退全库"
    ids = [i for i in pool_state()["motif"] if i in vset]
    if ids:
        return ids, f"勾选场景（{len(ids)} 条）"
    return valid, "⚠ 勾选场景为空，回退全库"


def motif_zh(mid: str) -> str:
    man = _load_json(MANIFEST, {})
    for m in man.get("motifs") or []:
        if m.get("id") == mid:
            return m.get("zh") or m.get("title") or mid
    return mid


class MOSSEditorialBuilder:
    @classmethod
    def INPUT_TYPES(cls):
        seed_list = seed_choices()
        return {
            "required": {
                "随机种子": ("INT", {"default": 0, "min": 0, "max": 0xFFFFFFFF, "control_after_generate": False}),
                "每次重随机": ("BOOLEAN", {"default": True}),
            },
            "optional": {
                "角色": ("STRING", {"default": "miku"}),
                "母题": (list(seed_list), {"default": seed_list[0]}),
                "画幅": (ASPECTS, {"default": "9:16"}),
                "服装": ([AUTO, KEEP] + costume_ids(), {"default": AUTO}),
                "单品": ("STRING", {"default": ""}),
                "覆盖提示词": ("STRING", {"default": "", "multiline": True}),
                "角色随机池": (CHAR_POOLS, {"default": RAND_OFF}),
                "角色随机作品": ("STRING", {"default": ""}),
                "场景随机池": (MOTIF_POOLS, {"default": RAND_OFF}),
                "LORA服装触发词": ("BOOLEAN", {"default": False}),
                "输出模式": (["MOSS画框JSON", "中文自然语言"], {"default": "MOSS画框JSON"}),
                "画框布局数据": ("STRING", {"default": "", "multiline": True}),
                "画布宽度": ("INT", {"default": 0, "min": 0, "max": 8192}),
                "画布高度": ("INT", {"default": 0, "min": 0, "max": 8192}),
                "姿势参考": ("STRING", {"default": ""}),
                "姿势模式": (["精准深度", "宽松深度", "仅转画框"], {"default": "精准深度"}),
                "姿势对齐人物框": ("BOOLEAN", {"default": False}),
                "姿势控制强度": ("FLOAT", {"default": 0.85, "min": 0.0, "max": 2.0, "step": 0.05}),
                "画面风格": (A.STYLE_NAMES, {"default": "跟随母题（默认）"}),
                "触发词输入": ("STRING", {"default": "", "forceInput": False}),
            },
            "hidden": {
                "prompt": "PROMPT", "extra_pnginfo": "EXTRA_PNGINFO",
                "unique_id": "UNIQUE_ID",
            },
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING", "IMAGE", "FLOAT")
    RETURN_NAMES = ("提示词", "自检报告", "元数据", "姿势深度图", "姿势强度")
    FUNCTION = "generate"
    CATEGORY = "MOSS/提示词"
    DESCRIPTION = "MOSS-Image 场景母题换人换装提示词节点：选母题场景 / 角色 / 服装 / 单品 / 画幅 → 输出自然语言提示词"

    @classmethod
    def IS_CHANGED(cls, 每次重随机=True, **kw):
        if 每次重随机:
            return float("nan")
        return (kw.get("随机种子"), kw.get("角色"), kw.get("母题"), kw.get("画幅"),
                kw.get("服装"), kw.get("单品"), kw.get("覆盖提示词"),
                kw.get("画面英文文字"), kw.get("画面不显示英文"),
                kw.get("画面文字模式"),
                kw.get("角色随机池"), kw.get("角色随机作品"), kw.get("场景随机池"),
                kw.get("LORA服装触发词"), kw.get("锁定发色"),
                kw.get("输出模式"), kw.get("画框布局数据"),
                kw.get("画布宽度"), kw.get("画布高度"),
                kw.get("姿势参考"), kw.get("姿势模式"), kw.get("姿势对齐人物框"), kw.get("姿势控制强度"),
                kw.get("画面风格"), kw.get("触发词输入"),
                _file_stamp(FAVS_FILE), _file_stamp(POOLS_FILE),
                _file_stamp(SEEDS_FILE), _file_stamp(SEEDS_EXTRA_FILE),
                _file_stamp(COSTUMES_FILE),
                _code_stamp())

    def generate(self, 随机种子, 每次重随机, 角色="miku", 母题="", 画幅="9:16",
                 服装=AUTO, 单品="", 覆盖提示词="", 画面英文文字="",
                 画面不显示英文=False, 画面文字模式="全部替换",
                 角色随机池=RAND_OFF, 角色随机作品="", 场景随机池=RAND_OFF,
                 LORA服装触发词=False, 锁定发色=False,
                 输出模式="MOSS画框JSON", 画框布局数据="", 画布宽度=0, 画布高度=0,
                 姿势参考="", 姿势模式="精准深度", 姿势对齐人物框=True, 姿势控制强度=0.75,
                 画面风格="跟随母题（默认）", 触发词输入="",
                 prompt=None, extra_pnginfo=None, unique_id=None):
        ch = None
        picked = {"角色": "", "场景": "", "角色说明": "", "场景说明": ""}
        if 覆盖提示词.strip():
            text = 覆盖提示词.strip()
            log = ["使用「覆盖提示词」，跳过装配与随机抽取"]
        else:
            seed = (random.Random().randint(0, 0xFFFFFFFF) if 每次重随机
                    else int(随机种子))
            _rand_state = random.getstate()
            random.seed(seed)
            try:
                if (角色随机池 or RAND_OFF) != RAND_OFF:
                    pool, why = char_pool(角色随机池, 角色随机作品)
                    if pool:
                        角色 = random.choice(pool)
                        picked["角色"], picked["角色说明"] = 角色, why
                if (场景随机池 or RAND_OFF) != RAND_OFF and not (姿势参考 or "").strip():
                    pool, why = motif_pool(场景随机池)
                    if pool:
                        母题 = random.choice(pool)
                        picked["场景"], picked["场景说明"] = 母题, why

                costume = "auto" if 服装 == AUTO else ("keep" if 服装 == KEEP else 服装)

                tags: list[str] = []
                if 单品.startswith("char:"):
                    tags = B.outfit_tags("char", 单品[5:], 角色)
                elif 单品.startswith("lib:"):
                    tags = B.outfit_tags("lib", 单品[4:])
                tags, _auto_why = auto_official_tags(角色, 母题, costume, tags)

                try:
                    if 角色 in ("keep", KEEP, ""):
                        ch = None
                    else:
                        ch = resolve_char(角色)
                        if ch is None:
                            raise ValueError(f"角色不存在：{角色}")
                    # 若启用了随机池抽到新角色或新场景，忽略旧的手动画框缓存，重新自动融合
                    eff_layout = "" if (picked["角色"] or picked["场景"]) else (画框布局数据 or "")
                    text, log = A.assemble(
                        母题, 角色, 画幅, costume,
                        char_obj=ch, outfit_tags=tags,
                        display_text=画面英文文字,
                        no_text=bool(画面不显示英文),
                        no_outfit=bool(LORA服装触发词),
                        hair_lock=bool(锁定发色),
                        display_mode=("title" if 画面文字模式 == "只留主标题" else "all"),
                        output_mode=输出模式 or "MOSS画框JSON",
                        custom_layout=eff_layout,
                        width=int(画布宽度 or 0),
                        height=int(画布高度 or 0),
                        pose_id=(姿势参考 or "").strip(),
                        pose_mode=(姿势模式 or "精准深度").strip(),
                        art_style=(画面风格 or "跟随母题（默认）").strip(),
                    )
                    if _auto_why:
                        log.insert(0, _auto_why)
                except Exception as exc:
                    text, log = "", [f"!! 装配失败: {exc}"]
            finally:
                random.setstate(_rand_state)
        text = text.strip()
        # 智能融合外部 LoRA 触发词（绝不往 MOSS JSON 开头硬拼 ", " 破坏 JSON 结构！）
        trig = (触发词输入 or "").strip()
        if trig and text:
            if text.startswith("{") and text.endswith("}"):
                try:
                    j_obj = json.loads(text)
                    cap = ((j_obj.get("summary") or {}).get("caption") or "").strip()
                    j_obj.setdefault("summary", {})["caption"] = f"{trig}, {cap}" if cap else trig
                    text = json.dumps(j_obj, ensure_ascii=False, separators=(",", ":"))
                except Exception:
                    text = f"{trig}, {text}"
            else:
                text = f"{trig}, {text}"

        try:
            if isinstance(prompt, dict) and unique_id is not None:
                own = prompt.get(str(unique_id))
                if isinstance(own, dict):
                    own["mossed_prompt"] = text
                    own.setdefault("inputs", {})["mossed_提示词"] = text
            if isinstance(extra_pnginfo, dict):
                extra_pnginfo["mossed_prompt"] = text
        except Exception as exc:
            print(f"[MOSS-Editorial] 元数据写入跳过：{exc}")

        rep = A.validate(text, None if 角色 == "keep" else 角色,
                         A.seed_branch(母题), A.seed_character(母题))
        fail = next((x for x in log if x.startswith("!!")), "")
        bits = []
        if picked["角色"]:
            bits.append(f"角色 {(ch or {}).get('zh') or picked['角色']}〔{picked['角色说明']}〕")
        if picked["场景"]:
            bits.append(f"场景 {motif_zh(picked['场景'])}〔{picked['场景说明']}〕")
        pick_line = ("抽中：" + " ｜ ".join(bits)) if bits else ""
        report = ((fail + "\n") if fail else "")
        # ---- 姿势深度图自动对齐画框 ----
        pose_id = (姿势参考 or "").strip()
        rw, rh = A.resolve_dimensions(画幅, int(画布宽度 or 0), int(画布高度 or 0))
        eff_layout_obj = None
        if pose_id and 姿势对齐人物框:
            # 优先读取有效自定义画框；若未手动画框，则用标准单人姿势框 [0.06, 0.14, 0.96, 0.86]（绝不沿用旧母题的横屏框！）
            if (画框布局数据 or "").strip() and not (picked["角色"] or picked["场景"]):
                try:
                    cand = json.loads(画框布局数据)
                    ctx = cand.get("_ctx") or {}
                    if isinstance(cand, dict) and isinstance(cand.get("items"), list):
                        if not (ctx.get("motif") and ctx.get("motif") != 母题):
                            eff_layout_obj = cand
                except Exception:
                    eff_layout_obj = None
            if eff_layout_obj is None:
                eff_layout_obj = {
                    "items": [{"label": "character", "bbox": [0.04, 0.10, 0.96, 0.90]}]
                }
        pmode = (姿势模式 or "精准深度").strip()
        if pmode not in ("精准深度", "宽松深度", "仅转画框"):
            pmode = "精准深度"
        soft_blur = (pmode == "宽松深度")
        pose_tensor = P.compose_pose_depth_tensor(
            pose_id, rw, rh, layout_data=eff_layout_obj,
            align_to_box=bool(姿势对齐人物框), soft_blur=soft_blur,
        )
        # 「仅转画框」模式强制把深度强度归零，自动旁路 MOSSImageControl，100% 不锁人物身材
        pose_strength = 0.0 if (not pose_id or pmode == "仅转画框") else float(姿势控制强度)
        pose_line = ""
        if pose_id:
            po = P.get_pose(pose_id) or {}
            p_zh = po.get("name_zh") or P.translate_pose_name(po.get("name") or "")
            if pmode == "仅转画框":
                pose_line = f"姿势：{po.get('code') or pose_id} {p_zh}（仅转画框 · 深度已旁路 · 不锁身材）"
            else:
                pose_line = (f"姿势：{po.get('code') or pose_id} {p_zh} "
                             f"（{pmode} · {'对齐人物框' if 姿势对齐人物框 else '全画布居中'} · 强度 {pose_strength:.2f}）")

        report += (f"篇幅 {rep['words']} 字/词 / {rep['paras']} 段 / {rep.get('pct_sum', 'MOSS')}"
                   + (f"\n{pick_line}" if pick_line else "")
                   + (f"\n{pose_line}" if pose_line else "")
                   + ("".join("\n⚠ " + i for i in rep["issues"]) if rep["issues"] else "\n✓ 校验通过"))
        meta = json.dumps({
            "角色": 角色, "母题": 母题, "画幅": 画幅, "服装": 服装, "单品": 单品,
            "画面风格": 画面风格,
            "姿势参考": pose_id, "姿势对齐人物框": bool(姿势对齐人物框), "姿势强度": pose_strength,
            "词数": rep["words"], "段数": rep["paras"], "种子": 随机种子, "装配": log,
            "抽中": picked,
        }, ensure_ascii=False)

        return {
            "ui": {"mossed_text": [text], "mossed_report": [report],
                   "mossed_picked": [json.dumps(
                       {"char": picked["角色"], "char_zh": (ch or {}).get("zh") or "",
                        "motif": picked["场景"], "motif_zh": motif_zh(picked["场景"])
                        if picked["场景"] else "",
                        "char_why": picked["角色说明"], "motif_why": picked["场景说明"]},
                       ensure_ascii=False)] if bits else [""]},
            "result": (text, report, meta, pose_tensor, pose_strength),
        }


# ----------------------------------------------------------------------------
# HTTP 路由（独立前缀 /mossed，与 /k2ed 零冲突）
# ----------------------------------------------------------------------------
ROUTE = "/mossed"


def register_routes() -> None:
    try:
        from aiohttp import web
        from server import PromptServer
        routes = PromptServer.instance.routes
    except Exception as exc:
        print(f"[MOSS-Editorial] 跳过路由注册（{exc}）")
        return

    def _merged_chars() -> list[dict]:
        local = _load_json(CHARS_FILE, {}).get("characters", {})
        rows = []
        for k, v in local.items():
            wen = v.get("work", "")
            rows.append({
                "id": k, "zh": v.get("zh") or v.get("short", k),
                "work": wen, "work_en": wen, "work_zh": B.work_zh(wen) or wen,
                "thumb": f"thumbs/{v['thumb']}.webp" if v.get("thumb") else "",
                "accent": v.get("accent", "aqua"), "pop": v.get("pop", 0),
                "local": True,
            })
        seen = {r["id"] for r in rows}
        skip = B.alias_targets()
        rows += [r for r in B.index() if r["id"] not in seen and r["id"] not in skip]
        return rows

    FAV_KINDS = {"character": "characters", "characters": "characters",
                 "costume": "costumes", "costumes": "costumes",
                 "motif": "motifs", "motifs": "motifs",
                 "work": "works", "works": "works"}

    def _favs_local() -> dict:
        d = _load_json(FAVS_FILE, {}) or {}
        return {v: list(d.get(v) or []) for v in FAV_KINDS.values()}

    def _save_favs_all(data: dict) -> None:
        try:
            _write_json(FAVS_FILE, {k: data.get(k, []) for k in FAV_KINDS.values()})
        except Exception as exc:
            print(f"[MOSS-Editorial] 收藏写入失败：{exc}")

    @routes.get(ROUTE + "/favs")
    async def _favs_get(request):
        return web.json_response(_favs_local())

    @routes.post(ROUTE + "/favs")
    async def _favs_post(request):
        try:
            body = await request.json()
        except Exception:
            body = {}
        body = body or {}
        kind = body.get("kind", "character")
        cid = body.get("id", "")
        if kind not in FAV_KINDS or not cid:
            raise web.HTTPBadRequest(text="bad kind or missing id")
        bucket = FAV_KINDS[kind]
        data = _favs_local()
        ids = data[bucket]
        on = bool(body.get("on"))
        if on and cid not in ids:
            ids.insert(0, cid)
        elif not on and cid in ids:
            ids.remove(cid)
        data[bucket] = ids
        _save_favs_all(data)
        return web.json_response(data)

    @routes.get(ROUTE + "/pick")
    async def _pick_get(request):
        st = pool_state()
        return web.json_response({"motif": st["motif"], "count": len(st["motif"]),
                                  "last": st.get("last") or {}})

    @routes.post(ROUTE + "/pick")
    async def _pick_post(request):
        try:
            body = await request.json()
        except Exception:
            body = {}
        body = body or {}
        st = pool_state()
        ids = list(st["motif"])
        if body.get("clear"):
            ids = []
        if isinstance(body.get("set"), list):
            ids = [x for x in body["set"] if isinstance(x, str)]
        for x in (body.get("add") or []):
            if isinstance(x, str) and x not in ids:
                ids.append(x)
        rm = {x for x in (body.get("remove") or []) if isinstance(x, str)}
        if rm:
            ids = [x for x in ids if x not in rm]
        st["motif"] = ids
        save_pool_state(st)
        return web.json_response({"motif": ids, "count": len(ids)})

    @routes.get(ROUTE + "/charoutfit")
    async def _lock_get(request):
        return web.json_response({"locks": _load_json(LOCK_FILE, {}) or {}})

    @routes.post(ROUTE + "/charoutfit")
    async def _lock_post(request):
        try:
            body = await request.json()
        except Exception:
            body = {}
        body = body or {}
        char = (body.get("char") or "").strip()
        oid = (body.get("id") or "").strip()
        if not char:
            raise web.HTTPBadRequest(text="missing char")
        locks = dict(_load_json(LOCK_FILE, {}) or {})
        if oid:
            locks[char] = oid
        else:
            locks.pop(char, None)
        try:
            _write_json(LOCK_FILE, locks)
        except Exception as exc:
            print(f"[MOSS-Editorial] 角色服装锁定写入失败：{exc}")
        return web.json_response({"locks": locks})

    @routes.get(ROUTE + "/chars")
    async def _chars(request):
        q = (request.query.get("q") or "").strip().lower()
        work = (request.query.get("work") or "").strip()
        offset = max(0, int(request.query.get("offset", 0) or 0))
        limit = min(200, max(1, int(request.query.get("limit", 72) or 72)))
        rows = _merged_chars()
        fav_chars = _favs_local()["characters"]
        if q:
            rows = [r for r in rows if q in (r["zh"] + r["id"] + r["work_en"] + r["work_zh"]).lower()]
        if work == "__fav__":
            fav = set(fav_chars)
            rows = [r for r in rows if r["id"] in fav]
        elif work:
            rows = [r for r in rows if r["work_en"].lower() == work.lower()]
        n_out = B.outfit_counts()
        items = [dict(r, n_outfits=n_out.get(B.alias_key(r["id"]), 0))
                 for r in rows[offset:offset + limit]]
        return web.json_response({
            "total": len(rows), "offset": offset,
            "items": items,
            "works": B.works(),
            "fav": fav_chars,
            "anima": B.available(),
        })

    @routes.get(ROUTE + "/char")
    async def _char(request):
        key = (request.query.get("id") or "").strip()
        if not key:
            raise web.HTTPBadRequest(text="missing id")
        for r in _merged_chars():
            if r["id"] == key:
                return web.json_response(
                    dict(r, n_outfits=B.outfit_counts().get(B.alias_key(key), 0)))
        raise web.HTTPNotFound()

    @routes.get(ROUTE + "/outfits")
    async def _outfits(request):
        key = request.query.get("char", "")
        def _with_zh(rows):
            out = []
            for o in rows:
                t = o.get("tags") or []
                out.append(dict(o, tags_zh=ZT.translate_tags(t) if t else []))
            return out
        return web.json_response({
            "character": _with_zh(B.char_outfits(key)) if key else [],
            "library": _with_zh(B.outfit_library()),
            "categories": B.outfit_categories(),
            "seasons": B.outfit_seasons(),
        })

    @routes.get(ROUTE + "/manifest")
    async def _manifest(request):
        man = dict(_load_json(MANIFEST, {"motifs": [], "costume_templates": []}))
        if "costume_templates" not in man:
            cos = _load_json(COSTUMES_FILE, {})
            man["costume_templates"] = [{"id": t["id"], "zh": t["zh"],
                                         "desc": t.get("desc", "")}
                                        for t in (cos.get("templates") or [])]
        man["aspects"] = ASPECTS
        man["art_styles"] = A.STYLE_NAMES
        man["auto"] = AUTO
        man["keep"] = KEEP
        man["anima"] = B.available()
        man["anima_status"] = B.status()
        merge_motif_aspect(man)
        return web.json_response(man)

    @routes.get(ROUTE + "/motif/aspect")
    async def _masp_get(request):
        ov = motif_aspect_user()
        return web.json_response({"aspects": ov, "count": len(ov)})

    @routes.post(ROUTE + "/motif/aspect")
    async def _masp_post(request):
        try:
            body = await request.json()
        except Exception:
            body = {}
        body = body or {}
        mid = str(body.get("id") or "").strip()
        asp = str(body.get("aspect") or "").strip().lower()
        if not mid or len(mid) > 96:
            raise web.HTTPBadRequest(text="missing or bad motif id")
        if asp not in MOTIF_ASPECT_CYCLE and asp != "both":
            raise web.HTTPBadRequest(
                text="aspect must be one of " + str(list(MOTIF_ASPECT_CYCLE) + ["both"]))
        try:
            cur = save_motif_aspect(mid, asp)
        except Exception as exc:
            raise web.HTTPInternalServerError(text=f"write failed: {exc}")
        if asp == "both":
            eff = "portrait"
            for m in (_load_json(MANIFEST, {}).get("motifs") or []):
                if isinstance(m, dict) and m.get("id") == mid:
                    eff = m.get("aspect") or "portrait"
                    break
        else:
            eff = asp
        return web.json_response({"ok": True, "id": mid, "aspect": eff,
                                  "count": len(cur)})

    @routes.get(ROUTE + "/thumb/{tail:.*}")
    async def _thumb(request):
        tail = request.match_info.get("tail", "").replace("\\", "/").lstrip("/")
        if tail.startswith("anima/"):
            path = B.thumb_path(tail[len("anima/"):])
        else:
            path = os.path.realpath(os.path.join(HERE, tail))
            base = os.path.realpath(THUMBS)
            try:
                inside = os.path.commonpath([path, base]) == base
            except ValueError:
                inside = False
            if not inside:
                path = None
        if not path or not os.path.isfile(path):
            raise web.HTTPNotFound()
        resp = web.FileResponse(path)
        ext = os.path.splitext(path)[1].lower()
        resp.content_type = "image/jpeg" if ext in (".jpg", ".jpeg") else ("image/png" if ext == ".png" else "image/webp")
        resp.headers["Cache-Control"] = "public, max-age=86400"
        return resp

    def _resolve_req_tags(char: str, motif: str, costume: str, item: str) -> tuple[list[str], str]:
        tags: list[str] = []
        if item.startswith("char:"):
            tags = B.outfit_tags("char", item[5:], char)
        elif item.startswith("lib:"):
            tags = B.outfit_tags("lib", item[4:])
        return auto_official_tags(char, motif, costume, tags)

    @routes.get(ROUTE + "/layout")
    async def _layout_get(request):
        """根据当前母题+角色+服装实时融合生成归一化（0~1）中文画框布局，供面板可视化编辑。"""
        q = request.query
        motif = q.get("motif", "")
        char = q.get("char", "miku")
        aspect = q.get("aspect", "9:16")
        costume = q.get("costume", "auto")
        costume = "auto" if costume == AUTO else ("keep" if costume == KEEP else costume)
        item = q.get("item", "")
        display = q.get("display", "")
        no_text = q.get("notext", "").lower() in ("1", "true", "yes")
        no_outfit = q.get("lora", "").lower() in ("1", "true", "yes")
        hair_lock = q.get("hairlock", "").lower() in ("1", "true", "yes")
        mode = "title" if q.get("mode", "").lower() in ("title", "title_only") else "all"
        w_in = int(q.get("width", 0) or 0)
        h_in = int(q.get("height", 0) or 0)
        pose_id = str(q.get("pose_id") or "").strip()
        pose_mode = str(q.get("pose_mode") or "精准深度").strip()
        art_style = str(q.get("art_style") or "跟随母题（默认）").strip()
        tags, _auto_why = _resolve_req_tags(char, motif, costume, item)
        try:
            ch = None if char in ("keep", KEEP, "") else resolve_char(char)
            if char not in ("keep", KEEP, "") and ch is None:
                raise ValueError(f"角色不存在：{char}")
            layout, log = A.build_layout_data(
                motif, char, aspect, costume,
                char_obj=ch, outfit_tags=tags,
                display_text=display, no_text=no_text,
                display_mode=mode, no_outfit=no_outfit,
                hair_lock=hair_lock, pose_id=pose_id,
                pose_mode=pose_mode, art_style=art_style,
            )
            if _auto_why:
                log.insert(0, _auto_why)
            rw, rh = A.resolve_dimensions(aspect, w_in, h_in)
            return web.json_response({
                "ok": True,
                "layout": layout,
                "width": rw,
                "height": rh,
                "log": log,
            })
        except Exception as exc:
            return web.json_response({"ok": False, "error": str(exc)}, status=400)

    async def _handle_build(params: dict):
        motif = str(params.get("motif") or "")
        char = str(params.get("char") or "miku")
        aspect = str(params.get("aspect") or "9:16")
        costume = str(params.get("costume") or "auto")
        costume = "auto" if costume == AUTO else ("keep" if costume == KEEP else costume)
        item = str(params.get("item") or "")
        display = str(params.get("display") or "")
        no_text = str(params.get("notext") or "").lower() in ("1", "true", "yes")
        no_outfit = str(params.get("lora") or "").lower() in ("1", "true", "yes")
        hair_lock = str(params.get("hairlock") or "").lower() in ("1", "true", "yes")
        mode = "title" if str(params.get("mode") or "").lower() in ("title", "title_only") else "all"
        output_mode = str(params.get("output_mode") or "MOSS画框JSON")
        custom_layout = str(params.get("custom_layout") or "")
        w_in = int(params.get("width") or 0)
        h_in = int(params.get("height") or 0)
        pose_id = str(params.get("pose_id") or "").strip()
        pose_mode = str(params.get("pose_mode") or "精准深度").strip()
        art_style = str(params.get("art_style") or "跟随母题（默认）").strip()
        tags, _auto_why = _resolve_req_tags(char, motif, costume, item)
        try:
            ch = None if char in ("keep", KEEP, "") else resolve_char(char)
            if char not in ("keep", KEEP, "") and ch is None:
                raise ValueError(f"角色不存在：{char}")
            text, log = A.assemble(
                motif, char, aspect, costume,
                char_obj=ch, outfit_tags=tags,
                display_text=display, no_text=no_text,
                display_mode=mode, no_outfit=no_outfit,
                hair_lock=hair_lock,
                output_mode=output_mode,
                custom_layout=custom_layout,
                width=w_in,
                height=h_in,
                pose_id=pose_id,
                pose_mode=pose_mode,
                art_style=art_style,
            )
            if _auto_why:
                log.insert(0, _auto_why)
            rep = A.validate(text, None if char == "keep" else char,
                             A.seed_branch(motif), A.seed_character(motif))
            return web.json_response({
                "ok": True, "text": text, "log": log, "outfit_tags": tags,
                "words": rep["words"], "paras": rep["paras"],
                "pct": rep.get("pct_sum"), "issues": rep["issues"],
            })
        except Exception as exc:
            return web.json_response({"ok": False, "error": str(exc)}, status=400)

    @routes.get(ROUTE + "/build")
    async def _build_get(request):
        return await _handle_build(dict(request.query))

    @routes.post(ROUTE + "/build")
    async def _build_post(request):
        try:
            body = await request.json()
        except Exception:
            body = {}
        return await _handle_build(body or {})

    # ---- ⑤ 姿势参考（POSE-DB-02 全站深度图，全异步线程执行，绝不阻塞 ComfyUI 事件循环） ----
    @routes.get(ROUTE + "/poses")
    async def _poses_list(request):
        q = request.query
        if q.get("refresh", "").lower() in ("1", "true", "yes"):
            await asyncio.to_thread(P.load_index, True)
        res = await asyncio.to_thread(
            P.query_poses,
            q=q.get("q", ""),
            series=q.get("series", ""),
            angle=q.get("angle", ""),
            cat=q.get("cat", ""),
            offset=max(0, int(q.get("offset", 0) or 0)),
            limit=min(120, max(1, int(q.get("limit", 48) or 48))),
        )
        return web.json_response(res)

    @routes.get(ROUTE + "/pose/img/{kind}/{pid}")
    async def _pose_img(request):
        kind = request.match_info.get("kind", "thumb")
        pid = request.match_info.get("pid", "")
        if kind not in ("thumb", "full") or not pid:
            raise web.HTTPBadRequest(text="bad pose request")
        path = await asyncio.to_thread(P.fetch_pose_file, pid, kind)
        if not path or not os.path.isfile(path):
            raise web.HTTPNotFound()
        resp = web.FileResponse(path)
        ext = os.path.splitext(path)[1].lower()
        resp.content_type = "image/png" if ext == ".png" else "image/jpeg"
        resp.headers["Cache-Control"] = "public, max-age=604800"
        return resp

    @routes.post(ROUTE + "/pose/preview")
    async def _pose_preview(request):
        try:
            body = await request.json()
        except Exception:
            body = {}
        body = body or {}
        pid = str(body.get("pose_id") or "").strip()
        aspect = str(body.get("aspect") or "9:16")
        align = bool(body.get("align", True))
        pmode = str(body.get("pose_mode") or "精准深度").strip()
        soft_blur = (pmode == "宽松深度")
        layout_obj = body.get("layout") if isinstance(body.get("layout"), dict) else None
        if layout_obj is None and body.get("motif"):
            s = A.find_seed(str(body.get("motif")))
            if s:
                layout_obj = s.get("layout")
        rw, rh = A.resolve_dimensions(aspect, 0, 0)
        scale = min(1.0, 420.0 / max(rw, rh))
        pw, ph = max(64, int(round(rw * scale))), max(64, int(round(rh * scale)))

        def _render():
            im = P.compose_pose_depth_pil(pid, pw, ph, layout_data=layout_obj,
                                          align_to_box=align, soft_blur=soft_blur)
            buf = BytesIO()
            im.save(buf, format="PNG")
            return buf.getvalue()

        png_bytes = await asyncio.to_thread(_render)
        return web.Response(body=png_bytes, content_type="image/png")
