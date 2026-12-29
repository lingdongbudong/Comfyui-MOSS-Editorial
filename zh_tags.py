# -*- coding: utf-8 -*-
"""英文服装/外貌标签 → 自然中文映射模块（全量增强版）。

用于将 Anima-Wardrobe 角色特征、角色官方服装与 275 套服装库英文 tag 转为流畅中文，
供 MOSS-Image（Qwen3.5-9B）中文提示词、画框布局与面板预览使用。
"""
from __future__ import annotations

import re

# 颜色 / 材质 / 剪裁修饰前缀
COLOR_PREFIX = {
    "black": "黑色", "white": "白色", "red": "红色", "crimson": "绯红色",
    "scarlet": "猩红色", "burgundy": "酒红色", "wine": "酒红色", "maroon": "栗红色",
    "pink": "粉色", "pastel pink": "淡粉色", "light pink": "浅粉色", "hot pink": "亮粉色",
    "rose": "玫瑰粉", "magenta": "洋红色",
    "blue": "蓝色", "dark blue": "深蓝色", "light blue": "浅蓝色", "pale blue": "淡蓝色",
    "navy": "藏青色", "navy blue": "藏青色", "royal blue": "皇家蓝", "cobalt": "钴蓝色",
    "sky blue": "天蓝色", "aqua": "水青色", "cyan": "青色", "turquoise": "青绿色", "teal": "青黛色",
    "green": "绿色", "dark green": "深绿色", "light green": "浅绿色", "mint": "薄荷绿",
    "emerald": "祖母绿", "olive": "橄榄绿",
    "yellow": "黄色", "pale yellow": "淡黄色", "gold": "金色", "golden": "金色",
    "blonde": "金色", "amber": "琥珀色", "orange": "橙色", "coral": "珊瑚色",
    "purple": "紫色", "dark purple": "深紫色", "deep purple": "深紫色", "light purple": "浅紫色",
    "lavender": "薰衣草紫", "violet": "紫罗兰色", "lilac": "丁香紫",
    "deep": "深", "bright": "明亮", "vivid": "鲜亮", "luminous": "清透", "clear": "清澈",
    "soft": "柔和", "rich": "浓郁", "pale": "浅淡", "warm": "温暖", "cool": "清冷",
    "elegant": "典雅", "refined": "精致", "pale-blue": "浅蓝色", "pale-aqua": "浅水青色",
    "deep blue": "深蓝色", "deep red": "深红色", "deep green": "深绿色",
    "heterochromatic": "异色", "extremely": "极", "extremely long": "极长",
    "shoulder-length": "齐肩", "waist-length": "及腰", "straight": "直顺", "wavy": "波浪", "curly": "卷曲",
    "brown": "棕色", "dark brown": "深棕色", "light brown": "浅棕色", "chestnut": "栗色",
    "beige": "米色", "cream": "奶油白", "ivory": "象牙白", "khaki": "卡其色", "tan": "浅驼色",
    "grey": "灰色", "gray": "灰色", "dark grey": "深灰色", "light grey": "浅灰色",
    "silver": "银色", "platinum": "铂银色", "charcoal": "炭灰色",
    "multicolored": "多色", "gradient": "渐变色", "two-tone": "双拼色", "rainbow": "彩虹色",
    "striped": "条纹", "vertical-striped": "竖条纹", "horizontal-striped": "横条纹",
    "plaid": "格纹", "tartan": "苏格兰格纹", "checkered": "棋盘格", "argyle": "菱格纹",
    "floral": "碎花", "polka dot": "波点", "star-patterned": "星纹", "heart-patterned": "爱心纹",
    "transparent": "透明", "translucent": "半透明", "sheer": "薄纱半透", "see-through": "透视薄纱",
    "glossy": "亮面", "shiny": "光泽", "glittery": "闪粉", "shimmering": "微光闪烁",
    "sparkling": "星闪", "metallic": "金属质感", "iridescent": "虹彩珠光",
    "lace": "蕾丝", "lace-trimmed": "蕾丝花边", "frilled": "荷叶边", "ruffled": "褶边",
    "ribbon-trimmed": "丝带滚边", "gold-trimmed": "金丝滚边", "fur-trimmed": "毛绒滚边",
    "pleated": "百褶", "knitted": "针织", "knit": "针织", "crochet": "钩针编织",
    "denim": "牛仔", "leather": "皮质", "latex": "乳胶", "vinyl": "漆皮",
    "silk": "丝绸", "satin": "缎面", "velvet": "天鹅绒", "chiffon": "雪纺",
    "cotton": "棉质", "wool": "羊毛", "fur": "毛绒", "mesh": "网纱", "fishnet": "渔网",
    "embroidered": "刺绣", "armored": "轻甲", "plated": "板甲", "mechanical": "机械风",
    "sleeveless": "无袖", "short-sleeved": "短袖", "long-sleeved": "长袖",
    "off-shoulder": "露肩", "off shoulder": "露肩", "strapless": "抹胸", "backless": "露背",
    "cropped": "短款", "oversized": "宽松", "fitted": "修身", "tight": "紧身", "loose": "宽松",
    "high-waisted": "高腰", "high-waist": "高腰", "low-waisted": "低腰", "low-waist": "低腰",
    "mini": "超短", "long": "长款", "short": "短款", "tall": "高筒",
    "very long": "超长", "absurdly long": "及地超长", "medium": "中长",
    "asymmetric": "不对称", "asymmetrical": "不对称", "mismatched": "鸳鸯不对称",
    "single": "单边", "double": "双层", "layered": "层叠", "tiered": "蛋糕层叠",
    "open": "敞开式", "buttoned": "扣扣式", "zipped": "拉链式", "belted": "系腰带",
    "turtleneck": "高领", "high-collar": "高领", "collared": "翻领", "hooded": "连帽",
    "halter": "挂脖", "criss-cross": "交叉绑带", "side-tie": "侧系带", "front-tie": "前系带",
    "torn": "破损风", "ripped": "破洞", "wet": "微湿", "puffy": "蓬松", "flowing": "飘逸",
    "detached": "分离式", "partially fingerless": "半露指", "fingerless": "露指",
    "elbow-length": "过肘", "thigh-high": "过膝", "knee-high": "及膝", "ankle-length": "及踝",
    "closed": "包头", "pointed": "尖头", "platform": "厚底", "stiletto": "细高跟",
    "traditional": "传统", "nontraditional": "改良", "modern": "现代风", "vintage": "复古",
    "gothic": "哥特风", "royal": "皇室风", "military": "军装风", "ceremonial": "礼仪",
    "summer": "夏日", "winter": "冬日", "autumn": "秋日", "spring": "春日", "casual": "休闲",
    "japanese": "日式", "chinese": "中式", "western": "西式",
}

