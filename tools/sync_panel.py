# -*- coding: utf-8 -*-
"""从 Comfyui-K2-Editorial/js/k2ed_panel.js 派生 Comfyui-MOSS-Editorial/js/mossed_panel.js，
并自动注入「④ 画框布局」可视化中文 BBOX 编辑器模块（mossed_layout_ui.js）。"""
import os

SRC = r"S:\AI_workV5\ComfyUI\custom_nodes\Comfyui-K2-Editorial\js\k2ed_panel.js"
DST = r"S:\AI_workV5\ComfyUI\custom_nodes\Comfyui-MOSS-Editorial\js\mossed_panel.js"

text = open(SRC, encoding="utf-8").read().replace("\r\n", "\n")
repls = [
    ("Comfyui-K2-Editorial", "Comfyui-MOSS-Editorial"),
    ("K2EditorialBuilder", "MOSSEditorialBuilder"),
    ("K2Editorial", "MOSSEditorial"),
    ("/k2ed/", "/mossed/"),
    ('"/k2ed"', '"/mossed"'),
    ("'/k2ed'", "'/mossed'"),
    ("k2ed.panel", "mossed.panel"),
    ("__k2ed", "__mossed"),
    ("k2ed_", "mossed_"),
    ("k2ed-", "mossed-"),
    ("#k2ed", "#mossed"),
    ("k2edStyle", "mossedStyle"),
    ("k2edPanel", "mossedPanel"),
    ('"k2ed:theme"', '"mossed:theme"'),
    ("K2 长文出题 · 白垩光", "MOSS 提示词 · 场景换装"),
    ("K2 白垩光 · 设置面板", "MOSS 场景换装 · 设置面板"),
    ("白垩光", "MOSS 场景"),
    ("Krea2", "MOSS-Image"),
]
for a, b in repls:
    text = text.replace(a, b)

# 1. 导入画框布局编辑器模块 & 姿势参考模块
old_imp = 'import { api } from "../../scripts/api.js";'
new_imp = '''import { api } from "../../scripts/api.js";
import { renderLayoutTab, syncLayoutFromNode, writeLayoutToNode, invalidateLayoutOnSelect } from "./mossed_layout_ui.js";
import { renderPoseTab, syncPoseFromNode, writePoseToNode } from "./mossed_pose_ui.js";'''
assert old_imp in text, "missing api import"
text = text.replace(old_imp, new_imp, 1)

# 2. HIDDEN 增加 输出模式 / 画框布局数据 / 姿势参考 以及已取消的 画面英文/锁定发色
old_hid = '"角色随机池", "角色随机作品", "场景随机池", "LORA服装触发词"];'
new_hid = '"角色随机池", "角色随机作品", "场景随机池", "LORA服装触发词", "输出模式", "画框布局数据", "姿势参考", "姿势模式", "姿势对齐人物框", "姿势控制强度", "画面风格", "画面英文文字", "画面不显示英文", "画面文字模式", "锁定发色"];'
assert old_hid in text, "missing HIDDEN"
text = text.replace(old_hid, new_hid, 1)

# 3. STATE 增加画框布局与姿势参考状态字段
old_st = '    tab: "char", char: "miku", motif: "", aspect: "16:9",'
assert old_st in text, "missing STATE tab"
new_st = '''    tab: "char", char: "miku", motif: "", aspect: "9:16",
    outputMode: "MOSS画框JSON", layoutData: null, layoutDirty: false, layoutKey: "",
    layoutSelIdx: 0, layoutShowBg: true,
    poseId: "", poseMode: "精准深度", poseAlign: false, poseStrength: 0.85,
    artStyle: "跟随母题（默认）",'''
text = text.replace(old_st, new_st, 1)

