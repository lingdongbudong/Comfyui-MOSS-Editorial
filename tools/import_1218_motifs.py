# -*- coding: utf-8 -*-
"""将 1218母题\1 中提取去重后的 35 条原生 MOSS JSON 布局母题转为中文可换人换装母题，
压制 480px webp 缩略图，并写入 presets/seeds_extra.json。"""
from __future__ import annotations

import json
import os
import re
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_JSON = r"C:\Users\VGBFC\.gemini\antigravity\brain\13892c87-0886-4518-bde0-0cafdfb86d34\scratch\extracted_moss_json.json"
OUT_EXTRA = os.path.join(HERE, "presets", "seeds_extra.json")
THUMBS_DIR = os.path.join(HERE, "thumbs", "motifs")
THUMB_W = 480

# 35 条精选元数据：(id, 中文名, 英文副标题, 系列, 题材, 标签, 景别, 中文全局风格氛围摘要)
CURATED_META = {
    "rgthree.compare._temp_pvzpa_00001_.png": (
        "moss1218_snow_blade", "雪中女剑客·刀锋映眸", "SNOW BLADE GAZE",
        "cinema_banner", "fantasy", ["exterior", "day", "season", "nature"], "特写",
        "日系二次元电影横幅，雪中女剑客的极近特写。镜头贴近刀背从刀身侧面略向上仰看双眼，修长镜面刀身从左下向右上斜贯前景掠过下巴，刀外是冷蓝深冬飞雪，刀锋映出凛冽眼神与微光。",
    ),
    "mix_a_moss_then_krea_00013_.png": (
        "moss1218_sugar_pop", "甜蜜波普贴纸志", "SUGAR MELODY POP",
        "editorial_poster", "daily", ["interior", "day"], "近景",
        "高调明快的日系波普杂志平面设计海报，温暖奶油白纸底铺满高饱和多巴胺贴纸拼贴、波点网点、星芒与元気动漫人物主视觉，构图活力四射、排版层次丰富。",
    ),
    "mix_a_moss_then_krea_00016_.png": (
        "moss1218_wonder_tea", "仙境扑克茶会", "WONDER TEA PARTY",
        "editorial_poster", "fantasy", ["interior", "day"], "中景",
        "温暖象牙白卡纸底的童话仙境扑克牌平面插画海报，融合红心菱格茶会拼贴、精致绘本动漫上色、钥匙孔几何边框与复古英文字体排版。",
    ),
    "mix_a_moss_then_krea_00029_.png": (
        "moss1218_stellar_nocturne", "星海天文台夜曲", "STELLAR NOCTURNE",
        "sacred_art", "fantasy", ["exterior", "night", "nature"], "中景",
        "无白边满幅16:9星穹交响演唱会主视觉海报，深邃星海天文台穹顶、璀璨星轨星图金线与清透发光动漫人物融为一体，优雅大气。",
    ),
    "mix_a_moss_then_krea_00031_.png": (
        "moss1218_summer_splash", "夏日蓝汽水午后", "SUMMER SPLASH!",
        "editorial_poster", "daily", ["exterior", "day", "season"], "中景",
        "清爽通透的16:9日式夏日宣传平面海报，明媚烈日、清凉泳池碧波、汽水气泡与清爽蓝白色块排版交织，洋溢透明夏日气息。",
    ),
    "mix_a_moss_then_krea_00034_.png": (
        "moss1218_abyssal_requiem", "深海巴洛克交响", "ABYSSAL REQUIEM",
        "sacred_art", "fantasy", ["exterior", "night", "nature"], "中景",
        "空灵华丽的16:9深海巴洛克交响乐主视觉海报，蔚蓝深海圣堂穹顶、发光水母与流光气泡环绕，古典华美排版与空灵光影相得益彰。",
    ),
    "mix_a_moss_then_krea_00035_.png": (
        "moss1218_verdant_aria", "翡翠温室咏叹调", "VERDANT ARIA",
        "sacred_art", "nature", ["interior", "day", "nature"], "中景",
        "丰盈璀璨的16:9新艺术运动植物学音乐会海报，玻璃温室穹顶、繁茂翡翠枝叶藤蔓、镀金装饰边框与通透自然日光交融。",
    ),
    "mix_a_moss_then_krea_00038_.png": (
        "moss1218_sanctuary_hymn", "光之圣堂赞美诗", "SANCTUARY HYMN",
        "sacred_art", "fantasy", ["interior", "day"], "中景",
        "圣洁通透的16:9白色大教堂动漫主视觉海报，雪花石膏穹顶、倾泻而下的神圣光柱、飘浮羽毛与庄严典雅的古典衬线排版。",
    ),
    "mix_a_moss_then_krea_00071_.png": (
        "moss1218_ethereal_voice", "静谧青蓝画册", "ETHEREAL VOICE",
        "editorial_poster", "daily", ["interior", "day"], "中景",
        "宁静抒情的16:9艺术画册平面设计海报，清冷通透的青蓝与留白呼吸感，轻盈光影与极简克制的精致版式排版。",
    ),
    "mix_a_moss_then_krea_00078_.png": (
        "moss1218_opalescent_foil", "珠光雕版冰幕", "OPALESCENT FOIL",
        "cinema_banner", "fantasy", ["exterior", "day"], "远景",
        "高调通透的16:9珠光箔印与雕版纹饰动漫艺术版画，珍珠白底上人物在卷曲透明冰幕与流动微光间轻盈转身，清冷高级。",
    ),
    "mix_b_krea_then_moss_00054_.png": (
        "moss1218_matcha_parlor", "昭和抹茶纯喫茶", "MATCHA PARLOR",
        "editorial_poster", "daily", ["interior", "day"], "中景",
        "温暖诱人的16:9昭和复古日式纯喫茶咖啡馆平面海报，宇治抹茶芭菲、奶油苏打、草莓蛋糕与复古暖调咖啡馆排版交相辉映。",
    ),
    "ComfyUI_temp_tptpi_00001_.png": (
        "moss1218_indigo_plane_01", "暗夜靛蓝平面·01", "NOCTURNE PLANE 01",
        "cinema_banner", "urban", ["interior", "night"], "中景",
        "低调深邃的超宽电影画幅，左侧为靛蓝与宝石蓝调暗夜动漫插画，右侧衔接严格二维纯平面几何排版色块，冷峻高级。",
    ),
    "Moss_00002_.png": (
        "moss1218_indigo_monolith_02", "暗夜紫蓝方碑·02", "NOCTURNE MONOLITH 02",
        "cinema_banner", "urban", ["interior", "night"], "中景",
        "低调深邃的暗夜靛蓝与紫罗兰动漫超宽插画，右侧拼接锐利纯平面矢量几何碑体构图，明暗克制极具设计感。",
    ),
    "Moss_00003_.png": (
        "moss1218_indigo_white_03", "暗夜白幕排版·03", "NOCTURNE WHITE 03",
        "cinema_banner", "urban", ["interior", "night"], "中景",
        "暗夜靛蓝、钴蓝与紫调的动漫超宽插画，右侧融合通高纯白二维平面留白排版区，视觉对比强烈利落。",
    ),
    "Moss_00004_.png": (
        "moss1218_abyssal_copper_04", "深海铜金暗夜·04", "ABYSSAL COPPER 04",
        "cinema_banner", "urban", ["interior", "night"], "中景",
        "深海青黛、暗靛蓝与铜琥珀金点缀的超宽暗夜动漫插画，右侧结合精细二维平面线条图形排版，沉稳华贵。",
    ),
    "mix_a_moss_then_krea_00011_.png": (
        "moss1218_tokyo_lookbook", "东京街拍穿搭志", "TOKYO OUTFIT SNAP",
        "editorial_poster", "urban", ["exterior", "day", "street"], "远景",
        "阳光明媚的16:9东京街头时尚穿搭杂志跨页，清爽日光手绘动漫人物配细节放大卡片与潮流单品标注排版。",
    ),
    "mix_a_moss_then_krea_00018_.png": (
        "moss1218_shibuya_coral", "涩谷珊瑚潮流偶像", "SHIBUYA CORAL POP",
        "editorial_poster", "urban", ["exterior", "night", "street"], "中景",
        "高饱和珊瑚粉与午夜靛蓝撞色分割背景的16:9现代涩谷街头偶像平面设计主视觉，动感张扬、时尚排版醒目。",
    ),
    "mix_a_moss_then_krea_00020_.png": (
        "moss1218_shibuya_dj_gold", "涩谷金黑DJ街潮", "SHIBUYA DJ GOLD",
        "editorial_poster", "urban", ["exterior", "night", "street"], "中景",
        "高饱和万寿菊金与曜石黑撞色分割的16:9涩谷电音DJ街头流行平面主视觉，节奏感十足、锐利潮流字体排版。",
    ),
    "mix_a_moss_then_krea_00030_.png": (
        "moss1218_gothic_gold_choir", "金箔青金哥特圣堂", "GOTHIC GOLD CHOIR",
        "sacred_art", "fantasy", ["interior", "day"], "中景",
        "神圣新艺术与哥特大教堂平面版画海报，烫金箔纹、青金石几何玫瑰窗与空灵圣咏动漫人物交织，华丽庄严。",
    ),
    "mix_a_moss_then_krea_00039_.png": (
        "moss1218_stained_glass", "彩绘花窗圣堂", "STAINED GLASS SACRED",
        "sacred_art", "fantasy", ["interior", "day"], "中景",
        "瑰丽绚烂的16:9彩色玻璃花窗大教堂动漫主视觉海报，阳光穿透宝石色花窗洒下斑斓光影，宏伟神圣。",
    ),
    "mix_a_moss_then_krea_00040_.png": (
        "moss1218_royal_noir", "暗夜巴洛克贵族", "ROYAL NOIR BAROQUE",
        "sacred_art", "fantasy", ["interior", "night"], "中景",
        "暗黑华丽的16:9古典贵族巴洛克动漫海报，深邃黑金天鹅绒质感、精致洛可可纹样与冷艳优雅的宫廷氛围。",
    ),
    "mix_a_moss_then_krea_00043_.png": (
        "moss1218_kagura_ukiyo", "现代浮世绘·神乐", "KAGURA NEO-UKIYO",
        "ukiyo_modern", "fantasy", ["exterior", "night"], "中景",
        "浓烈张扬的16:9现代日本浮世绘平面拼贴海报，朱红、墨黑与金箔浪纹碰撞，融合祭典律动与大胆书法排版。",
    ),
    "mix_a_moss_then_krea_00046_.png": (
        "moss1218_crystal_sonata", "冰晶冬日奏鸣曲", "CRYSTAL SONATA",
        "sacred_art", "fantasy", ["exterior", "day", "season", "nature"], "中景",
        "澄澈通透的16:9冰晶冬日奇幻交响主视觉海报，棱镜冰晶宫殿、漫天飘雪、银蓝极光折射与清冷典雅排版。",
    ),
    "mix_a_moss_then_krea_00047_.png": (
        "moss1218_sakura_express", "春日樱风铁道", "SAKURA EXPRESS",
        "editorial_poster", "daily", ["exterior", "day", "season", "street"], "中景",
        "锐利清新的16:9日本春日铁道宣传动漫海报，飞驰的春风电车、沿途漫天樱花、澄澈蓝天与铁道时刻表式排版。",
    ),
    "mix_a_moss_then_krea_00048_.png": (
        "moss1218_kamakura_archive", "镰仓海风画展", "KAMAKURA VISUAL ARCHIVE",
        "editorial_poster", "daily", ["exterior", "day", "nature"], "中景",
        "美术馆典藏级16:9日系画册破框展览海报，宽银幕电影画幅破框构图、镰仓海岸晴空碧海与精致策展文字排版。",
    ),
    "mix_a_moss_then_krea_00050_.png": (
        "moss1218_glass_wind", "玻璃风铃初夏", "GLASS WIND KYOTO",
        "editorial_poster", "daily", ["exterior", "day", "season"], "中景",
        "明澈饱满的16:9当代日系画册展览跨页海报，京都初夏清风、晶莹玻璃风铃折射阳光与清爽通透的编辑排版。",
    ),
    "mix_a_moss_then_krea_00051_.png": (
        "moss1218_elation_theater", "愉悦假面剧场", "ELATION THEATER",
        "ukiyo_modern", "fantasy", ["interior", "night"], "中景",
        "热烈俏皮的16:9剧场版动漫平面设计海报，绯红帷幕、假面与扑克元素飞舞，戏剧张力拉满且排版极具冲击力。",
    ),
    "mix_a_moss_then_krea_00056_.png": (
        "moss1218_festival_masquerade", "假面祭典夜宴", "FESTIVAL MASQUERADE",
        "ukiyo_modern", "fantasy", ["exterior", "night"], "中景",
        "炫目动感的16:9夏日夜祭假面狂欢动漫主视觉海报，烟火流光、狐面灯笼与大胆竖排书法汉字形成强烈视觉节奏。",
    ),
    "mix_a_moss_then_krea_00058_.png": (
        "moss1218_sanctuary_masque", "圣堂假面赞歌", "SANCTUARY MASQUE",
        "sacred_art", "fantasy", ["interior", "day"], "中景",
        "圣洁辉煌的16:9光之圣堂假面交响主视觉海报，洁白穹顶光柱与华丽戏剧假面碰撞出独特反差美学。",
    ),
    "mix_a_moss_then_krea_00059_.png": (
        "moss1218_carnival_magic", "魔术马戏嘉年华", "CARNIVAL MAGIC SHOW",
        "editorial_poster", "fantasy", ["interior", "night"], "中景",
        "超高饱和度的16:9波普马戏团魔术秀动漫海报，霓虹舞台灯球、漫天飞舞扑克牌与极具娱乐感的复古剧场排版。",
    ),
    "mix_a_moss_then_krea_00061_.png": (
        "moss1218_fools_paradise", "愉悦舞台剧场版", "FOOL'S PARADISE",
        "cinema_banner", "fantasy", ["interior", "night"], "中景",
        "大胆自由构图的16:9剧场版动画电影主视觉海报，戏剧聚光灯与纵深舞台空间搭配电影级片名与宣传语排版。",
    ),
    "mix_a_moss_then_krea_00062_.png": (
        "moss1218_crimson_moon", "红月纵书之夜", "CRIMSON MOON NIGHT",
        "ukiyo_modern", "fantasy", ["exterior", "night", "nature"], "中景",
        "惊艳唯美的新日式16:9红月夜动漫主视觉海报，硕大绯红满月悬于夜空，搭配大气磅礴的竖排书法大字与飘落花瓣。",
    ),
    "mix_a_moss_then_krea_00063_.png": (
        "moss1218_tokyo_bay_summer", "东京湾夏日恶作剧", "TOKYO BAY SUMMER",
        "cinema_banner", "daily", ["exterior", "day", "season", "nature"], "中景",
        "明朗耀眼的16:9日式夏日动画电影主视觉海报，东京湾蔚蓝海面、洁白积雨云、耀眼日光与青春电影感手写标题。",
    ),
    "mix_b_krea_then_moss_00052_.png": (
        "moss1218_dawn_radio_ui", "破晓电台播放器", "FM 39.0 DAWN RADIO",
        "editorial_poster", "urban", ["interior", "night"], "中景",
        "极具氛围感的16:9暗调复古音乐电台界面插画，深炭黑播放器窗口嵌套黎明海港夜雨画作，配有歌单、波形与磁带标签排版。",
    ),
    "mix_b_krea_then_moss_00059_.png": (
        "moss1218_goodnight_universe", "永恒新生·宇宙晚安", "GOOD NIGHT UNIVERSE",
        "cinema_banner", "fantasy", ["exterior", "night"], "中景",
        "浪漫宏大的16:9日系科幻奇幻动漫海报，如关掉床头灯般熄灭整片星海的诗意意象，配定制银色立体艺术字与中文副标。",
    ),
}

