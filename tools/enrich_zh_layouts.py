# -*- coding: utf-8 -*-
"""为 presets/seeds_motifs.json 中的 10 条母题补齐高质量中文槽位（zh_slots）与归一化画框布局（layout）。"""
import json
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEEDS_PATH = os.path.join(HERE, "presets", "seeds_motifs.json")

ZH_AND_LAYOUT = {
    "moss_cyborg_neon_eye": {
        "zh_slots": {
            "meta": ["90年代复古赛博动漫", "极近眼部特写", "胶片颗粒", "限定墨绿色调"],
            "style": "1990年代复古日本赛博朋克剧场版动漫截图质感，细腻赛璐珞上色、胶片颗粒、轻微色差与克制的暗墨绿限定色调。",
            "composition": "极近景眼部焦点特写，画面紧紧裁切于上半张脸与双眸之间。",
            "pose_action": "{char}直视镜头，眼神冷静而锐利，细密睫毛泛起微弱反光，眼下隐约可见一道精致的机械接缝线条。",
            "scene": "深邃漆黑的赛博夜色室内空间，只有远处红色霓虹招牌的微小倒影清晰映在{char}的瞳孔之中。",
            "lighting": "瞳孔中那抹微弱的红色霓虹反光是唯一亮源，面部其余区域与背景沉入浓郁的墨绿暗影与高反差黑色调之中。",
            "default_character": "一位气质冷艳的赛博风格二次元女性，短黑发配齐刘海，浅灰虹膜周围带有如相机镜头般精密的机械刻度环。",
            "default_outfit": "画面最底端隐约可见的深色机能风高领衣领。",
            "quality": "剧场版动漫电影定格画质，瞳孔反光细节锐利清晰，氛围克制深邃。"
        },
        "layout": {
            "canvas": "single",
            "palette": ["暗夜墨绿 #071A14", "深影黑 #050807", "霓虹红反光 #FF2E4D", "机械冷灰 #A8B5B2"],
            "items": [
                {"id": "char_face", "label": "character", "role": "character", "bbox": [0.08, 0.04, 0.96, 0.96], "caption": "{character_full}"},
                {"id": "neon_reflect", "label": "object", "role": "object", "bbox": [0.34, 0.24, 0.56, 0.76], "caption": "聚焦于双眸的特写区域，瞳孔中清晰倒映着微小的红色霓虹光斑，眼角与睫毛细腻清晰。"},
                {"id": "dark_bg", "label": "object", "role": "scene", "bbox": [0.0, 0.0, 1.0, 1.0], "caption": "{scene}"}
            ]
        }
    },
    "moss_neon_rain_umbrella": {
        "zh_slots": {
            "meta": ["80至90年代赛博剧场版", "时尚杂志封面", "雨夜霓虹", "发光透明雨伞"],
            "style": "80年代末至90年代中期日本剧场版赛博朋克动漫风，融合现代高级时尚杂志封面质感：精致手绘赛璐珞线稿、硬朗明暗交界、深邃浓黑阴影与柔和绽放的霓虹光晕。",
            "composition": "竖屏近景编辑风构图，修长优雅的身形比例与浅景深虚化背景。",
            "pose_action": "{char}立于倾盆夜雨中，手持一把伞骨与伞沿泛着粉青霓虹微光的透明雨伞，神情清冷而迷离。",
            "scene": "深夜大雨中的繁华赛博霓虹街头，晶莹雨滴顺着透明伞面滑落并从发光伞沿滴下；{char}身后熙攘的霓虹街道化作柔和梦幻的圆形光斑虚化背景。",
            "lighting": "光线完全来自头顶透明雨伞散发的粉红与青色霓虹光，自上而下勾勒出精致轮廓光，湿润的发丝、衣料与雨滴闪烁光泽，暗部沉入深海夜蓝与浓黑阴影。",
            "default_character": "一位造型前卫的年轻二次元女性，一侧剃短、另一侧垂落电光蓝长发，佩戴小巧银色耳骨夹。",
            "default_outfit": "一件扣至领口的亮面黑色漆皮雨衣，表面映出粉红与青色霓虹反光。",
            "quality": "高级时尚动漫杂志封面质感，严格控制夜蓝、霓虹粉、霓虹青限定色盘，线稿利落。"
        },
        "layout": {
            "canvas": "single",
            "palette": ["夜幕深蓝 #0A1024", "霓虹粉 #FF4AA8", "霓虹青 #2AE0F0", "漆皮黑 #0C0C10"],
            "items": [
                {"id": "umbrella", "label": "object", "role": "object", "bbox": [0.0, 0.02, 0.38, 0.98], "caption": "人物头顶撑开的透明雨伞，伞沿与伞骨泛着纤细的霓虹粉与霓虹青光带，晶莹雨滴顺着伞面滑落滴下。"},
                {"id": "char_main", "label": "character", "role": "character", "bbox": [0.18, 0.08, 0.98, 0.92], "caption": "{character_full}"},
                {"id": "neon_street", "label": "object", "role": "scene", "bbox": [0.0, 0.0, 1.0, 1.0], "caption": "身后深夜大雨中的繁华霓虹街道，化作层次丰富的粉青色柔和圆形光斑与细密雨丝。"}
            ]
        }
    },
    "moss_sakura_suburban_hill": {
        "zh_slots": {
            "meta": ["日式剧场版动画", "樱花坡道", "春日微风", "远景电影感"],
            "style": "精致日式剧场版数字动漫插画，充满通透温暖的春日电影光影氛围，细腻线稿与柔和暖粉胶片色调及轻微暗角。",
            "composition": "竖屏远景大构图，{char}位于画面偏左三分之一处，右侧留出开阔的春日坡道与飘樱空间。",
            "pose_action": "{char}沿坡道人行道向下缓步走去，身体微向右转、轻偏视线望向远方，微启双唇，抬起一只手轻捋被春风吹起的发丝，发梢与衣摆随风轻扬。",
            "scene": "安静的日本郊外坡道街道，人行道一侧是高于头顶的浅色混凝土护墙，墙上探出繁茂盛开的粉白樱花树；无数樱花花瓣漫天飘落，前景花瓣更大且带景深虚化，{char}的影子斜斜投在阳光洒满的路面上。",
            "lighting": "温暖的午后阳光穿过左侧樱花枝叶洒下，在{char}身旁形成梦幻的圆形镜头光晕，发丝与肩头泛起柔和金粉轮廓光，地面光影清澈通透。",
            "default_character": "一位高挑纤细的二次元少女，黑长直配齐刘海与红色眼眸。",
            "default_outfit": "日式高中制服：白色长袖衬衫外搭米色针织马甲、红色细领结与蓝色格纹百褶裙，单肩挎着书包。",
            "quality": "抒情动漫电影静帧质感，空间透视精准，飘落花瓣层次丰富。"
        },
        "layout": {
            "canvas": "single",
            "palette": ["樱花粉 #F8C8D4", "春日晴空蓝 #B5D6F2", "暖阳金 #FFE6B3", "浅灰石墙 #D5D2CC"],
            "items": [
                {"id": "sakura_canopy", "label": "object", "role": "object", "bbox": [0.0, 0.0, 0.44, 0.96], "caption": "高墙上方探出的繁茂盛开樱花树冠，暖阳穿透枝叶形成梦幻圆形镜头光晕，漫天樱花花瓣随风飘洒。"},
                {"id": "char_main", "label": "character", "role": "character", "bbox": [0.28, 0.10, 0.92, 0.56], "caption": "{character_full}"},
                {"id": "hill_street", "label": "object", "role": "scene", "bbox": [0.22, 0.0, 1.0, 1.0], "caption": "安静的日式郊外下坡街道与高大石墙，阳光将人物长影投射在干净的人行道上，前景飘过柔和虚化的樱花花瓣。"}
            ]
        }
    },
    "moss_snow_resort_jump": {
        "zh_slots": {
            "meta": ["高规格动画电影", "高山雪场", "凌空跃起", "动感低角度"],
            "style": "高预算现代动画电影画质，利落赛璐珞人物刻画融合油画质感的高山雪景，细腻次表面散射与丰富环境细节。",
            "composition": "极具冲击力的低角度仰拍动感构图，定格{char}凌空跃起于雪坡之上的瞬间，背景呈高山景深延展。",
            "pose_action": "{char}脚踏滑雪板从雪坡高高跃起，轻盈舒展地悬浮在半空中，神情明朗雀跃，发丝与衣角在迎面疾风中飞扬。",
            "scene": "阳光明媚的高山滑雪度假胜地，四周是洁白粉雪坡道、远处的松林、巍峨的雪山群峰与缆车，空中飞溅起晶莹剔透的雪雾碎粒，头顶是澄澈湛蓝的冬日晴空。",
            "lighting": "明亮清冽的高原自然阳光，雪面折射出通透冷蓝环境光，飞溅雪晶闪耀微光，明亮轮廓光将{char}清晰勾勒于蓝天雪峰之前。",
            "default_character": "一位充满活力的二次元少女，亮红色眼眸，系着红色发带与头带。",
            "default_outfit": "时尚冬日滑雪夹克、保暖滑雪裤、手套与固定在流线型滑雪板上的雪靴。",
            "quality": "电影级动感动漫构图，飞雪粒子清晰细腻，焦点锐利。"
        },
        "layout": {
            "canvas": "single",
            "palette": ["冬日晴空蓝 #4FA3E3", "粉雪纯白 #F5F9FC", "冷影冰蓝 #A7C7E7", "暖阳高光 #FFF4D6"],
            "items": [
                {"id": "char_jump", "label": "character", "role": "character", "bbox": [0.16, 0.14, 0.80, 0.86], "caption": "{character_full}"},
                {"id": "snow_spray", "label": "object", "role": "object", "bbox": [0.64, 0.04, 1.0, 0.96], "caption": "脚下陡峭洁白的雪坡与腾空溅起的晶莹雪雾碎粒，带出强烈动感与速度线条。"},
                {"id": "alpine_bg", "label": "object", "role": "scene", "bbox": [0.0, 0.0, 0.72, 1.0], "caption": "澄澈湛蓝的冬日晴空、远处连绵的雪山群峰、松林与高山滑雪场缆车。"}
            ]
        }
    },
    "moss_sunlit_wisteria_parasol": {
        "zh_slots": {
            "meta": ["唯美东方动漫", "紫藤花海", "油纸阳伞", "斑驳树影"],
            "style": "令人屏息的静谧高端动漫插画，融合通透唯美的植物手绘质感、柔和日系阴影渐变、细腻肌肤次表面散射与自然环境光遮蔽。",
            "composition": "优雅的竖屏中景电影感构图，前景以柔和虚化的垂落紫藤花枝形成天然画框与梦幻散景。",
            "pose_action": "{char}亭亭玉立于花海之中，单手轻执一把雅致传统阳伞倚于肩头，回眸望向镜头，唇角含着温柔而略带神秘的微笑。",
            "scene": "广袤沐浴在阳光下的紫藤花园，繁盛垂落的紫罗兰与淡紫藤花编织出漫天梦幻花棚，花瓣在暖风中缓缓飘落，木质花架向远方雾气氤氲的日光深处延伸。",
            "lighting": "明亮的金白日光透过层层紫藤花串洒下，在{char}的脸庞与衣袂上投射出细腻斑驳的花影，伴随柔和的丁达尔体积光束与发梢发光轮廓光。",
            "default_character": "一位温婉典雅的二次元女性，紫色秀发配蝴蝶发饰与澄澈紫眸。",
            "default_outfit": "精致花纹日式羽织外搭深色修身制服。",
            "quality": "极致细腻的电影级唯美动漫插画，花海氛围通透梦幻，景深层次迷人。"
        },
        "layout": {
            "canvas": "single",
            "palette": ["紫藤花紫 #9B6DD6", "淡薰衣草 #D8C2F8", "斑驳暖阳 #FFF3D1", "深枝影 #2B1F3D"],
            "items": [
                {"id": "wisteria_top", "label": "object", "role": "object", "bbox": [0.0, 0.0, 0.42, 1.0], "caption": "如瀑布般繁茂垂落的紫色与淡紫色紫藤花棚，明亮日光透过花串洒下丁达尔光束与飘落花瓣。"},
                {"id": "char_parasol", "label": "character", "role": "character", "bbox": [0.16, 0.14, 0.96, 0.86], "caption": "{character_full}"},
                {"id": "garden_bg", "label": "object", "role": "scene", "bbox": [0.28, 0.0, 1.0, 1.0], "caption": "沐浴在暖阳中的梦幻紫藤花园深处与前景柔和虚化的紫藤花枝散景。"}
            ]
        }
    },
    "moss_makie_lacquer_moon": {
        "zh_slots": {
            "meta": ["日本莳绘漆画", "黑漆金粉", "螺钿满月", "超现实东方美学"],
            "style": "仿日本传统莳绘漆器工艺的优雅超现实艺术插画：以深邃润泽的黑漆为底，运用立体金银泥、纤薄金箔、虹彩螺钿镶嵌与一抹朱漆点缀。",
            "composition": "馆藏级竖屏艺术版画构图，保留大量深邃黑漆留白；{char}以修长优雅的身姿立于画面偏右，左上方高悬硕大螺钿满月。",
            "pose_action": "{char}姿态端庄静谧、微垂眼帘，长发如流云般向身后飘散，并在发梢自然化作翻卷的金色海浪线条。",
            "scene": "{char}脚下是由细密翻卷金线勾勒而成的漆黑海面，上方高悬一轮以虹彩螺钿镶嵌而成的硕大满月，细碎金粉如星尘般环绕满月飘散并渐隐于漆黑虚空。",
            "lighting": "深邃润泽的黑漆镜面泛起柔和反光，纤细金箔线稿闪烁华贵金属光泽，螺钿满月散发温润珍珠虹彩，整体明暗高级克制。",
            "default_character": "一位身形修长优雅、五官精致的二次元成熟女性。",
            "default_outfit": "一袭绣有细密金鹤纹样的长款黑丝礼袍，腰间系着醒目的朱红色宽腰带。",
            "quality": "奢华日本莳绘艺术插画，金线精准锐利，负空间留白极富诗意。"
        },
        "layout": {
            "canvas": "single",
            "palette": ["深黑漆面 #08080A", "莳绘金粉 #E3B857", "螺钿珍珠白 #EAE6DF", "朱漆红 #C8382B"],
            "items": [
                {"id": "pearl_moon", "label": "object", "role": "object", "bbox": [0.03, 0.08, 0.31, 0.50], "caption": "一轮以虹彩螺钿镶嵌而成的硕大满月，周围飘散着渐隐入黑漆背景的细碎金粉。"},
                {"id": "char_main", "label": "character", "role": "character", "bbox": [0.24, 0.46, 0.88, 0.84], "caption": "{character_full}"},
                {"id": "hair_waves", "label": "object", "role": "object", "bbox": [0.36, 0.02, 0.84, 0.56], "caption": "向左侧飘散流淌的金色波纹发丝与飘带，自然过渡融化为翻卷的细密金线海浪。"},
                {"id": "gold_sea", "label": "object", "role": "scene", "bbox": [0.76, 0.0, 1.0, 1.0], "caption": "深邃黑漆海面，以整齐细密的翻卷金粉浪纹线条绘制。"}
            ]
        }
    },
    "moss_chassis_throne_mono": {
        "zh_slots": {
            "meta": ["90年代黑白赛璐珞", "极端双值光影", "机械废墟王座", "高反差版画感"],
            "style": "1990年代2D赛璐珞动漫美术风格，极端黑白双值高反差光影、大面积纯黑墨块、强曝光晕染高光、网点纸质感与粗颗粒胶片；近单色黑与奶白配色中仅藏一抹冰蓝微光。",
            "composition": "极具压迫感的竖屏仰视版画构图，将{char}高高塑造成端坐于暗色金字塔形机械废墟之巅的王座剪影。",
            "pose_action": "{char}高坐于机械残骸堆顶，双靴稳踩在下方残骸之上，身体前倾、双肘抵膝，居高临下以冷静淡漠而充满掌控感的目光直视镜头。",
            "scene": "{char}身下是由无数空心机械人偶躯壳纠缠堆叠而成的废墟高台，密布敞开的接口、接缝与断裂线缆，以利落的白色刮擦线条勾勒；废墟深处仍有一盏冰蓝色指示灯微弱亮着，透过缝隙渗出冷冽光晕，四周是纯粹无尽的漆黑虚空。",
            "lighting": "来自正上方极高处的刺眼纯白强顶光，将{char}的发顶、双肩、小腿以及最上层残骸边缘直接打成过曝奶白，下方残骸深处与整个背景彻底沉入毫无杂色的纯黑墨块。",
            "default_character": "一位气场冷峻的二次元女性，眼睫浓黑锐利、眼中点缀锋利白色高光，发丝如撕裂边缘的浓黑墨块。",
            "default_outfit": "浅色连帽机能夹克内搭深色上衣、短裤与厚底战斗靴。",
            "quality": "90年代经典OVA剧场版主视觉质感，极具冲击力的黑白明暗对比与王座剪影。"
        },
        "layout": {
            "canvas": "single",
            "palette": ["纯黑墨块 #050506", "过曝奶白 #F4EFE6", "冰蓝微光 #38B6FF"],
            "items": [
                {"id": "char_throne", "label": "character", "role": "character", "bbox": [0.10, 0.16, 0.68, 0.84], "caption": "{character_full}"},
                {"id": "chassis_mound", "label": "object", "role": "scene", "bbox": [0.54, 0.0, 1.0, 1.0], "caption": "密布接口、接缝与断裂线缆的空心机械残骸高堆，以白色刮擦线条勾勒，深处缝隙透出一抹冰蓝色微光。"}
            ]
        }
    },
    "moss_bijinga_sakura_snow": {
        "zh_slots": {
            "meta": ["浮世绘美人画", "水墨淡彩", "樱雪纷飞", "高级日系插画"],
            "style": "空灵雅致的日本浮世绘美人画风现代奢华插画，细腻手绘墨线勾勒、柔和淡雅的矿物粉彩色盘与通透和纸水彩肌理。",
            "composition": "端庄优美的竖屏四分之三侧面近景肖像，讲究传统木版画留白与斜向流动节奏。",
            "pose_action": "{char}优雅微侧转身，面容温润如瓷、眼神流露淡淡愁绪与宁静美感，睫毛与发丝以极细墨线精雕细琢。",
            "scene": "通透诗意的暖灰和纸质感背景，无数淡粉色樱花花瓣与轻盈雪片在画面中缓缓飘落交织。",
            "lighting": "柔和漫射的画廊级自然散射光，淡雅柔和的色彩过渡，发饰与织物金线泛起温润微光，无生硬重影。",
            "default_character": "一位气质空灵的二次元美人，淡粉色盘发点缀精致金色花簪与红宝石般眼眸。",
            "default_outfit": "典雅的象牙白与玄黑真丝和服，织就淡粉色樱花刺绣纹样。",
            "quality": "博物馆典藏级现代浮世绘动漫插画，精致墨线与宁静淡彩水彩韵味。"
        },
        "layout": {
            "canvas": "single",
            "palette": ["和纸暖灰 #D9D4CC", "淡樱粉 #F2C6CE", "墨黑 #1E1C21", "淡金 #D4B475"],
            "items": [
                {"id": "char_portrait", "label": "character", "role": "character", "bbox": [0.08, 0.12, 0.96, 0.88], "caption": "{character_full}"},
                {"id": "sakura_snow", "label": "object", "role": "scene", "bbox": [0.0, 0.0, 1.0, 1.0], "caption": "暖灰和纸水彩肌理背景，画面中轻盈飘落着淡粉色樱花花瓣与细小雪片。"}
            ]
        }
    },
    "moss_ref_front": {
        "zh_slots": {
            "meta": ["人物设定参考图", "正面全身", "纯白无影棚拍", "平光设定稿"],
            "style": "干净标准的动画制作级人物设定参考图，精准动漫线稿、平涂赛璐珞上色辅以极克制柔和渐变、自然肤色、饱和干净的固有色。",
            "composition": "9:16 竖屏正面全身站立设定图，平视镜头正对前方，{char}严格居中对称站立，从头顶到双脚完整落入画面内部。",
            "pose_action": "{char}正面直视镜头，神情平和自然，双臂自然垂于身侧且双手清晰可见，双脚并拢平踏地面，以动画设定级精度完整锁定发色、发型分缝、瞳色眼型、身材比例与全部标志性配饰。",
            "scene": "纯粹洁白的无缝棚拍背景，没有任何环境、道具、家具、地平线、渐变或暗角，画面中只有{char}独立清晰呈现。",
            "lighting": "正面均匀明亮的高调棚拍平光，五官与服装色彩均匀通透，仅在双脚正下方保留一抹柔和接触阴影，人物轮廓在纯白背景前锐利干净。",
            "default_character": "单一二次元角色，严格遵循动画制作设定精度。",
            "default_outfit": "按制作设定精度清晰呈现角色服装，每道缝线、衣边、滚边与布料垂坠层次分明干净。",
            "quality": "专业动画角色设定参考图品质，画面中不出现任何文字、字母、Logo、水印或签名。"
        },
        "layout": {
            "canvas": "single",
            "palette": ["纯白背景 #FFFFFF", "精准固有色"],
            "items": [
                {"id": "ref_front_full", "label": "character", "role": "character", "bbox": [0.05, 0.18, 0.95, 0.82], "caption": "正面全身站立标准设定视图，双臂自然下垂、双脚完整可见。{character_full}"},
                {"id": "studio_bg", "label": "object", "role": "scene", "bbox": [0.0, 0.0, 1.0, 1.0], "caption": "纯粹洁白的无缝棚拍纯白背景，无任何背景道具、杂物、渐变或暗角。"}
            ]
        }
    },
    "moss_ref_sheet": {
        "zh_slots": {
            "meta": ["人物设定四视图", "2x2标准网格", "纯白无影棚拍", "多视角一致性"],
            "style": "专业动画制作级角色设定四视图（Turnaround Sheet），精准动漫线稿、平涂赛璐珞上色、自然肤色，四个画格色彩、光影与比例完全一致。",
            "composition": "纯白背景上由细浅灰线条整齐划分为 2×2 四格网格，展示完全相同的单一角色 {char} 的四个平视标准视角：左上格为头顶至颈底的正面大头特写；右上格为同比例正侧面大头特写；左下格为完整双脚可见的正面全身站姿；右下格为同比例同地平线的背面全身站姿。",
            "pose_action": "四个画格中的 {char} 均保持平和自然神情、双臂放松垂于体侧、彼此绝不越界重叠；侧面精准呈现鼻梁与下颌线，背面完整呈现后脑发型与服饰背面结构，所有身份锚点与服装细节在四格间保持 100% 一致。",
            "scene": "四个画格均为纯粹纸白无缝背景，无暗角、无灰底、无环境道具、无家具、无地平线。",
            "lighting": "四格统一的明亮正面高调平光，仅在下方两个全身格脚底保留轻微接触阴影，轮廓清晰锐利。",
            "default_character": "单一二次元角色在四格中保持完全一致的外貌与比例。",
            "default_outfit": "在四个视角中保持完全一致的服装设计，正面、侧面与背面的每道缝线、衣领、配饰与衣摆结构严密对应。",
            "quality": "专业角色转面设定图品质，不出现任何标注文字、箭头、标尺、字母、Logo 或水印。"
        },
        "layout": {
            "canvas": "multi_panel",
            "palette": ["纯白底 #FFFFFF", "浅灰分割线 #D8D8D8"],
            "items": [
                {"id": "panel_tl_front_head", "label": "character", "role": "character", "bbox": [0.02, 0.02, 0.36, 0.48], "caption": "【左上格·正面大头特写】平视正面头颈特写，画面从发顶至颈部底端，清晰展示五官、瞳色、刘海与发饰。{identity}"},
                {"id": "panel_tr_side_head", "label": "character", "role": "character", "bbox": [0.02, 0.52, 0.36, 0.98], "caption": "【右上格·侧面大头特写】同比例正侧面头颈特写，精准呈现鼻梁、下颌轮廓、耳侧发丝与侧面发饰。{identity}"},
                {"id": "panel_bl_front_full", "label": "character", "role": "character", "bbox": [0.40, 0.02, 0.98, 0.48], "caption": "【左下格·正面全身】平视正面全身站姿，双臂自然垂于身侧，从头顶到双脚完整清晰可见。{character_full}"},
                {"id": "panel_br_back_full", "label": "character", "role": "character", "bbox": [0.40, 0.52, 0.98, 0.98], "caption": "【右下格·背面全身】同比例平视背面全身站姿，清晰展示后脑发型长度与服装背面完整结构，双脚完整可见。{identity} {outfit}"}
            ]
        }
    }
}

with open(SEEDS_PATH, encoding="utf-8") as fh:
    data = json.load(fh)

updated = 0
for s in data.get("seeds") or []:
    sid = s.get("id")
    if sid in ZH_AND_LAYOUT:
        s["zh_slots"] = ZH_AND_LAYOUT[sid]["zh_slots"]
        s["layout"] = ZH_AND_LAYOUT[sid]["layout"]
        updated += 1

with open(SEEDS_PATH, "w", encoding="utf-8") as fh:
    json.dump(data, fh, ensure_ascii=False, indent=1)

print(f"Updated {updated}/{len(data.get('seeds') or [])} motifs with zh_slots & layout.")