# 3b. 隐藏顶部「锁定发色」开关，更新副标题为四页一体
old_css_anchor = '.mossed-panel{'
assert old_css_anchor in text, "missing .mossed-panel CSS"
text = text.replace(
    old_css_anchor,
    '#mossed-hairwrap{display:none!important}\n    #mossed-artstyle{height:27px;padding:0 8px;border-radius:7px;border:1px solid var(--k2-line2,#363943);background:var(--k2-surface2,#1e2026);color:var(--k2-text,#e6e6e6);font-size:12px;cursor:pointer;max-width:175px}\n    #mossed-artstyle:hover{border-color:var(--k2-accent2,#4a7fa1)}\n    ' + old_css_anchor,
    1,
)
text = text.replace(
    '角色 / 服装 / 场景 分三页选，选了立刻写回节点（无需再点应用）',
    '角色 / 服装 / 场景 / 画框 / 姿势 五页一体，选了立刻写回节点',
)

# 3b2. 服装页卡片悬停提示与右侧栏单品区优先显示中文服装描述（tags_zh）
old_card_title = 'k.title = (o.tags || []).join(" · ");'
new_card_title = 'k.title = (o.tags_zh?.length ? o.tags_zh : (o.tags || [])).join(" · ");'
assert old_card_title in text, "missing outfit card title"
text = text.replace(old_card_title, new_card_title)

# 3b3. 已选择服装库单品（lib:*）时，更换角色不重置已选单品（仅旧角色专属官方服 char:* 随新角色切换）
old_char_pick = '            // 该角色锁定了官方服装 → 自动带出\n            STATE.item = STATE.locks[c.id] ? "char:" + STATE.locks[c.id] : "";'
new_char_pick = '''            // 已选服装库单品（lib:*）时换角色保留，不重置；仅未选或旧角色专属服才切换
            if (!STATE.item || !STATE.item.startsWith("lib:")) {
                STATE.item = STATE.locks[c.id] ? "char:" + STATE.locks[c.id] : "";
            }'''
assert old_char_pick in text, "missing char pick STATE.item reset"
text = text.replace(old_char_pick, new_char_pick, 1)

old_rec_pick = '            STATE.item = STATE.locks[rc] ? "char:" + STATE.locks[rc] : "";'
new_rec_pick = '''            if (!STATE.item || !STATE.item.startsWith("lib:")) {
                STATE.item = STATE.locks[rc] ? "char:" + STATE.locks[rc] : "";
            }'''
assert old_rec_pick in text, "missing recommend_char STATE.item reset"
text = text.replace(old_rec_pick, new_rec_pick, 1)

# 确认 GitHub 跳转地址锁定为 lingdongbudong/Comfyui-MOSS-Editorial
assert 'https://github.com/lingdongbudong/Comfyui-MOSS-Editorial' in text, "missing MOSS GitHub URL"

old_pv_item = '''            const o = (STATE.outfits.character || []).find((x) => x.id === STATE.item.slice(5));
            name = o ? o.zh : ""; tags = o ? o.tags : [];
        } else {
            const o = (STATE.outfits.library || []).find((x) => x.id === STATE.item.slice(4));
            name = o ? o.zh : ""; tags = o ? o.tags : [];'''
new_pv_item = '''            const o = (STATE.outfits.character || []).find((x) => x.id === STATE.item.slice(5));
            name = o ? o.zh : ""; tags = o ? (o.tags_zh?.length ? o.tags_zh : o.tags) : [];
        } else {
            const o = (STATE.outfits.library || []).find((x) => x.id === STATE.item.slice(4));
            name = o ? o.zh : ""; tags = o ? (o.tags_zh?.length ? o.tags_zh : o.tags) : [];'''
assert old_pv_item in text, "missing pv-item tags"
text = text.replace(old_pv_item, new_pv_item, 1)

# 3c. 删除侧栏旧版「画面英文（留空 = 用母题原文）」整个输入区（统一由画框文字框控制）
disp_start = '        const headRow = el("div", "display:flex;align-items:center;justify-content:space-between;gap:8px");'
disp_end = '            "填写后替换画面里的文字，位置 / 字体 / 材质描述保持不变；母题原本无文字时会新增一行排印。"));'
d1 = text.find(disp_start)
d2 = text.find(disp_end)
assert d1 != -1 and d2 != -1 and d2 > d1, "missing side display text block"
text = text[:d1] + '        /* 画面文字统一由「④ 画框布局」中的文字框控制 */\n' + text[d2 + len(disp_end):]