# 英文原角色名脱敏正则
ORIG_CHAR_RE = re.compile(
    r"\b(Hatsune\s+Miku|Miku|Sparkle|Hanabi|Timeless\s+Nascence|Arknights:\s*Endfield|Honkai:\s*Star\s*Rail)\b",
    flags=re.I,
)


def _aspect_from_size(sz: list[int]) -> tuple[str, str]:
    w, h = sz[0], sz[1]
    if w > h * 1.15:
        return "landscape", "16:9"
    if h > w * 1.15:
        return "portrait", "2:3"
    return "square", "1:1"


def _make_thumb(src_png: str, mid: str) -> str:
    os.makedirs(THUMBS_DIR, exist_ok=True)
    out = os.path.join(THUMBS_DIR, f"{mid}.webp")
    im = Image.open(src_png).convert("RGB")
    w, h = im.size
    if w > THUMB_W:
        nh = max(1, int(round(h * THUMB_W / w)))
        im = im.resize((THUMB_W, nh), Image.LANCZOS)
    im.save(out, "WEBP", quality=84, method=4)
    return out


def _zh_box_caption(it: dict, idx: int, motif_zh: str, summary_zh: str, is_orig_zh: bool) -> str:
    label = it.get("label") or "object"
    raw_cap = (it.get("caption") or "").strip()
    if is_orig_zh:
        if label == "character":
            return "{character_full} " + raw_cap
        return raw_cap

    if label == "character":
        return f"【主体人物区】按「{motif_zh}」构图与姿态自然融入画面，保留该区域的镜头角度、景深与主光影。{{character_full}}"
    if label == "text":
        txt = (it.get("text") or "").strip()
        if idx == 0 or (txt and len(txt) <= 24 and "\n" in txt):
            return f"【主标题排版】醒目清晰地排印文字「{txt or motif_zh}」，与整体海报平面风格协调统一，不遮挡人物面部。"
        return f"【辅助文字排版】精致清晰的平面设计文字「{txt}」，遵循海报网格对齐，边缘锐利易读。"
    # object / background / graphic element
    y1, x1, y2, x2 = it.get("bbox") or [0, 0, 1, 1]
    area = (y2 - y1) * (x2 - x1)
    if area >= 0.55:
        return f"【主体环境与背景】{summary_zh}"
    if x1 >= 0.55:
        return f"【右侧视觉与平面装饰区】配合「{motif_zh}」主题的右侧视觉构图、几何图形或场景延展元素。"
    if x2 <= 0.45:
        return f"【左侧视觉与装饰元素】配合「{motif_zh}」主题的左侧前景道具、贴纸拼贴或环境景物细节。"
    if y2 <= 0.40:
        return f"【上方天穹与顶饰区】配合「{motif_zh}」主题的顶部穹顶、光束、花枝或天空氛围元素。"
    return f"【关键道具与细节元素】呼应「{motif_zh}」主题的精致前景道具、图形装饰或光影层次元素。"


