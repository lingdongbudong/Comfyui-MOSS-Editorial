# -*- coding: utf-8 -*-
"""生成 MOSS 专属服装扩展层 presets/anima/outfit_library.moss_ext.json：
1) 为现有 275 套服装中缺失季节标签的 195 套智能补齐精准四季标签（season_patch）；
2) 精准补强 45 套高辨识度、纯中文描述的新服装（战斗机能+15、主题扮演+15、泳装内衣+8、丝袜穿搭+7）。
不修改 Anima 或 K2 原库文件，完全独立存在于 Comfyui-MOSS-Editorial 内。"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import anima_bridge as B  # noqa: E402

OUT_FILE = os.path.join(HERE, "presets", "anima", "outfit_library.moss_ext.json")


def _infer_season(o: dict) -> str:
    if o.get("season") in ("spring", "summer", "autumn", "winter"):
        return o["season"]
    cat = o.get("cat") or ""
    zh = o.get("zh") or ""
    tags_s = " ".join(o.get("tags") or []).lower()
    blob = (zh + " " + tags_s).lower()

    if cat == "swim":
        return "summer"
    if any(k in blob for k in (
        "冬", "winter", "毛绒", "fur", "羽绒", "down jacket", "大衣", "overcoat", "coat",
        "围巾", "scarf", "毛衣", "sweater", "高领", "turtleneck", "斗篷", "cloak", "cape",
        "圣诞", "santa", "棉", "雪", "厚", "天鹅绒", "velvet", "皮草", "fluffy",
    )):
        return "winter"
    if any(k in blob for k in (
        "夏", "summer", "泳", "bikini", "swim", "浴衣", "yukata", "短袖", "short sleeves",
        "无袖", "sleeveless", "吊带", "camisole", "spaghetti", "抹胸", "tube top", "strapless",
        "热裤", "short shorts", "露脐", "crop top", "midriff", "体操", "gym", "背心", "tank top",
        "凉鞋", "sandals", "露背", "backless", "比基尼", "清凉", "薄纱", "丁字裤", "thong",
    )):
        return "summer"
    if any(k in blob for k in (
        "秋", "autumn", "风衣", "trench", "西装", "suit", "blazer", "开衫", "cardigan",
        "卫衣", "hoodie", "sweatshirt", "夹克", "jacket", "格纹", "plaid", "丝袜", "pantyhose",
        "tights", "stockings", "皮革", "leather", "乳胶", "latex", "女警", "军装", "military",
        "战术", "tactical", "机能", "cyber", "工装", "长袖", "long sleeves", "和服", "kimono",
    )):
        return "autumn"
    if cat in ("office", "hosiery", "combat"):
        return "autumn"
    if cat in ("nsfw_outfit", "home"):
        return "summer"
    return "spring"


NEW_OUTFITS = [
    # ========== 战斗机能（combat +15） ==========
    {"id": "moss_cb_cyber_neon", "zh": "赛博霓虹机能夹克", "cat": "combat", "season": "autumn", "level": 0,
     "tags": ["黑色发光霓虹滚边机能短夹克", "修身高领内搭", "多口袋战术工装短裤", "荧光机能绑带", "厚底赛博机能长靴"]},
    {"id": "moss_cb_white_plugsuit", "zh": "纯白未来紧身作战服", "cat": "combat", "season": "spring", "level": 1,
     "tags": ["纯白与冰青拼色紧身科幻作战服", "精致几何装甲走线", "半透明荧光肩部饰片", "贴身机能手套", "流线型科幻战靴"]},
    {"id": "moss_cb_valkyrie_armor", "zh": "圣殿女武神银白轻甲", "cat": "combat", "season": "autumn", "level": 0,
     "tags": ["银白色雕花胸甲与精致肩甲", "白色修身内衬战裙", "金色腰封与飘逸侧裙摆", "金属护臂手套", "银白高筒骑士战靴"]},
    {"id": "moss_cb_agent_trench", "zh": "都市特工战术风衣", "cat": "combat", "season": "autumn", "level": 0,
     "tags": ["深炭灰收腰长款战术风衣", "黑色修身高领内搭", "皮革肩背战术挂带", "露指黑色战术手套", "绑带皮质作战短靴"]},
    {"id": "moss_cb_crimson_guard", "zh": "绯红近卫礼仪轻甲", "cat": "combat", "season": "winter", "level": 0,
     "tags": ["绯红色金边单肩短披风", "黑金收腰立领礼仪轻甲", "不对称百褶战裙", "黑色过膝长筒袜", "金属扣饰高跟战靴"]},
    {"id": "moss_cb_wasteland_ranger", "zh": "废土游侠机能斗篷", "cat": "combat", "season": "autumn", "level": 0,
     "tags": ["沙色做旧不对称游侠短斗篷", "深棕皮质束腰护胸", "多层战术腰包与绑带", "做旧帆布工装长裤", "重型绑带行军靴"]},
    {"id": "moss_cb_mecha_exo", "zh": "机甲少女轻量外骨骼", "cat": "combat", "season": "summer", "level": 1,
     "tags": ["修身黑白拼色机能紧身衣", "轻量科幻装甲臂甲与腿甲", "背部悬浮推进翼饰件", "机械感关节护具", "科幻高跟机甲靴"]},
    {"id": "moss_cb_arctic_ops", "zh": "极地特勤毛领大衣", "cat": "combat", "season": "winter", "level": 0,
     "tags": ["雪白色蓬松毛领连帽战术大衣", "深灰加绒高领修身内搭", "多功能机能腰带", "保暖修身战术长裤", "白色防滑雪地作战靴"]},
    {"id": "moss_cb_shadow_assassin", "zh": "暗夜刺客兜帽夜行装", "cat": "combat", "season": "autumn", "level": 1,
     "tags": ["深黑色轻盈兜帽短披肩", "贴身暗纹皮革刺客短衣", "交叉绑带腰封与大腿暗器绑带", "修身暗黑长裤", "静音软底高筒皮靴"]},
    {"id": "moss_cb_astro_suit", "zh": "星际宇航轻型宇航服", "cat": "combat", "season": "winter", "level": 0,
     "tags": ["白金配色修身未来感轻型宇航服", "金属环形颈托", "精密胸前仪表装饰模块", "反光条纹机能裤", "白色科幻太空靴"]},
    {"id": "moss_cb_cyber_haori", "zh": "赛博和风改造羽织", "cat": "combat", "season": "spring", "level": 0,
     "tags": ["黑青渐变荧光电路纹宽袖羽织", "修身露肩和风束腰内搭", "不对称机械扣饰短裙", "单边机能腿环", "厚底和风木屐机能靴"]},
    {"id": "moss_cb_desert_merc", "zh": "荒漠佣兵露腰机能装", "cat": "combat", "season": "summer", "level": 1,
     "tags": ["卡其色超短款拉链战术夹克", "黑色运动露腰内搭背心", "战术皮革腰带与大腿包", "军绿修身工装短裤", "系带沙漠作战短靴"]},
    {"id": "moss_cb_royal_knight", "zh": "皇家骑士高领金边礼甲", "cat": "combat", "season": "winter", "level": 0,
     "tags": ["藏青与纯白金穗燕尾骑士礼服", "雕花金色轻质肩甲", "白色紧身骑士长裤", "精致白色礼仪手套", "深棕及膝马术长靴"]},
    {"id": "moss_cb_sniper_vest", "zh": "电磁狙击战术背心装", "cat": "combat", "season": "summer", "level": 0,
     "tags": ["暗灰轻量战术胸挂背心", "白色无袖修身速干上衣", "战术通信耳机与护目镜", "高腰战术短裙与大腿绑带", "机能系带短靴"]},
    {"id": "moss_cb_phantom_hunter", "zh": "幻影猎手不对称战裙", "cat": "combat", "season": "spring", "level": 0,
     "tags": ["深紫与墨黑不对称长摆披风", "银丝刺绣高领束腰短衣", "前短后长开叉轻盈战裙", "黑色露指长手套", "银扣细跟长靴"]},

    # ========== 主题扮演（cosplay +15） ==========
    {"id": "moss_cp_gothic_rose", "zh": "哥特玫瑰黑红洛丽塔", "cat": "cosplay", "season": "autumn", "level": 0,
     "tags": ["黑红丝绒蕾丝花边哥特洛丽塔连衣裙", "蓬松多层玫瑰刺绣蛋糕裙摆", "精致黑色蕾丝发箍", "系带黑色漆皮玛丽珍鞋", "黑色蕾丝边过膝袜"]},
    {"id": "moss_cp_star_witch", "zh": "星空魔女尖帽法袍", "cat": "cosplay", "season": "autumn", "level": 0,
     "tags": ["深靛蓝金星刺绣宽檐尖顶魔女帽", "露肩星空渐变轻纱法袍", "金色星月链条腰饰", "宽大渐变雪纺魔法袖", "系带复古皮质短靴"]},
    {"id": "moss_cp_idol_stage", "zh": "偶像舞台闪耀打歌服", "cat": "cosplay", "season": "summer", "level": 0,
     "tags": ["粉白星闪亮片露肩偶像打歌短衣", "层叠荷叶边格纹蓬蓬舞台裙", "精致蝴蝶结颈环与腕饰", "不对称珍珠腿链", "白色厚底闪钻舞台短靴"]},
    {"id": "moss_cp_forest_elf", "zh": "森林精灵轻纱绿金礼装", "cat": "cosplay", "season": "spring", "level": 0,
     "tags": ["薄荷绿与象牙白交织轻纱长礼服", "金色藤蔓枝叶刺绣束腰", "飘逸半透明精灵宽袖", "精致叶脉额饰", "金色细带精灵凉鞋"]},
    {"id": "moss_cp_steampunk", "zh": "蒸汽朋克齿轮束腰裙", "cat": "cosplay", "season": "autumn", "level": 0,
     "tags": ["复古棕色皮革黄铜齿轮束腰胸衣", "象牙白荷叶边泡泡袖衬衫", "不对称抽绳层叠复古长裙", "黄铜护目镜小礼帽", "系带复古棕色长靴"]},
    {"id": "moss_cp_cleric_white", "zh": "圣堂神官白金绣纹长袍", "cat": "cosplay", "season": "spring", "level": 0,
     "tags": ["纯白金线刺绣高领神官修身长袍", "半透明圣洁薄纱头纱", "金色纹章胸针与垂坠流苏", "修身白色长手套", "纯白简约礼仪鞋"]},
    {"id": "moss_cp_vampire_noble", "zh": "暗夜血族丝绒礼服", "cat": "cosplay", "season": "winter", "level": 0,
     "tags": ["酒红色立领天鹅绒高开叉贵族长裙", "黑色蕾丝拖地披风", "红宝石十字架颈链", "黑色透视蕾丝长手套", "酒红漆皮细高跟鞋"]},
    {"id": "moss_cp_sweet_lolita", "zh": "草莓奶油粉白洛丽塔", "cat": "cosplay", "season": "spring", "level": 0,
     "tags": ["嫩粉色奶油白蕾丝花边甜美洛丽塔裙", "胸前大蝴蝶结与草莓刺绣", "泡泡袖白色雪纺内搭", "蕾丝花边纯白过膝袜", "粉色圆头蝴蝶结小皮鞋"]},
    {"id": "moss_cp_opera_diva", "zh": "皇家歌姬羽毛礼帽裙", "cat": "cosplay", "season": "winter", "level": 0,
     "tags": ["深蓝与香槟金缎面拖尾歌剧礼服", "精致羽毛珍珠复古斜戴小礼帽", "毛绒白色短款披肩", "过肘缎面长手套", "香槟金细跟礼服鞋"]},
    {"id": "moss_cp_xianxia_ink", "zh": "古风仙侠水墨广袖纱裙", "cat": "cosplay", "season": "spring", "level": 0,
     "tags": ["青白水墨晕染多层轻盈广袖仙侠长裙", "飘逸半透明素白披帛飘带", "玉佩流苏绣花束腰", "精致发簪步摇", "素雅绣花布履"]},
    {"id": "moss_cp_dragon_tamer", "zh": "奇幻驯龙师毛领旅行装", "cat": "cosplay", "season": "winter", "level": 0,
     "tags": ["深红与暗褐毛绒领短款皮质战衣", "金属鳞纹护肩与皮质束腰", "开叉旅行短裙配修身皮裤", "皮革露指护腕手套", "复古扣带长筒冒险靴"]},
    {"id": "moss_cp_detective", "zh": "复古女侦探格纹斗篷", "cat": "cosplay", "season": "autumn", "level": 0,
     "tags": ["英伦驼色格纹双排扣短款侦探斗篷", "白色翻领系带衬衫", "深棕高腰百褶半身裙", "复古格纹贝雷帽", "焦糖色牛津小皮鞋配中筒袜"]},
    {"id": "moss_cp_ice_queen", "zh": "冰雪女王晶莹拖尾纱裙", "cat": "cosplay", "season": "winter", "level": 0,
     "tags": ["冰蓝与银白雪花暗纹抹胸拖尾礼服", "晶莹半透明冰晶披纱", "精致银白水晶皇冠", "冰蓝色透纱长手套", "银白水晶细高跟鞋"]},
    {"id": "moss_cp_cafe_waitress", "zh": "甜心咖啡厅荷叶边侍应裙", "cat": "cosplay", "season": "summer", "level": 0,
     "tags": ["奶油黄与纯白荷叶边短袖侍应连衣裙", "小巧蕾丝蝴蝶结围裙", "领口系带丝带蝴蝶结", "纯白蕾丝花边短袜", "焦糖色圆头小皮鞋"]},
    {"id": "moss_cp_cyber_diva", "zh": "赛博歌姬全息舞台装", "cat": "cosplay", "season": "summer", "level": 1,
     "tags": ["虹彩全息半透明短款舞台外套", "银白亮面修身露腰舞台内搭", "不对称激光光泽百褶短裙", "发光耳机配饰", "银色厚底未来感长靴"]},

    # ========== 泳装内衣（swim +8） ==========
    {"id": "moss_sw_frill_floral", "zh": "碎花荷叶边度假比基尼", "cat": "swim", "season": "summer", "level": 1,
     "tags": ["淡粉色小碎花双层荷叶边比基尼上装", "侧系带荷叶边比基尼下装", "清凉草编太阳帽", "纤细脚链", "夏日清新度假风"]},
    {"id": "moss_sw_chiffon_pareo", "zh": "薄纱长披巾海滩泳装", "cat": "swim", "season": "summer", "level": 1,
     "tags": ["纯白色挂脖简约比基尼", "半透明飘逸白色雪纺长款海滩披巾", "贝壳串珠项链", "系带平底沙滩凉鞋"]},
    {"id": "moss_sw_white_lace_onepiece", "zh": "纯白蕾丝绑带连体泳衣", "cat": "swim", "season": "summer", "level": 2,
     "tags": ["纯白色精致蕾丝花边高叉连体泳衣", "胸前交叉细绑带设计", "露背蝴蝶结系带", "轻盈清透海滨光感"]},
    {"id": "moss_sw_sailor_swim", "zh": "蓝白水手领清新泳衣", "cat": "swim", "season": "summer", "level": 1,
     "tags": ["藏青与纯白水手翻领分体泳装", "胸前小巧红色领结", "高腰百褶泳裙下装", "清新夏日海洋风"]},
    {"id": "moss_sw_black_gold_ring", "zh": "黑金圆环质感比基尼", "cat": "swim", "season": "summer", "level": 2,
     "tags": ["高级哑光黑色金属圆环扣挂脖比基尼", "高腰细带黑色泳裤", "金色细链腰饰", "精致墨镜"]},
    {"id": "moss_sw_mint_offshoulder", "zh": "薄荷绿露肩荷叶泳装", "cat": "swim", "season": "summer", "level": 1,
     "tags": ["薄荷绿一字肩荷叶边分体泳衣", "褶皱高腰泳裤", "淡绿半透明发带", "清新泳池度假风"]},
    {"id": "moss_sw_rashguard_sport", "zh": "活力冲浪防晒分体泳衣", "cat": "swim", "season": "summer", "level": 0,
     "tags": ["白蓝拼色修身短袖拉链防晒冲浪上衣", "高腰修身运动泳裤", "阳光活力海滨运动风"]},
    {"id": "moss_sw_satin_lingerie", "zh": "香槟丝缎蕾丝轻奢套装", "cat": "swim", "season": "spring", "level": 2,
     "tags": ["香槟色丝绸光泽精致蕾丝滚边吊带内搭", "配套丝缎花边短裤", "半透明轻盈短款丝绸外袍"]},

    # ========== 丝袜穿搭（hosiery +7） ==========
    {"id": "moss_hs_cardigan_sheer_black", "zh": "针织开衫 · 透肉黑丝短裙", "cat": "hosiery", "season": "autumn", "level": 0,
     "tags": ["浅灰色宽松柔软针织开衫", "纯白修身内搭上衣", "深灰高腰百褶短裙", "细腻透肉黑色连裤丝袜", "黑色乐福小皮鞋"]},
    {"id": "moss_hs_cream_coat_white_otk", "zh": "奶油大衣 · 纯白过膝袜", "cat": "hosiery", "season": "winter", "level": 0,
     "tags": ["奶油白毛呢收腰中长款大衣", "浅咖格纹短裙", "纯白色细腻天鹅绒过膝长筒袜", "米白色温柔围巾", "浅棕短靴"]},
    {"id": "moss_hs_plaid_burgundy_tights", "zh": "复古格纹 · 酒红丝绒连裤袜", "cat": "hosiery", "season": "autumn", "level": 0,
     "tags": ["英伦棕色格纹短款西装外套", "米白蝴蝶结领衬衫", "配套格纹高腰A字裙", "酒红色细腻丝绒连裤袜", "复古深棕玛丽珍高跟鞋"]},
    {"id": "moss_hs_school_garter_black", "zh": "学院白衬 · 蕾丝腿环黑丝", "cat": "hosiery", "season": "spring", "level": 1,
     "tags": ["修身微透白色学院风长袖衬衫", "藏青色百褶迷你裙", "精致蕾丝腿环配过膝黑色丝袜", "黑色学院风皮鞋"]},
    {"id": "moss_hs_trench_glossy_nude", "zh": "焦糖风衣 · 微光裸肤丝袜", "cat": "hosiery", "season": "autumn", "level": 0,
     "tags": ["焦糖色系带收腰经典长风衣", "黑色修身针织连衣短裙", "细腻微光泽裸肤色连裤丝袜", "尖头黑色皮质短靴"]},
    {"id": "moss_hs_gothic_fishnet_otk", "zh": "暗黑绒裙 · 绑带渔网过膝袜", "cat": "hosiery", "season": "spring", "level": 1,
     "tags": ["黑色天鹅绒荷叶领修身短裙", "银色十字架颈链", "交叉丝带装饰细密黑色渔网过膝袜", "厚底系带暗黑玛丽珍鞋"]},
    {"id": "moss_hs_sweater_grey_knit", "zh": "米白毛衣裙 · 灰针织长袜", "cat": "hosiery", "season": "winter", "level": 0,
     "tags": ["温柔米白色宽松麻花针织毛衣连衣裙", "浅灰色罗纹针织过膝长筒袜", "软萌贝雷帽", "焦糖色麂皮短靴"]},
]


def main():
    # 读取基础库（不含本扩展），为其中缺失 season 的条目计算精准 season_patch
    base = B._load("outfit_library.json") or {}
    base_outfits = base.get("outfits") or []
    season_patch = {}
    for o in base_outfits:
        oid = o.get("id")
        if oid and not o.get("season"):
            season_patch[oid] = _infer_season(o)

    payload = {
        "_meta": {
            "note": "Comfyui-MOSS-Editorial 专属服装精准补强与四季标签补齐扩展层（不修改 Anima / K2 原库）",
            "added_count": len(NEW_OUTFITS),
            "season_patched_count": len(season_patch),
        },
        "season_patch": season_patch,
        "outfits": NEW_OUTFITS,
    }
    os.makedirs(os.path.dirname(OUT_FILE), exist_ok=True)
    with open(OUT_FILE, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)
    print(f"已生成 {OUT_FILE}")
    print(f"  - 现有服装季节补全: {len(season_patch)} 套")
    print(f"  - 精准补强新服装: {len(NEW_OUTFITS)} 套")


if __name__ == "__main__":
    main()