# 4. syncStateFromNode 同步 输出模式、画框布局数据 与 姿势参考
old_sync_fn = '    STATE.motifPool = getW(node, "场景随机池")?.value || "关闭";\n}'
new_sync_fn = '''    STATE.motifPool = getW(node, "场景随机池")?.value || "关闭";
    STATE.artStyle = getW(node, "画面风格")?.value || "跟随母题（默认）";
    syncLayoutFromNode(STATE, node, getW);
    syncPoseFromNode(STATE, node, getW);
}'''
assert old_sync_fn in text, "missing syncStateFromNode end"
text = text.replace(old_sync_fn, new_sync_fn, 1)

# 5. 页签行增加「④ 画框布局」与「⑤ 姿势参考」，以及「🎨 画面风格」9 档切换器
old_tab = '<button class="mossed-tab" data-tab="motif">③ 场景</button>'
new_tab = '''<button class="mossed-tab" data-tab="motif">③ 场景</button>
        <button class="mossed-tab" data-tab="layout">④ 画框布局</button>
        <button class="mossed-tab" data-tab="pose">⑤ 姿势参考</button>'''
assert old_tab in text, "missing motif tab"
text = text.replace(old_tab, new_tab, 1)

old_chk_btn = '''        <button class="mossed-chkbtn" id="mossed-chk"
                title="比对节点角色、图里的角色 LoRA 与触发词是否同一个人；随机池开着也会提醒">🔍 角色自检</button>'''
new_chk_btn = '''        <select id="mossed-artstyle" title="画面风格控制：支持真人 Cosplay 写实摄影、2.5D CG、各类动漫插画或完全交给外部风格 LoRA">
          <option value="跟随母题（默认）">🎨 风格：跟随母题</option>
          <option value="真人 Cosplay · 写实摄影">📷 真人 Cosplay · 写实摄影</option>
          <option value="日系胶片 · 氛围 Cosplay">🎞 日系胶片 · 氛围 Cosplay</option>
          <option value="2.5D 精美 CG / 手办质感">✨ 2.5D 精美 CG / 手办质感</option>
          <option value="精致赛璐珞 · 剧场版动漫">🎬 精致赛璐珞 · 剧场版动漫</option>
          <option value="高光厚涂 · 现代二次元">🖌 高光厚涂 · 现代二次元</option>
          <option value="90年代复古动画">📼 90年代复古动画</option>
          <option value="水彩 / 油画艺术插画">🎨 水彩 / 油画艺术插画</option>
          <option value="交给风格 LoRA（不抢画风）">🔌 交给风格 LoRA（不抢画风）</option>
        </select>'''
assert old_chk_btn in text, "missing chk btn"
text = text.replace(old_chk_btn, new_chk_btn, 1)

old_chk_ev = '    panel.querySelector("#mossed-chk").onclick = () => runCharCheck();'
new_chk_ev = '''    /* 已取消「角色自检」按钮，替换为画面风格选择器 */
    const artSel = panel.querySelector("#mossed-artstyle");
    if (artSel) {
        artSel.onchange = () => {
            STATE.artStyle = artSel.value || "跟随母题（默认）";
            if (CUR) {
                setW(CUR, "画面风格", STATE.artStyle);
                CUR.__mossedRefreshSum?.();
                app.graph.setDirtyCanvas(true, true);
            }
            const layoutInvalidated = invalidateLayoutOnSelect(STATE, CUR, getW);
            if (layoutInvalidated && STATE.tab === "layout") renderPage();
            if (STATE.artStyle.includes("Cosplay")) {
                PANEL.stat(`💡 已切「${STATE.artStyle}」：建议先在 LoRA 管理器中关闭二次元画风 LoRA（保留 8 步加速即可）`);
            } else if (STATE.artStyle.includes("LoRA")) {
                PANEL.stat("✓ 已切「交给风格 LoRA」：提示词已清空画风词，100% 由外部风格 LoRA 主导");
            } else {
                PANEL.stat("✓ 画面风格 → " + STATE.artStyle);
            }
        };
    }'''