# 完整词组直译字典
EXACT_MAP = {
    # 发型与外貌
    "hair": "头发", "eyes": "眼眸", "eye": "眼眸",
    "long hair": "长发", "very long hair": "超长发", "absurdly long hair": "及地长发",
    "medium hair": "中长发", "short hair": "短发", "bob cut": "波波头短发",
    "hime cut": "姬发式", "twintails": "双马尾", "twin tails": "双马尾", "low twintails": "低双马尾",
    "twin braids": "双麻花辫", "single braid": "单麻花辫", "braid": "麻花辫",
    "ponytail": "高马尾", "side ponytail": "侧马尾", "low ponytail": "低马尾",
    "hair bun": "丸子头", "double bun": "双丸子头", "hair up": "盘发",
    "tips": "发梢", "hair tips": "发梢", "rear sections": "后发缕",
    "bangs": "刘海", "blunt bangs": "齐刘海", "sidelocks": "鬓角长发",
    "ahoge": "呆毛", "drill hair": "螺旋卷发", "wavy hair": "波浪卷发",
    "curly hair": "卷发", "straight hair": "直发", "messy hair": "微乱碎发",
    "heterochromia": "异色瞳", "heterochromatic eyes": "异色瞳", "glowing eyes": "微光眼眸", "slit pupils": "竖瞳",
    "butterfly-shaped pupils": "蝶形瞳孔", "pointy ears": "尖耳", "elf ears": "精灵耳",
    "animal ears": "兽耳", "cat ears": "猫耳", "fox ears": "狐耳", "rabbit ears": "兔耳",
    "bunny ears": "兔耳", "wolf ears": "狼耳", "dog ears": "犬耳",
    "horns": "双角", "demon horns": "恶魔双角", "dragon horns": "龙角", "halo": "光环",
    "wings": "羽翼", "angel wings": "天使羽翼", "demon wings": "恶魔翼", "tail": "尾巴",
    "fox tail": "狐尾", "cat tail": "猫尾", "mechanical arms": "机械义臂",
    "glasses": "眼镜", "sunglasses": "墨镜", "eyepatch": "眼罩", "mole under eye": "泪痣",
    "facial mark": "面部花纹", "bare shoulders": "露肩", "bare legs": "露腿",
    "bare back": "露背", "bare arms": "露臂", "cleavage": "低胸剪裁", "midriff": "露腰",
    # 套装与制服
    "school uniform": "校园制服", "sailor uniform": "水手服", "serafuku": "日式水手服",
    "sailor dress": "水手风连衣裙", "sailor senshi uniform": "美少女战士风制服",
    "maid": "女仆装", "maid headdress": "女仆发箍", "maid apron": "女仆围裙",
    "kimono": "和服", "yukata": "浴衣", "haori": "羽织", "hakama": "袴裙",
    "hakama skirt": "袴风百褶裙", "japanese clothes": "日式和风服饰",
    "china dress": "旗袍", "cheongsam": "旗袍", "qipao": "旗袍",
    "hanfu": "汉服", "chinese clothes": "中式古风服饰",
    "miko": "巫女服", "nontraditional miko": "改良巫女服", "nun": "修女服",
    "witch hat": "魔女帽", "military uniform": "军装制服", "business suit": "职业西装",
    "office lady": "职场OL套装", "formal": "正装礼服", "wedding dress": "婚纱礼服",
    "evening gown": "晚礼服", "ball gown": "蓬松礼服裙", "gown": "长礼服",
    "gothic lolita": "哥特洛丽塔装", "lolita fashion": "洛丽塔洋装",
    "swimsuit": "泳装", "one-piece swimsuit": "连体泳衣", "bikini": "比基尼",
    "micro bikini": "迷你比基尼", "string bikini": "细带比基尼", "bikini top": "比基尼上装",
    "bikini bottom": "比基尼下装", "side-tie bikini": "侧系带比基尼", "side-tie bikini bottom": "侧系带比基尼下装",
    "front-tie bikini top": "前系带比基尼上装", "o-ring bikini": "圆环扣比基尼",
    "highleg swimsuit": "高叉连体泳衣", "school swimsuit": "校园死库水泳衣",
    "competition swimsuit": "竞速连体泳衣", "slingshot swimsuit": "高叉挂脖泳衣",
    "swimwear": "泳装", "sarong": "沙滩裹裙", "pareo": "海滩披巾",
    "navel": "露脐", "beach": "海滩度假风", "poolside": "泳池边风格",
    "bodysuit": "紧身连体衣", "leotard": "紧身衣", "plugsuit": "作战紧身服",
    "gym uniform": "体操服", "tracksuit": "运动套装", "pajamas": "睡衣",
    "nurse": "护士服", "nurse cap": "护士帽", "idol clothes": "偶像演出服",
    "armor": "轻甲", "shoulder armor": "肩甲", "armored dress": "轻甲战裙",
    "winter outfit": "冬日穿搭", "autumn outfit": "秋日穿搭", "summer outfit": "夏日穿搭",
    "outfit": "套装", "clothes": "服饰", "attire": "装束",
    # 上装
    "shirt": "衬衫", "dress shirt": "正装衬衫", "blouse": "雪纺衬衫", "t-shirt": "T恤",
    "polo shirt": "Polo衫", "sweater": "毛衣", "knit sweater": "针织毛衣",
    "turtleneck sweater": "高领毛衣", "cardigan": "针织开衫", "vest": "马甲背心",
    "sweater vest": "针织马甲", "hoodie": "连帽卫衣", "sweatshirt": "卫衣",
    "hood": "兜帽", "hood down": "自然垂落的兜帽", "hood up": "戴起的兜帽", "animal hood": "兽耳兜帽",
    "jacket": "夹克外套", "blazer": "西装外套", "suit jacket": "西装外套",
    "coat": "大衣", "lab coat": "白色实验大褂", "trench coat": "风衣", "overcoat": "长款大衣",
    "raincoat": "雨衣", "cape": "披风", "capelet": "短披肩", "cloak": "斗篷",
    "shawl": "披肩", "poncho": "斗篷披肩", "bolero": "短款小外套", "crop top": "露脐短上衣",
    "top": "上衣", "tank top": "背心", "camisole": "吊带背心", "tube top": "抹胸上衣",
    "halterneck": "挂脖上衣", "corset": "束腰马甲", "bustier": "紧身胸衣",
    "detached sleeves": "分离式袖套", "wide sleeves": "宽袖", "puffy sleeves": "泡泡袖",
    "juliet sleeves": "羊腿袖", "sleeves past wrists": "长过手腕的萌袖", "sleeves": "衣袖",
    "sailor collar": "水手领", "frilled collar": "荷叶边衣领", "high collar": "高领",
    "detached collar": "分离式假领", "collar": "衣领",
    "sleeveless": "无袖设计", "strapless": "抹胸设计", "backless": "露背设计",
    "off shoulder": "露肩设计", "off-shoulder": "露肩设计",
    # 连衣裙与下装
    "dress": "连衣裙", "sundress": "夏日连衣裙", "summer dress": "夏日连衣裙",
    "halter dress": "挂脖连衣裙", "sleeveless dress": "无袖连衣裙", "cocktail dress": "小礼服裙",
    "layered dress": "层叠连衣裙", "pinafore dress": "背带裙", "apron": "围裙", "waist apron": "半身腰围裙",
    "skirt": "半身裙", "pleated skirt": "百褶裙", "miniskirt": "短裙", "long skirt": "长裙",
    "pencil skirt": "包臀裙", "plaid skirt": "格纹裙", "high-waist skirt": "高腰裙",
    "suspender skirt": "背带裙", "layered skirt": "蛋糕层叠裙", "petticoat": "衬裙",
    "high slit": "高开衩裙摆", "side slit": "侧开衩设计", "slit": "开衩剪裁",
    "shorts": "短裤", "denim shorts": "牛仔短裤", "hotpants": "热裤", "high-waist shorts": "高腰短裤",
    "pants": "长裤", "trousers": "西裤", "jeans": "牛仔裤", "leggings": "打底裤",
    "bike shorts": "骑行短裤", "culottes": "裙裤", "suspenders": "背带",
    "panties": "底裤", "pasties": "胸贴", "lingerie": "蕾丝内衣",
    # 鞋袜与手部
    "thighhighs": "过膝长筒袜", "thigh-highs": "过膝长筒袜", "single thighhigh": "单边过膝袜",
    "stockings": "长筒丝袜", "pantyhose": "连裤丝袜", "tights": "打底连裤袜", "fishnets": "渔网袜",
    "kneehighs": "及膝袜", "socks": "短袜", "ankle socks": "船袜", "loose socks": "泡泡袜",
    "garter straps": "吊袜带", "garter belt": "吊袜带腰封", "thigh strap": "大腿腿环绑带",
    "leg warmers": "堆堆袜套", "anklet": "脚链",
    "boots": "靴子", "high heel boots": "高跟长靴", "knee boots": "及膝长靴",
    "thigh boots": "过膝长靴", "ankle boots": "短靴", "combat boots": "马丁靴",
    "shoes": "鞋子", "high heels": "高跟鞋", "stiletto heels": "细高跟鞋", "closed heels": "包头高跟鞋",
    "heels": "高跟鞋", "pumps": "浅口高跟鞋", "mary janes": "玛丽珍鞋",
    "loafers": "乐福鞋", "sneakers": "运动鞋", "sandals": "凉鞋", "slippers": "拖鞋",
    "barefoot": "赤足",
    "gloves": "手套", "fingerless gloves": "露指手套", "partially fingerless gloves": "半露指手套",
    "elbow gloves": "过肘长手套", "asymmetrical gloves": "不对称手套",
    "arm warmers": "臂套", "wrist cuffs": "腕饰袖口", "cuffs": "袖口装饰",
    "bracelet": "手链", "bangle": "手镯", "ring": "戒指",
    # 配饰与装饰
    "jewelry": "精致首饰", "chest jewel": "胸前宝石饰品", "gem": "宝石饰品", "jewel": "宝石装饰",
    "necktie": "领带", "bowtie": "领结", "bow": "蝴蝶结", "ribbon": "丝带",
    "neck ribbon": "领口丝带", "tress ribbon": "发丝缎带", "ear bow": "耳侧蝴蝶结", "ear ribbon": "耳侧丝带",
    "hat bow": "帽檐蝴蝶结", "hat flower": "帽饰花朵", "hat ribbon": "帽带丝带",
    "hair ribbon": "发带蝴蝶结", "hair bow": "发饰蝴蝶结", "hair ornament": "发饰",
    "x hair ornament": "X形发饰", "star hair ornament": "星形发饰", "heart hair ornament": "爱心发饰",
    "butterfly hair ornament": "蝴蝶发饰", "leaf hair ornament": "树叶发饰", "feather hair ornament": "羽毛发饰",
    "flower hair ornament": "花朵发饰", "food-themed hair ornament": "趣味甜点发饰",
    "hairpin": "发卡", "hairclip": "发夹", "hairband": "发箍", "headband": "头带",
    "tiara": "皇冠发饰", "crown": "小皇冠", "veil": "头纱", "mob cap": "蕾丝花边软帽",
    "hat": "帽子", "beret": "贝雷帽", "top hat": "礼帽", "mini top hat": "迷你礼帽",
    "military hat": "军帽", "sailor hat": "水手帽", "sun hat": "遮阳草帽", "straw hat": "草帽",
    "cap": "鸭舌帽", "baseball cap": "棒球帽", "peaked cap": "大檐帽",
    "headset": "头戴耳机", "headphones": "耳机", "fox mask": "狐狸面具", "mask": "面具",
    "mask on head": "侧戴于头部的面具", "mouth mask": "口罩",
    "scarf": "围巾", "choker": "颈圈项圈", "necklace": "项链", "pendant": "吊坠项链",
    "earrings": "耳环", "single earring": "单边耳环", "hoop earrings": "圆环耳环",
    "heart earrings": "爱心耳环", "star earrings": "星形耳环", "ear cuff": "耳骨夹",
    "brooch": "胸针", "belt": "腰带", "sash": "腰带绸带", "obi": "和服宽腰带",
    "waist bow": "腰后蝴蝶结", "shoulder bag": "单肩包", "handbag": "手提包",
    "backpack": "双肩包", "schoolbag": "书包", "umbrella": "雨伞", "parasol": "阳伞",
    "sword": "佩剑", "katana": "武士刀", "staff": "法杖",
    "frills": "荷叶边装饰", "center frills": "胸前荷叶边", "lace": "蕾丝花边",
    "lace trim": "蕾丝滚边", "ribbon trim": "丝带滚边", "gold trim": "金丝滚边", "trim": "滚边装饰",
    "gold embroidery": "金色刺绣", "embroidery": "精致刺绣", "floral print": "碎花印花",
    "print": "印花图案", "star-shaped sequins": "星形亮片", "sequins": "亮片装饰",
    "shimmering fabric": "微光面料", "fabric": "布料", "lining": "内衬",
    "epaulettes": "肩章", "buttons": "纽扣", "zipper": "拉链",
    "latex": "亮面乳胶材质", "shiny": "高光泽质感", "glossy": "亮面质感", "tight": "紧身剪裁",
}

