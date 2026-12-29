# -*- coding: utf-8 -*-
"""Comfyui-MOSS-Editorial 端到端冒烟与回归测试（中文提示词 + 英文服装映射 + MOSS画框JSON + 二次编辑）。"""
from __future__ import annotations

import importlib.util
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARENT = os.path.dirname(ROOT)
if PARENT not in sys.path:
    sys.path.insert(0, PARENT)

PKG_NAME = "comfyui_moss_editorial_testpkg"
spec = importlib.util.spec_from_file_location(
    PKG_NAME,
    os.path.join(ROOT, "__init__.py"),
    submodule_search_locations=[ROOT],
)
mod = importlib.util.module_from_spec(spec)
sys.modules[PKG_NAME] = mod
spec.loader.exec_module(mod)

B = importlib.import_module(f"{PKG_NAME}.anima_bridge")
A = importlib.import_module(f"{PKG_NAME}.moss_assembler")
N = importlib.import_module(f"{PKG_NAME}.mossed_node")
ZT = importlib.import_module(f"{PKG_NAME}.zh_tags")
P = importlib.import_module(f"{PKG_NAME}.pose_bridge")


def main():
    print("1) 检查节点注册:", mod.NODE_CLASS_MAPPINGS, mod.NODE_DISPLAY_NAME_MAPPINGS)
    assert "MOSSEditorialBuilder" in mod.NODE_CLASS_MAPPINGS

    print("2) 检查角色库/服装库桥接状态:", B.status())
    assert B.available(), "未能连接到 Anima 或 Comfyui-K2-Editorial 角色库！"
    chars = B.index()
    outfits = B.outfit_library()
    print(f"   角色数={len(chars)}, 服装库条目={len(outfits)}")
    assert len(chars) >= 2000 and len(outfits) >= 100

    # 测试英文服装标签中文映射
    zh_sample = ZT.translate_tags(["white blouse", "black pleated skirt", "red ribbon", "thighhighs", "detached sleeves"])
    print("3) 服装英文→中文映射示例:", zh_sample)
    assert "白色雪纺衬衫" in zh_sample and "黑色百褶裙" in zh_sample and "过膝长筒袜" in zh_sample

    seeds = A.all_seeds()
    print(f"4) 检查母题库: 共 {len(seeds)} 条")
    assert len(seeds) >= 73

    # 批量冒烟：全部 45 条母题逐一测试 MOSS画框JSON 融合与合法 JSON 解析
    ch_furina = N.resolve_char("furina")
    for s in seeds:
        t_all, _ = A.assemble(
            s["id"], "furina", "16:9" if s.get("aspect") == "landscape" else "9:16",
            "auto", char_obj=ch_furina, outfit_tags=["white blouse", "black pleated skirt"],
            output_mode="MOSS画框JSON",
        )
        parsed = json.loads(t_all)
        assert isinstance(parsed.get("items"), list) and len(parsed["items"]) >= 1
    print(f"4b) 全部 {len(seeds)} 条母题 MOSS画框JSON 融合校验全部通过！")

    builder = mod.NODE_CLASS_MAPPINGS["MOSSEditorialBuilder"]()

    # 测试 A: 中文自然语言模式（芙宁娜 + 紫藤花海）
    res1 = builder.generate(
        随机种子=42, 每次重随机=False,
        角色="furina", 母题="moss_sunlit_wisteria_parasol",
        画幅="9:16", 服装=N.AUTO, 单品="",
        输出模式="中文自然语言",
    )
    txt1, rep1, _, pose_im1, pose_st1 = res1["result"]
    assert "Furina" in txt1 and "紫藤" in txt1 and pose_st1 == 0.0
    print("5) 测试 A（中文自然语言·芙宁娜×紫藤花海·无姿势强度=0）通过:", rep1.splitlines()[0])

    # 测试 B: MOSS画框JSON 自动融合模式（传入真实宽高 880x1184）
    res2 = builder.generate(
        随机种子=42, 每次重随机=False,
        角色="miku", 母题="moss_ref_sheet",
        画幅="3:4", 服装=N.AUTO, 单品="",
        输出模式="MOSS画框JSON", 画布宽度=880, 画布高度=1184,
    )
    txt2, rep2, _, _, _ = res2["result"]
    j2 = json.loads(txt2)
    assert "\n" not in txt2, "官方 Layout 最终交付必须为单行紧凑 JSON"
    assert set(j2.keys()) == {"summary", "items", "bbox_coord_space", "bbox_format"}, f"根字段不符官方规范: {j2.keys()}"
    assert j2["bbox_coord_space"] == "abs_centralized" and j2["bbox_format"] == "yxyx"
    assert len(j2["items"]) == 4
    assert "Hatsune Miku" in j2["items"][2]["caption"] and "正面全身" in j2["items"][2]["caption"]
    print("6) 测试 B（MOSS画框JSON·单行官方Schema·四视图 880x1184）通过:", rep2.splitlines()[0])

    # 测试 C: 模拟用户在画框里二次编辑中文与文字框，再换算像素坐标出图
    layout_data, _ = A.build_layout_data(
        "moss_neon_rain_umbrella", "furina", "9:16", "auto",
        char_obj=N.resolve_char("furina"),
        outfit_tags=["white blouse", "black pleated skirt"],
        display_text="雨夜初见",
    )
    layout_data["summary"] = "【用户手动精修】赛博雨夜电影感封面，霓虹粉青氛围。"
    layout_data["items"][0]["caption"] = "【用户手动精修】头顶发光透明雨伞与细密雨丝。"
    res3 = builder.generate(
        随机种子=42, 每次重随机=False,
        角色="furina", 母题="moss_neon_rain_umbrella",
        画幅="9:16", 输出模式="MOSS画框JSON",
        画框布局数据=json.dumps(layout_data, ensure_ascii=False),
        画布宽度=768, 画布高度=1360,
    )
    txt3, rep3, _, _, _ = res3["result"]
    j3 = json.loads(txt3)
    assert "【用户手动精修】赛博雨夜电影感封面" in j3["summary"]["caption"]
    assert any(it.get("label") == "text" and it.get("text") == "雨夜初见" for it in j3["items"])
    # 验证坐标在 [-680..680, -384..384] 合法区间内
    for it in j3["items"]:
        y1, x1, y2, x2 = it["bbox"]
        assert -680 <= y1 <= y2 <= 680 and -384 <= x1 <= x2 <= 384, f"bbox 越界: {it['bbox']}"
    print("7) 测试 C（画框二次编辑 + 精准像素换算 768x1360）通过:", rep3.splitlines()[0])

    # 测试 D: POSE-DB-02 全站索引 + 深度图自动对齐人物框输出
    poses = P.load_index(False)
    assert len(poses) >= 1400, f"POSE-DB-02 索引条数异常: {len(poses)}"
    pid = poses[0]["id"]
    res4 = builder.generate(
        随机种子=42, 每次重随机=False,
        角色="furina", 母题="moss_sakura_suburban_hill",
        画幅="9:16", 输出模式="MOSS画框JSON",
        画布宽度=768, 画布高度=1360,
        姿势参考=pid, 姿势对齐人物框=True, 姿势控制强度=0.8,
    )
    _, rep4, _, pose_t, pose_s = res4["result"]
    assert tuple(pose_t.shape) == (1, 1360, 768, 3), f"姿势深度图尺寸异常: {pose_t.shape}"
    assert abs(pose_s - 0.8) < 1e-6 and float(pose_t.max()) > 0.2
    print(f"7b) 测试 D（POSE-DB-02 全站 {len(poses)} 张 + 深度图自动对齐人物框 {tuple(pose_t.shape)}）通过")

    # 测试 E: 姿势三档模式（仅转画框自动归零强度 + 多部位姿势框 + 纯中文姿势/泳装；宽松深度柔化）
    res5 = builder.generate(
        随机种子=42, 每次重随机=False,
        角色="furina", 母题="k2dt_flower_gift",
        画幅="3:4", 单品="lib:sw_micro_bikini",
        输出模式="MOSS画框JSON", 画布宽度=880, 画布高度=1184,
        姿势参考="full_sexy_P006_low", 姿势模式="仅转画框", 姿势控制强度=0.85,
    )
    txt5, rep5, _, _, pose_s5 = res5["result"]
    j5 = json.loads(txt5)
    assert pose_s5 == 0.0, f"仅转画框模式强度应归零，实际: {pose_s5}"
    assert "\n" not in txt5 and "width" not in j5 and "height" not in j5
    assert len(j5["items"]) == 1 and j5["items"][0]["label"] == "character", f"官方规范要求单人物单框，实际: {len(j5['items'])}"
    assert "双手扶墙前倾站姿" in txt5 and "立ちバック" not in txt5, "姿势描述未完全中文化"
    assert "迷你比基尼" in txt5 and "micro bikini" not in txt5, "泳装英文词未中文化"
    res6 = builder.generate(
        随机种子=42, 每次重随机=False,
        角色="furina", 母题="k2dt_flower_gift",
        画幅="3:4", 输出模式="MOSS画框JSON", 画布宽度=880, 画布高度=1184,
        姿势参考="full_sexy_P006_low", 姿势模式="宽松深度", 姿势控制强度=0.85,
    )
    _, _, _, pose_t6, pose_s6 = res6["result"]
    assert abs(pose_s6 - 0.85) < 1e-6 and tuple(pose_t6.shape) == (1, 1184, 880, 3)
    print(f"7c) 测试 E（仅转画框强度=0·官方单人物单框·纯中文姿势与泳装 + 宽松深度柔化）通过")

    # 测试 F: 9 档画面风格全量校验（含写实 Cosplay 少女转译 & 交给风格 LoRA 不抢画风）
    assert len(A.STYLE_NAMES) == 9
    for st_name in A.STYLE_NAMES:
        rs = builder.generate(
            随机种子=42, 每次重随机=False,
            角色="furina", 母题="k2dt_flower_gift",
            画幅="3:4", 输出模式="MOSS画框JSON",
            画布宽度=880, 画布高度=1184, 画面风格=st_name,
        )
        ts = rs["result"][0]
        js = json.loads(ts)
        assert isinstance(js.get("items"), list) and len(js["items"]) >= 1
        assert "\n" not in ts and set(js.keys()) == {"summary", "items", "bbox_coord_space", "bbox_format"}
        if st_name == "真人 Cosplay · 写实摄影":
            assert "Cosplayer" in ts and "单反商业人像摄影" in ts
            assert js["summary"]["caption"].startswith("真实单反商业人像摄影实拍"), "画风应为 summary.caption 首句"
        if st_name == "交给风格 LoRA（不抢画风）":
            assert "赛璐珞" not in ts and "单反商业人像摄影" not in ts
    print(f"7d) 测试 F（全部 {len(A.STYLE_NAMES)} 档画面风格 + 画风首句规则 + 写实Cosplay + 交给LoRA留白）通过")

    # 测试 G: 场景母题 ↔ 深度图切换（深度图生效时不触发场景随机池，切回场景母题后强度归零且恢复母题场景）
    res_pose = builder.generate(
        随机种子=42, 每次重随机=False,
        角色="furina", 母题="k2dt_rain_share",
        画幅="3:4", 输出模式="MOSS画框JSON",
        场景随机池="收藏场景",
        画布宽度=880, 画布高度=1184,
        姿势参考="upper80v2_P006_low", 姿势模式="精准深度", 姿势控制强度=0.85,
    )
    txt_p, rep_p, meta_p, _, st_p = res_pose["result"]
    mp = json.loads(meta_p)
    assert abs(st_p - 0.85) < 1e-6, f"深度图模式强度应为 0.85，实际: {st_p}"
    assert mp["抽中"]["场景"] == "", f"深度图模式下不应触发场景随机池，实际抽中: {mp['抽中']}"
    assert "深度图" in txt_p

    res_motif = builder.generate(
        随机种子=42, 每次重随机=False,
        角色="furina", 母题="k2dt_rain_share",
        画幅="3:4", 输出模式="MOSS画框JSON",
        画布宽度=880, 画布高度=1184,
        姿势参考="", 姿势模式="精准深度", 姿势控制强度=0.85,
    )
    txt_m, _, meta_m, _, st_m = res_motif["result"]
    assert st_m == 0.0, f"切回场景母题后姿势强度必须归零，实际: {st_m}"
    assert "参考深度图" not in txt_m and "雨" in txt_m, "切回场景母题后应恢复母题场景内容"
    print("7e) 测试 G（场景母题 ↔ 深度图切换 & 深度图模式防随机池冲突）通过")

    # 测试 H: 正面提示词纯净度检查（不含否定词/反向激活词/给人类看的括号说明）
    banned_fragments = (
        "不受3D素体", "3D人偶", "不额外添加无关服饰", "不要凭空手持武器",
        "多余道具", "绝非二次元", "非二次元", "不锁身材", "可在画框中自由补充",
    )
    for pm in ("精准深度", "宽松深度", "仅转画框"):
        for st_name in ("跟随母题（默认）", "真人 Cosplay · 写实摄影"):
            r_clean = builder.generate(
                随机种子=42, 每次重随机=False,
                角色="furina", 母题="k2dt_rain_share",
                画幅="9:16", 单品="lib:sw_micro_bikini",
                输出模式="MOSS画框JSON", 画布宽度=768, 画布高度=1360,
                姿势参考="full_sexy_P001_side", 姿势模式=pm, 画面风格=st_name,
            )
            txt_clean = r_clean["result"][0]
            for bad in banned_fragments:
                assert bad not in txt_clean, f"[{pm}/{st_name}] 提示词残留否定/噪音词: {bad}"
    print("7f) 测试 H（三档姿势模式 × 写实/默认风格正面提示词纯净度校验）通过")

    # 测试 I: 动漫人物原作锚点（如卡芙卡成人气质+泪痣，绝不硬写少女）+ 自然语言模式姿势与画风首句
    res_kafka = builder.generate(
        随机种子=42, 每次重随机=False,
        角色="kafka_(honkai:_star_rail)", 母题="k2dt_rain_share",
        画幅="9:16", 输出模式="中文自然语言",
        姿势参考="full_sexy_P001_side", 姿势模式="精准深度",
        画面风格="精致赛璐珞 · 剧场版动漫", 画面英文文字="NIGHT WALK",
    )
    txt_k = res_kafka["result"][0]
    assert txt_k.startswith("日式剧场版动画赛璐珞插画"), "自然语言模式画风应为独立首句"
    assert "成年女性角色" in txt_k and "泪痣" in txt_k and "少女形象" not in txt_k, "成年角色不应被硬改成少女"
    assert "深紫" in txt_k and "紫罗兰" in txt_k and "眼眸为眼眸" not in txt_k, f"发色与瞳色不应丢失: {txt_k}"
    assert "深度图" in txt_k and '"NIGHT WALK"' in txt_k, "自然语言模式应联动姿势让路且文字用英文双引号"
    print("7g) 测试 I（卡芙卡成年气质/深紫发/紫眸/泪痣锚点 + 自然语言姿势联动 + 双引号文字）通过")

    # 测试 D: manifest.json 完整性
    man = json.load(open(os.path.join(ROOT, "presets", "manifest.json"), encoding="utf-8"))
    n_m = len(man.get("motifs") or [])
    assert n_m == len(seeds) and n_m >= 73
    thumbs_ok = sum(1 for m in man["motifs"] if m.get("thumb"))
    assert thumbs_ok == n_m, f"缩略图缺失: {thumbs_ok}/{n_m}"
    print(f"8) 检查 manifest.json: {len(man['motifs'])} 条母题，{thumbs_ok} 张缩略图就绪")
    print("\n=== ALL TESTS PASSED ===")


if __name__ == "__main__":
    main()