assert old_chk_ev in text, "missing chk ev"
text = text.replace(old_chk_ev, new_chk_ev, 1)

old_lora_sync = '    const wrap = PANEL.panel.querySelector("#mossed-lorawrap");'
new_lora_sync = '''    const artSelSync = PANEL.panel.querySelector("#mossed-artstyle");
    if (artSelSync) artSelSync.value = STATE.artStyle || "跟随母题（默认）";
    const wrap = PANEL.panel.querySelector("#mossed-lorawrap");'''
assert old_lora_sync in text, "missing lora sync"
text = text.replace(old_lora_sync, new_lora_sync, 1)

# 6. renderPage 支持 layout 与 pose 页签（使用 pageEl() 作为容器）
old_rp = '    if (STATE.tab === "costume") return renderCostumePage();\n    return renderMotifPage();'
new_rp = '''    if (STATE.tab === "costume") return renderCostumePage();
    if (STATE.tab === "layout") {
        const body = pageEl();
        body.style.overflow = "hidden";
        return renderLayoutTab({ body, STATE, MAN, CUR, PANEL, api, app, getW, doGenerate });
    }
    if (STATE.tab === "pose") {
        const body = pageEl();
        body.style.overflow = "hidden";
        return renderPoseTab({ body, STATE, CUR, PANEL, api, app, getW, renderSide, invalidateLayoutOnSelect });
    }
    return renderMotifPage();'''
assert old_rp in text, "missing renderPage"
text = text.replace(old_rp, new_rp, 1)

# 7. doGenerate 改用 POST /mossed/build，带上 output_mode 与 custom_layout
old_gen_start = '        const q = new URLSearchParams({'
old_gen_end = '        const r = await api.fetchApi("/mossed/build?" + q.toString());'
i1 = text.find(old_gen_start)
i2 = text.find(old_gen_end)
assert i1 != -1 and i2 != -1 and i2 > i1, "missing doGenerate fetch"
new_gen_block = '''        const payload = {
            motif: STATE.motif,
            char: STATE.char,
            aspect: STATE.aspect,
            costume: STATE.costume,
            item: STATE.item,
            display: STATE.displayText,
            notext: STATE.noText ? "1" : "",
            lora: STATE.lora ? "1" : "",
            hairlock: STATE.hairlock ? "1" : "",
            output_mode: STATE.outputMode || "MOSS画框JSON",
            custom_layout: (STATE.layoutData && STATE.layoutDirty) ? JSON.stringify(STATE.layoutData) : "",
            pose_id: STATE.poseId || "",
            pose_mode: STATE.poseMode || "精准深度",
            art_style: STATE.artStyle || "跟随母题（默认）",
        };
        const r = await api.fetchApi("/mossed/build", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });'''
text = text[:i1] + new_gen_block + text[i2 + len(old_gen_end):]

# 7b. applySelect 切换角色 / 服装 / 单品 / 母题 / 画幅 / LORA 时自动清空旧画框缓存，并在画框页实时重绘
old_apply = '    STATE.edited = false;'
new_apply = '''    STATE.edited = false;
    const layoutInvalidated = invalidateLayoutOnSelect(STATE, CUR, getW);
    if (layoutInvalidated && STATE.tab === "layout") {
        renderPage();
    }'''
assert old_apply in text, "missing applySelect STATE.edited"
text = text.replace(old_apply, new_apply, 1)