# 后缀模式自动兜底（覆盖所有未单独列出的组合词）
SUFFIX_MAP = [
    (" high school uniform", "高中校园制服"),
    (" school uniform", "校园制服"),
    (" hair ornament", "发饰"),
    (" hairband", "发箍"),
    (" earrings", "耳环"),
    (" earring", "耳环"),
    (" embroidery", "刺绣"),
    (" print", "印花"),
    (" trim", "滚边"),
    (" lining", "内衬"),
    (" sleeves", "衣袖"),
    (" collar", "衣领"),
    (" strap", "绑带"),
    (" straps", "绑带"),
    (" ribbon", "丝带"),
    (" bow", "蝴蝶结"),
    (" dress", "连衣裙"),
    (" skirt", "半身裙"),
    (" shorts", "短裤"),
    (" pants", "长裤"),
    (" blouse", "衬衫"),
    (" shirt", "衬衫"),
    (" jacket", "夹克外套"),
    (" coat", "大衣"),
    (" sweater", "毛衣"),
    (" cardigan", "针织开衫"),
    (" bodysuit", "紧身连体衣"),
    (" swimsuit", "泳装"),
    (" kimono", "和服"),
    (" qipao", "旗袍"),
    (" gloves", "手套"),
    (" thighhighs", "过膝长筒袜"),
    (" stockings", "长筒丝袜"),
    (" pantyhose", "连裤丝袜"),
    (" socks", "短袜"),
    (" boots", "靴子"),
    (" heels", "高跟鞋"),
    (" shoes", "鞋子"),
    (" hat", "帽子"),
    (" cap", "帽"),
    (" hood", "兜帽"),
    (" twin tails", "双马尾"),
    (" twintails", "双马尾"),
    (" tips", "发梢"),
    (" rear sections", "后发缕"),
    (" hair", "头发"),
    (" eyes", "眼眸"),
]