def main():
    raw_list = json.load(open(SRC_JSON, encoding="utf-8"))
    seeds_out = []
    for item in raw_list:
        fn = os.path.basename(item["rel"])
        if fn not in CURATED_META:
            continue
        mid, zh_name, en_title, series, genre, tags, shot, summary_zh = CURATED_META[fn]
        aspect, ratio = _aspect_from_size(item["img_size"])
        is_orig_zh = bool(re.search(r"[\u4e00-\u9fff]", item.get("summary") or "")) and fn == "rgthree.compare._temp_pvzpa_00001_.png"

        _make_thumb(item["full"], mid)

        layout_items = []
        char_boxes = 0
        for idx, it in enumerate(item.get("items") or []):
            lbl = it.get("label") or "object"
            if lbl == "character":
                char_boxes += 1
            cap_zh = _zh_box_caption(it, idx, zh_name, summary_zh, is_orig_zh)
            entry = {
                "id": it.get("id") or f"box_{idx + 1}",
                "label": lbl,
                "role": "character" if lbl == "character" else ("text" if lbl == "text" else "object"),
                "bbox": it["bbox"],
                "caption": cap_zh,
            }
            if lbl == "text":
                entry["text"] = it.get("text") or ""
            layout_items.append(entry)

        # 兜底确保至少有一个 character 框可供换人换装
        if char_boxes == 0 and layout_items:
            layout_items[0]["label"] = "character"
            layout_items[0]["role"] = "character"
            layout_items[0]["caption"] = f"【主体人物区】{{character_full}} {layout_items[0]['caption']}"

        # 构建中文槽位，保证在「中文自然语言」和「MOSS画框JSON」两种模式下都高质量可用
        final_summary = item["summary"].strip() if is_orig_zh else summary_zh
        zh_slots = {
            "meta": [zh_name, "MOSS原生画框母题", "高清横屏海报" if aspect == "landscape" else "高清竖屏插画"],
            "style": final_summary,
            "composition": f"{ratio} {'横屏宽幅' if aspect == 'landscape' else '竖屏'}精心编排构图，保留原母题的视觉重心与空间层次。",
            "pose_action": "{char}以契合当前场景的生动姿态与神情立于画面视觉焦点处，眼神清澈传神。",
            "scene": final_summary,
            "lighting": "光影层次丰富高级，人物主光、轮廓光与背景环境色彩严密统一。",
            "default_character": "画面主体二次元少女角色，五官精致、轮廓清晰。",
            "default_outfit": "贴合本母题氛围与色彩体系的精致原创服饰，材质细节清晰自然。",
            "quality": "高水准剧场版动漫与平面视觉设计品质，细节锐利，无多余杂乱畸变。",
        }

        seeds_out.append({
            "id": mid,
            "source_url": f"1218母题/{item['rel']}",
            "grade": item.get("grade") or "",
            "base_model": "MOSS Image",
            "title": en_title,
            "zh": zh_name,
            "branch": "moss_scene",
            "aspect": aspect,
            "ratio": ratio,
            "shot": shot,
            "outfit_scope": "upper" if shot in ("特写", "近景") else "full",
            "series": series,
            "genre": genre,
            "tags": tags,
            "character": "",
            "zh_slots": zh_slots,
            "layout": {
                "canvas": item.get("canvas") or "single",
                "palette": item.get("palette") or [],
                "items": layout_items,
            },
            "raw": ORIG_CHAR_RE.sub("the character", item.get("summary") or ""),
        })

    out_obj = {
        "_meta": {
            "source": "1218母题\\1 去重入库（全部原生 MOSS JSON 布局图）",
            "count": len(seeds_out),
        },
        "seeds": seeds_out,
    }
    with open(OUT_EXTRA, "w", encoding="utf-8") as fh:
        json.dump(out_obj, fh, ensure_ascii=False, indent=1)
    print(f"Imported {len(seeds_out)} unique 1218 MOSS JSON motifs -> {OUT_EXTRA}")


if __name__ == "__main__":
    main()