# 7c. 选择姿势深度图后，右侧固定预览栏的「场景」卡片自动让路，显示深度图 + 一键恢复母题按钮
old_mo = '    const mo = p.querySelector("#mossed-pv-mo");\n    mo.innerHTML = "";\n    const m = MAN.motifs.find((x) => x.id === STATE.motif);'
new_mo = '''    const mo = p.querySelector("#mossed-pv-mo");
    mo.innerHTML = "";
    if ((STATE.poseId || "").trim()) {
        const im = el("img", "");
        im.className = "mossed-simg";
        im.style.aspectRatio = (STATE.aspect || "9:16").replace(":", " / ");
        im.style.objectFit = "contain";
        im.style.background = "#050608";
        im.src = typeof api?.apiURL === "function"
            ? api.apiURL(`/mossed/pose/img/full/${encodeURIComponent(STATE.poseId)}`)
            : `/mossed/pose/img/full/${encodeURIComponent(STATE.poseId)}`;
        mo.appendChild(im);
        const pm = STATE.poseMode || "精准深度";
        const pmTxt = pm === "仅转画框"
            ? "仅转画框 · 不锁身材（深度强度 0）"
            : (pm === "宽松深度"
                ? `宽松深度 · 强度 ${Number(STATE.poseStrength ?? 0.85).toFixed(2)}`
                : `精准深度 · 强度 ${Number(STATE.poseStrength ?? 0.85).toFixed(2)}`);
        mo.appendChild(el("div", "ttl", pm === "仅转画框" ? "姿势转画框（不锁身材）" : "姿势深度图（母题已让路）"));
        mo.appendChild(el("div", "mossed-en", STATE.poseId));
        mo.appendChild(el("div", "mossed-meta",
            `${pmTxt}　·　${STATE.poseAlign ? "对齐人物框" : "全画布居中"}`));
        const clr = el("button", "mossed-topbtn", "✕ 取消姿势 · 恢复母题场景");
        clr.style.cssText = "margin-top:6px;width:100%;color:#e06c75;border-color:rgba(224,108,117,.45)";
        clr.onclick = () => {
            STATE.poseId = "";
            writePoseToNode(STATE, CUR, getW, app);
            invalidateLayoutOnSelect(STATE, CUR, getW);
            renderSide();
            if (STATE.tab === "layout" || STATE.tab === "pose") renderPage();
            PANEL.stat("✓ 已取消姿势深度图，已恢复母题场景");
        };
        mo.appendChild(clr);
        renderAspects();
        return;
    }
    const m = MAN.motifs.find((x) => x.id === STATE.motif);'''
assert old_mo in text, "missing renderSide #mossed-pv-mo"
text = text.replace(old_mo, new_mo, 1)

# 8. 兼容同步用户 MOSS 工作流里的 ResolutionSelector 节点画幅
old_sync = '''function syncAspect(aspect) {
    const nodes = (app.graph?._nodes || []).filter((n) => n.type === "XB_ImageParamsMaster");
    if (nodes.length === 0) return "未找到「图片参数大全」节点";'''
new_sync = '''function syncAspect(aspect) {
    const resNodes = (app.graph?._nodes || []).filter((n) => n.type === "ResolutionSelector");
    if (resNodes.length === 1) {
        const wAsp = getW(resNodes[0], "aspect_ratio");
        if (wAsp && Array.isArray(wAsp.options?.values)) {
            const hit = wAsp.options.values.find((v) => String(v).startsWith(aspect + " ") || String(v) === aspect);
            if (hit) {
                wAsp.value = hit;
                wAsp.callback?.(hit);
                app.graph.setDirtyCanvas(true, true);
                return `画幅已同步到 ResolutionSelector → ${aspect}`;
            }
        }
    }
    const nodes = (app.graph?._nodes || []).filter((n) => n.type === "XB_ImageParamsMaster");
    if (nodes.length === 0) return resNodes.length ? `画幅 → ${aspect}` : "未找到画幅参数节点";'''
assert old_sync in text, "missing syncAspect"
text = text.replace(old_sync, new_sync, 1)

os.makedirs(os.path.dirname(DST), exist_ok=True)
with open(DST, "w", encoding="utf-8") as fh:
    fh.write(text)
print(f"Wrote {DST} ({len(text)} chars)")