_PREFIX_KEYS = sorted(COLOR_PREFIX.keys(), key=len, reverse=True)


def _strip_prefixes(norm: str) -> tuple[str, str]:
    prefixes: list[str] = []
    rest = norm
    for _ in range(4):
        if rest in EXACT_MAP:
            return "".join(prefixes), rest
        matched = False
        for pk in _PREFIX_KEYS:
            if rest.startswith(pk + " "):
                prefixes.append(COLOR_PREFIX[pk])
                rest = rest[len(pk) + 1:].strip()
                matched = True
                break
        if not matched:
            break
    return "".join(prefixes), rest


def translate_tag(tag: str) -> str:
    """将单条英文服装/外貌 tag 映射为自然中文。"""
    raw = (tag or "").strip()
    if not raw:
        return ""
    if re.search(r"[\u4e00-\u9fff]", raw):
        return raw

    norm = re.sub(r"[_\s]+", " ", raw).strip().lower()
    # 去掉末尾修饰词 underneath -> 内搭
    under = False
    if norm.endswith(" underneath"):
        under = True
        norm = norm[:-11].strip()

    if norm in EXACT_MAP:
        res = EXACT_MAP[norm]
        return f"内搭{res}" if under else res

    # 处理 "X with Y" 句式（如 "white short qipao with gold trim"）
    if " with " in norm:
        a, b = norm.split(" with ", 1)
        ta = translate_tag(a)
        tb = translate_tag(b)
        res = f"带{tb}的{ta}"
        return f"内搭{res}" if under else res

    # 剥离颜色/材质/剪裁修饰前缀
    pref_zh, rest = _strip_prefixes(norm)
    if rest in EXACT_MAP:
        res = pref_zh + EXACT_MAP[rest]
        if rest in ("hair", "long hair", "short hair", "medium hair", "twin tails", "twintails"):
            res = res.replace("长款", "长").replace("短款", "短")
        return f"内搭{res}" if under else res

    # 后缀模式匹配
    for suf, suf_zh in SUFFIX_MAP:
        if rest.endswith(suf):
            head = rest[:-len(suf)].strip()
            # 校园制服前缀若是生僻学校名，直接输出清爽中文「校园制服」避免乱拼英文校名
            if "school uniform" in suf:
                res = pref_zh + suf_zh
                return f"内搭{res}" if under else res
            head_zh = translate_tag(head) if head else ""
            # 若 head 没翻出中文且太长，省略英文前缀保持全中文
            if head_zh and not re.search(r"[\u4e00-\u9fff]", head_zh):
                head_zh = ""
            res = pref_zh + head_zh + suf_zh
            return f"内搭{res}" if under else res

    if pref_zh:
        res = pref_zh + rest
        return f"内搭{res}" if under else res
    return raw


def translate_tags(tags: list[str], limit: int = 16) -> list[str]:
    """批量将英文 tag 列表映射为去重后的中文列表。"""
    out: list[str] = []
    seen: set[str] = set()
    for t in (tags or []):
        zh = translate_tag(t)
        if zh and zh not in seen:
            out.append(zh)
            seen.add(zh)
        if len(out) >= limit:
            break
    return out
