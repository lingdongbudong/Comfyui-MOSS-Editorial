/* =============================================================================
 * Comfyui-MOSS-Editorial · 「④ 画框布局」可视化中文 BBOX 编辑器
 *
 * 功能：
 *   1. 自动拉取 /mossed/layout，将当前选中的母题 + 角色 + 中文映射服装融合进画框；
 *   2. 左侧等比画布支持半透明母题参考底图、鼠标拖拽移动、右下角拉角缩放；
 *   3. 右侧支持中文二次编辑全局描述（summary）与任意单框的标签类型/中文描述/画面文字；
 *   4. 所有修改实时写回节点隐藏控件「画框布局数据」与「输出模式」，保存工作流不丢失。
 * ========================================================================== */

const LABEL_META = {
    character: { zh: "人物", color: "#4da3ff", bg: "rgba(77,163,255,0.18)" },
    object:    { zh: "物体/背景", color: "#3ecf8e", bg: "rgba(62,207,142,0.16)" },
    text:      { zh: "画面文字", color: "#f5a623", bg: "rgba(245,166,35,0.22)" },
};

const ASPECT_RATIO_NUM = {
    "9:16": 9 / 16, "2:3": 2 / 3, "3:4": 3 / 4, "4:5": 4 / 5,
    "1:1": 1, "4:3": 4 / 3, "3:2": 3 / 2, "16:9": 16 / 9,
};

let _styleInjected = false;
function ensureLayoutStyles() {
    if (_styleInjected) return;
    _styleInjected = true;
    const st = document.createElement("style");
    st.id = "mossed-layout-style";
    st.textContent = `
    .ml-wrap{display:flex;flex-direction:column;height:100%;min-height:0;gap:10px;padding:10px 14px;box-sizing:border-box;color:var(--k2-text,#e6e8ef)}
    .ml-bar{display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:8px 10px;background:var(--k2-surface,#1d1f26);border:1px solid var(--k2-line,#2e313c);border-radius:10px}
    .ml-bar select,.ml-bar button{background:var(--k2-surface2,#262933);color:var(--k2-text,#e6e8ef);border:1px solid var(--k2-line2,#3c404e);border-radius:7px;padding:5px 10px;font-size:12.5px;cursor:pointer}
    .ml-bar button:hover{background:var(--k2-hover,#323746);border-color:var(--k2-hoverline,#5a6178)}
    .ml-bar button.primary{background:var(--k2-accent,#235789);border-color:var(--k2-accent2,#3a7ec2);color:#fff}
    .ml-bar button.primary:hover{filter:brightness(1.08)}
    .ml-bar button.run{background:#1f6f4a;border-color:#2ea06a;color:#fff}
    .ml-bar button.run:hover{background:#26875a}
    .ml-bar button.danger{background:rgba(196,60,70,.18);border-color:rgba(196,60,70,.52);color:#e06c75}
    .ml-bar button.danger:hover{background:rgba(196,60,70,.28)}
    .ml-bar .ml-chk{display:inline-flex;align-items:center;gap:4px;font-size:12.5px;color:var(--k2-text2,#c7cbd6);cursor:pointer;user-select:none}
    .ml-bar .ml-tag{font-size:12px;color:var(--k2-dim,#9aa1b2);margin-left:auto}
    .ml-body{display:flex;flex:1;min-height:0;gap:14px;overflow:hidden}
    .ml-stage-col{flex:0 0 46%;display:flex;flex-direction:column;align-items:center;justify-content:center;background:var(--k2-bg2,#111216);border:1px solid var(--k2-line,#2a2d37);border-radius:10px;padding:12px;overflow:hidden;position:relative}
    .ml-stage{position:relative;background:#16181f;border:1px solid var(--k2-line2,#454a5c);box-shadow:0 10px 28px rgba(0,0,0,.35);user-select:none;overflow:hidden}
    .ml-bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.42;pointer-events:none}
    .ml-box{position:absolute;box-sizing:border-box;border:2px solid #4da3ff;background:rgba(77,163,255,.16);cursor:move;transition:box-shadow .12s}
    .ml-box.sel{box-shadow:0 0 0 2px #fff, 0 0 14px rgba(255,255,255,.45);z-index:20}
    .ml-box-hd{position:absolute;top:0;left:0;max-width:100%;padding:1px 6px;font-size:11px;font-weight:600;color:#fff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;pointer-events:none;border-bottom-right-radius:5px}
    .ml-box-txt{position:absolute;left:4px;right:4px;top:20px;bottom:8px;font-size:11px;line-height:1.35;color:rgba(255,255,255,.92);overflow:hidden;text-shadow:0 1px 3px rgba(0,0,0,.95);pointer-events:none;word-break:break-word}
    .ml-handle{position:absolute;right:-5px;bottom:-5px;width:12px;height:12px;background:#fff;border:2px solid #16171b;border-radius:3px;cursor:nwse-resize;z-index:30}
    .ml-edit-col{flex:1;display:flex;flex-direction:column;gap:10px;overflow-y:auto;padding-right:4px}
    .ml-card{background:var(--k2-surface,#1b1d24);border:1px solid var(--k2-line,#2d303b);border-radius:10px;padding:10px 12px;display:flex;flex-direction:column;gap:8px}
    .ml-card h4{margin:0;font-size:13px;font-weight:600;color:var(--k2-text,#dce1ec);display:flex;align-items:center;justify-content:space-between}
    .ml-card textarea,.ml-card input[type="text"],.ml-card select{width:100%;box-sizing:border-box;background:var(--k2-bg2,#121318);color:var(--k2-text,#eceff6);border:1px solid var(--k2-line2,#353947);border-radius:7px;padding:7px 9px;font-size:12.5px;font-family:inherit;line-height:1.45}
    .ml-card textarea:focus,.ml-card input:focus,.ml-card select:focus{outline:none;border-color:var(--k2-accent2,#4da3ff)}
    .ml-list{display:flex;flex-wrap:wrap;gap:6px}
    .ml-pill{padding:4px 9px;border-radius:6px;font-size:12px;cursor:pointer;border:1px solid var(--k2-line2,#363a47);background:var(--k2-surface2,#22252f);color:var(--k2-text2,#cfd4e0)}
    .ml-pill:hover{background:var(--k2-hover,#2a2e3a);color:var(--k2-text,#fff)}
    .ml-pill.sel{background:var(--k2-on,#22303a);border-color:var(--k2-accent,#4da3ff);color:var(--k2-text,#fff);font-weight:600}
    .ml-coords{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;font-size:11.5px;color:var(--k2-dim,#9da4b5)}
    .ml-coords label{display:flex;flex-direction:column;gap:2px}
    .ml-coords input{width:100%;box-sizing:border-box;background:var(--k2-bg2,#121318);color:var(--k2-text,#e6e8ef);border:1px solid var(--k2-line2,#353947);border-radius:5px;padding:3px 6px;font-size:12px}
    .ml-hint{font-size:11.5px;color:var(--k2-dim,#8e95a6)}
    `;
    document.head.appendChild(st);
}

export function makeLayoutContextKey(STATE) {
    return [
        STATE.motif || "",
        STATE.char || "",
        STATE.aspect || "",
        STATE.costume || "",
        STATE.item || "",
        STATE.lora ? 1 : 0,
        STATE.poseId || "",
        STATE.poseMode || "精准深度",
        STATE.artStyle || "跟随母题（默认）",
    ].join("|");
}

export function invalidateLayoutOnSelect(STATE, node, getW) {
    const curKey = makeLayoutContextKey(STATE);
    if (STATE.layoutKey && STATE.layoutKey === curKey) return false;
    STATE.layoutData = null;
    STATE.layoutDirty = false;
    STATE.layoutKey = "";
    STATE.layoutSelIdx = 0;
    const wl = node ? getW(node, "画框布局数据") : null;
    if (wl && wl.value) {
        wl.value = "";
        wl.callback?.("");
    }
    return true;
}

export function syncLayoutFromNode(STATE, node, getW) {
    STATE.outputMode = getW(node, "输出模式")?.value || "MOSS画框JSON";
    const curKey = makeLayoutContextKey(STATE);
    const raw = (getW(node, "画框布局数据")?.value || "").trim();
    if (raw) {
        try {
            const parsed = JSON.parse(raw);
            if (parsed && Array.isArray(parsed.items)) {
                const savedKey = parsed._ctx_key || "";
                // 仅当保存的画框与当前角色/服装/母题一致时才复用，否则自动刷新
                if (!savedKey || savedKey === curKey) {
                    STATE.layoutData = parsed;
                    STATE.layoutDirty = true;
                    STATE.layoutKey = curKey;
                    return;
                }
            }
        } catch (e) { /* 忽略损坏 JSON */ }
    }
    STATE.layoutData = null;
    STATE.layoutDirty = false;
    STATE.layoutKey = "";
}

export function writeLayoutToNode(STATE, node, getW, app) {
    if (!node) return;
    const wm = getW(node, "输出模式");
    if (wm) {
        wm.value = STATE.outputMode || "MOSS画框JSON";
        wm.callback?.(wm.value);
    }
    const wl = getW(node, "画框布局数据");
    if (wl) {
        if (STATE.layoutData && STATE.layoutDirty) {
            STATE.layoutData._ctx_key = makeLayoutContextKey(STATE);
            STATE.layoutData._ctx = {
                motif: STATE.motif || "",
                char: STATE.char || "",
                costume: STATE.costume || "",
                item: STATE.item || "",
                lora: !!STATE.lora,
            };
            wl.value = JSON.stringify(STATE.layoutData);
        } else {
            wl.value = "";
        }
        wl.callback?.(wl.value);
    }
    node.__mossedRefreshSum?.();
    app?.graph?.setDirtyCanvas(true, true);
}

export async function fetchFusedLayout(STATE, api, force = false) {
    const curKey = makeLayoutContextKey(STATE);
    // 只要角色 / 服装 / 单品 / 母题 / 画幅 / LORA 任一发生变化，立即自动重新融合刷新画框
    if (!force && STATE.layoutData && STATE.layoutKey === curKey) {
        return STATE.layoutData;
    }
    const q = new URLSearchParams({
        motif: STATE.motif || "",
        char: STATE.char || "miku",
        aspect: STATE.aspect || "9:16",
        costume: STATE.costume || "auto",
        item: STATE.item || "",
        lora: STATE.lora ? "1" : "",
        pose_id: STATE.poseId || "",
        pose_mode: STATE.poseMode || "精准深度",
        art_style: STATE.artStyle || "跟随母题（默认）",
    });
    const r = await api.fetchApi("/mossed/layout?" + q.toString());
    const d = await r.json();
    if (!d.ok) throw new Error(d.error || "融合画框失败");
    let lay = d.layout;
    // 前端兜底：若选了姿势深度图但 ComfyUI 后台尚未重启（旧后端未做姿势让路），前端主动剔除旧母题多余道具框并清理母题原姿势
    if ((STATE.poseId || "").trim() && !(d.log || []).some((x) => /(姿势让路|宽松深度|姿势转画框)/.test(String(x)))) {
        const oldChar = (lay?.items || []).find((it) => it.label === "character");
        let charCap = (oldChar?.caption || "").split("。")[0] + "。";
        const outfitIdx = (oldChar?.caption || "").search(/(全身精准穿着|上半身精准穿着|身穿)/);
        const outfitPart = outfitIdx >= 0 ? (oldChar.caption.slice(outfitIdx)) : "";
        lay = {
            ...lay,
            summary: `日式剧场版动漫插画，细腻赛璐珞上色与通透光影。${STATE.aspect || "9:16"} 构图，严格遵循参考深度图的人物姿势、镜头视角与空间透视关系，柔和主光从侧上方照亮人物与服装，搭配简洁干净的氛围背景。`,
            items: [
                {
                    id: "pose_char",
                    label: "character",
                    caption: `${charCap} 严格遵循参考深度图的肢体姿势与镜头视角，自然舒展发丝与衣摆。 ${outfitPart}`.trim(),
                    bbox: [0.06, 0.14, 0.96, 0.86],
                },
            ],
        };
    }
    STATE.layoutData = lay;
    STATE.layoutWidth = d.width;
    STATE.layoutHeight = d.height;
    STATE.layoutKey = curKey;
    STATE.layoutDirty = false;
    STATE.layoutSelIdx = 0;
    return STATE.layoutData;
}

export async function renderLayoutTab({ body, STATE, MAN, CUR, PANEL, api, app, getW, doGenerate }) {
    ensureLayoutStyles();
    body.innerHTML = `<div class="ml-wrap"><div class="ml-hint">正在融合母题与人物服装画框…</div></div>`;

    try {
        await fetchFusedLayout(STATE, api, false);
    } catch (e) {
        body.innerHTML = `<div class="ml-wrap"><div class="ml-hint" style="color:#ff8a8a">加载画框失败：${e.message || e}</div></div>`;
        return;
    }

    const data = STATE.layoutData;
    if (!data || !Array.isArray(data.items)) return;
    if (STATE.layoutSelIdx >= data.items.length) STATE.layoutSelIdx = Math.max(0, data.items.length - 1);
    if (STATE.layoutShowBg === undefined) STATE.layoutShowBg = true;

    const hasPose = !!(STATE.poseId || "").trim();
    const motifObj = (MAN?.motifs || []).find((m) => m.id === STATE.motif);
    const motifThumbUrl = motifObj?.thumb ? `/mossed/thumb/${motifObj.thumb}?v=${motifObj.v || 0}` : "";
    let poseBgUrl = "";
    const contextChanged = STATE.layoutDirty && STATE.layoutKey !== makeLayoutContextKey(STATE);

    const wrap = document.createElement("div");
    wrap.className = "ml-wrap";

    // 顶部工具栏
    const bar = document.createElement("div");
    bar.className = "ml-bar";
    bar.innerHTML = `
      <label style="font-size:12.5px;color:#cfd4e0">输出模式：</label>
      <select id="ml-mode">
        <option value="MOSS画框JSON">MOSS画框JSON（画框生效）</option>
        <option value="中文自然语言">中文自然语言</option>
      </select>
      <button id="ml-refuse" class="primary" title="按当前选中的角色、服装与母题/姿势重新融合生成中文画框">🔄 重新融合</button>
      <button id="ml-add-char">+ 人物框</button>
      <button id="ml-add-obj">+ 物体/背景框</button>
      <button id="ml-add-txt">+ 文字框</button>
      <button id="ml-del" class="danger">🗑 删除选中框</button>
      <label class="ml-chk"><input type="checkbox" id="ml-bg-chk" ${STATE.layoutShowBg ? "checked" : ""}/> ${hasPose ? "姿势深度底图" : "母题底图"}</label>
      <button id="ml-save" class="primary">💾 写回节点</button>
      <button id="ml-run" class="run" title="写回节点并立即提交 ComfyUI 生成图片">▶ 保存并出图</button>
      <span class="ml-tag" id="ml-status">${hasPose ? `深度图生效中（母题已让路 · ${STATE.poseId}）` : (STATE.layoutDirty ? (contextChanged ? "⚠ 角色/母题已变，可点「重新融合」" : "✎ 已手动编辑") : "✓ 已自动融合")}</span>
    `;
    bar.querySelector("#ml-mode").value = STATE.outputMode || "MOSS画框JSON";
    wrap.appendChild(bar);

    // 主体双栏
    const main = document.createElement("div");
    main.className = "ml-body";

    const stageCol = document.createElement("div");
    stageCol.className = "ml-stage-col";
    const stage = document.createElement("div");
    stage.className = "ml-stage";
    stageCol.appendChild(stage);

    const editCol = document.createElement("div");
    editCol.className = "ml-edit-col";
    main.appendChild(stageCol);
    main.appendChild(editCol);
    wrap.appendChild(main);

    body.innerHTML = "";
    body.appendChild(wrap);

    function markDirty(msg) {
        STATE.layoutDirty = true;
        STATE.layoutKey = makeLayoutContextKey(STATE);
        writeLayoutToNode(STATE, CUR, getW, app);
        const stEl = bar.querySelector("#ml-status");
        if (stEl) stEl.textContent = msg || "✎ 已编辑并写回节点";
        PANEL?.stat(msg || "画框已更新并写回节点");
    }

    function layoutStageSize() {
        const ratio = ASPECT_RATIO_NUM[STATE.aspect] || (9 / 16);
        const maxW = Math.max(240, stageCol.clientWidth - 28);
        const maxH = Math.max(300, stageCol.clientHeight - 28);
        let w = maxW;
        let h = w / ratio;
        if (h > maxH) {
            h = maxH;
            w = h * ratio;
        }
        stage.style.width = Math.round(w) + "px";
        stage.style.height = Math.round(h) + "px";
    }

    async function refreshPoseBg() {
        if (!hasPose) return;
        try {
            const r = await api.fetchApi("/mossed/pose/preview", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    pose_id: STATE.poseId,
                    pose_mode: STATE.poseMode || "精准深度",
                    aspect: STATE.aspect || "9:16",
                    align: STATE.poseAlign !== false,
                    motif: STATE.motif || "",
                    layout: data,
                }),
            });
            if (!r.ok) return;
            const blob = await r.blob();
            if (poseBgUrl) URL.revokeObjectURL(poseBgUrl);
            poseBgUrl = URL.createObjectURL(blob);
            const bgEl = stage.querySelector("img.ml-bg");
            if (bgEl) bgEl.src = poseBgUrl;
        } catch (e) { /* 忽略预览异常 */ }
    }

    function paintStage() {
        layoutStageSize();
        stage.innerHTML = "";
        if (STATE.layoutShowBg) {
            const bgSrc = hasPose
                ? (poseBgUrl || (typeof api?.apiURL === "function"
                    ? api.apiURL(`/mossed/pose/img/full/${encodeURIComponent(STATE.poseId)}`)
                    : `/mossed/pose/img/full/${encodeURIComponent(STATE.poseId)}`))
                : motifThumbUrl;
            if (bgSrc) {
                const img = document.createElement("img");
                img.className = "ml-bg";
                if (hasPose) {
                    img.style.opacity = "0.78";
                    img.style.objectFit = "contain";
                    img.style.background = "#050608";
                }
                img.src = bgSrc;
                stage.appendChild(img);
            }
        }

        data.items.forEach((it, idx) => {
            const meta = LABEL_META[it.label] || LABEL_META.object;
            const [y1, x1, y2, x2] = it.bbox;
            const box = document.createElement("div");
            box.className = "ml-box" + (idx === STATE.layoutSelIdx ? " sel" : "");
            box.style.left = (x1 * 100) + "%";
            box.style.top = (y1 * 100) + "%";
            box.style.width = Math.max(2, (x2 - x1) * 100) + "%";
            box.style.height = Math.max(2, (y2 - y1) * 100) + "%";
            box.style.borderColor = meta.color;
            box.style.background = meta.bg;

            const hd = document.createElement("div");
            hd.className = "ml-box-hd";
            hd.style.background = meta.color;
            hd.textContent = `#${idx + 1} ${meta.zh}` + (it.label === "text" && it.text ? `「${it.text}」` : "");
            box.appendChild(hd);

            const txt = document.createElement("div");
            txt.className = "ml-box-txt";
            txt.textContent = it.caption || "";
            box.appendChild(txt);

            const handle = document.createElement("div");
            handle.className = "ml-handle";
            box.appendChild(handle);

            // 鼠标拖拽移动 / 缩放
            box.addEventListener("mousedown", (ev) => {
                ev.stopPropagation();
                const isResize = ev.target === handle;
                STATE.layoutSelIdx = idx;
                paintStage();
                paintEditor();

                const rect = stage.getBoundingClientRect();
                const startX = ev.clientX;
                const startY = ev.clientY;
                const orig = [...it.bbox];

                const onMove = (mv) => {
                    const dx = (mv.clientX - startX) / rect.width;
                    const dy = (mv.clientY - startY) / rect.height;
                    if (isResize) {
                        it.bbox[2] = +Math.max(orig[0] + 0.04, Math.min(1, orig[2] + dy)).toFixed(4);
                        it.bbox[3] = +Math.max(orig[1] + 0.04, Math.min(1, orig[3] + dx)).toFixed(4);
                    } else {
                        const bw = orig[3] - orig[1];
                        const bh = orig[2] - orig[0];
                        let nx1 = Math.max(0, Math.min(1 - bw, orig[1] + dx));
                        let ny1 = Math.max(0, Math.min(1 - bh, orig[0] + dy));
                        it.bbox = [+ny1.toFixed(4), +nx1.toFixed(4), +(ny1 + bh).toFixed(4), +(nx1 + bw).toFixed(4)];
                    }
                    paintStage();
                };
                const onUp = () => {
                    window.removeEventListener("mousemove", onMove);
                    window.removeEventListener("mouseup", onUp);
                    paintEditor();
                    markDirty(`✎ 已调整 #${idx + 1} 框位置并写回节点`);
                    if (hasPose && it.label === "character") refreshPoseBg();
                };
                window.addEventListener("mousemove", onMove);
                window.addEventListener("mouseup", onUp);
            });

            stage.appendChild(box);
        });
    }

    function paintEditor() {
        editCol.innerHTML = "";

        // 1. 全局场景与画风
        const sumCard = document.createElement("div");
        sumCard.className = "ml-card";
        sumCard.innerHTML = `
          <h4>全局场景与光影描述（summary.caption）<span class="ml-hint">可自由修改中文</span></h4>
          <textarea id="ml-summary" rows="4"></textarea>
        `;
        const sumTa = sumCard.querySelector("#ml-summary");
        sumTa.value = data.summary || "";
        sumTa.addEventListener("input", () => {
            data.summary = sumTa.value;
            markDirty("✎ 已修改全局场景描述并写回节点");
        });
        editCol.appendChild(sumCard);

        // 2. 画框列表切换
        const listCard = document.createElement("div");
        listCard.className = "ml-card";
        listCard.innerHTML = `<h4>画框图层（共 ${data.items.length} 个，点击选中编辑）</h4><div class="ml-list"></div>`;
        const listEl = listCard.querySelector(".ml-list");
        data.items.forEach((it, idx) => {
            const meta = LABEL_META[it.label] || LABEL_META.object;
            const pill = document.createElement("button");
            pill.className = "ml-pill" + (idx === STATE.layoutSelIdx ? " sel" : "");
            pill.style.borderLeft = `4px solid ${meta.color}`;
            pill.textContent = `#${idx + 1} ${meta.zh}` + (it.label === "text" && it.text ? `「${it.text}」` : "");
            pill.addEventListener("click", () => {
                STATE.layoutSelIdx = idx;
                paintStage();
                paintEditor();
            });
            listEl.appendChild(pill);
        });
        editCol.appendChild(listCard);

        // 3. 当前选中框详情编辑
        const cur = data.items[STATE.layoutSelIdx];
        if (cur) {
            const itemCard = document.createElement("div");
            itemCard.className = "ml-card";
            itemCard.innerHTML = `
              <h4>编辑选中框 #${STATE.layoutSelIdx + 1}</h4>
              <div style="display:flex;gap:8px;align-items:center">
                <span class="ml-hint" style="white-space:nowrap">类型：</span>
                <select id="ml-it-label" style="width:auto">
                  <option value="character">character（人物与服装）</option>
                  <option value="object">object（物体与背景）</option>
                  <option value="text">text（精准画面文字）</option>
                </select>
              </div>
              <div id="ml-it-text-wrap" style="display:${cur.label === "text" ? "block" : "none"}">
                <div class="ml-hint" style="margin-bottom:4px">画面精准渲染文字（text）：</div>
                <input type="text" id="ml-it-text" placeholder="输入要在画框内精准呈现的中文或英文文字"/>
              </div>
              <div>
                <div class="ml-hint" style="margin-bottom:4px">区域中文内容描述（人物名与作品 IP 可保留英文）：</div>
                <textarea id="ml-it-cap" rows="5"></textarea>
              </div>
              <div class="ml-coords">
                <label>上边 Y1 (%)<input type="number" id="ml-c0" min="0" max="100" step="1"/></label>
                <label>左边 X1 (%)<input type="number" id="ml-c1" min="0" max="100" step="1"/></label>
                <label>下边 Y2 (%)<input type="number" id="ml-c2" min="0" max="100" step="1"/></label>
                <label>右边 X2 (%)<input type="number" id="ml-c3" min="0" max="100" step="1"/></label>
              </div>
            `;
            const selLabel = itemCard.querySelector("#ml-it-label");
            const txtWrap = itemCard.querySelector("#ml-it-text-wrap");
            const txtIn = itemCard.querySelector("#ml-it-text");
            const capTa = itemCard.querySelector("#ml-it-cap");
            selLabel.value = cur.label || "object";
            txtIn.value = cur.text || "";
            capTa.value = cur.caption || "";

            [0, 1, 2, 3].forEach((i) => {
                const ci = itemCard.querySelector("#ml-c" + i);
                ci.value = Math.round((cur.bbox[i] || 0) * 100);
                ci.addEventListener("change", () => {
                    cur.bbox[i] = +Math.max(0, Math.min(1, (parseFloat(ci.value) || 0) / 100)).toFixed(4);
                    paintStage();
                    markDirty(`✎ 已微调 #${STATE.layoutSelIdx + 1} 框坐标`);
                });
            });

            selLabel.addEventListener("change", () => {
                cur.label = selLabel.value;
                txtWrap.style.display = cur.label === "text" ? "block" : "none";
                if (cur.label === "text" && cur.text === undefined) cur.text = "";
                paintStage();
                paintEditor();
                markDirty(`✎ 已更改 #${STATE.layoutSelIdx + 1} 框类型`);
            });
            txtIn.addEventListener("input", () => {
                cur.text = txtIn.value;
                paintStage();
                markDirty(`✎ 已更新文字框内容`);
            });
            capTa.addEventListener("input", () => {
                cur.caption = capTa.value;
                paintStage();
                markDirty(`✎ 已修改 #${STATE.layoutSelIdx + 1} 框中文描述`);
            });
            editCol.appendChild(itemCard);
        }
    }

    // 绑定工具栏按钮事件
    bar.querySelector("#ml-mode").addEventListener("change", (ev) => {
        STATE.outputMode = ev.target.value;
        writeLayoutToNode(STATE, CUR, getW, app);
        PANEL?.stat(`输出模式已切换为：${STATE.outputMode}`);
    });
    bar.querySelector("#ml-bg-chk").addEventListener("change", (ev) => {
        STATE.layoutShowBg = !!ev.target.checked;
        paintStage();
    });
    bar.querySelector("#ml-refuse").addEventListener("click", async () => {
        try {
            await fetchFusedLayout(STATE, api, true);
            writeLayoutToNode(STATE, CUR, getW, app);
            PANEL?.stat("✓ 已按当前母题、角色与中文服装重新融合画框");
            renderLayoutTab({ body, STATE, MAN, CUR, PANEL, api, app, getW, doGenerate });
        } catch (e) {
            PANEL?.stat("重新融合失败：" + (e.message || e), "warn");
        }
    });
    const addBox = (label) => {
        const n = data.items.length + 1;
        const box = {
            id: `custom_${label}_${n}`,
            label,
            caption: label === "text" ? "清晰醒目的中文排版标题，不遮挡人物面部。" : (label === "character" ? "新增人物区域描述。" : "新增前景道具或环境细节描述。"),
            bbox: label === "text" ? [0.05, 0.15, 0.17, 0.85] : [0.22, 0.22, 0.78, 0.78],
        };
        if (label === "text") box.text = "自定义标题";
        data.items.push(box);
        STATE.layoutSelIdx = data.items.length - 1;
        markDirty(`✓ 已新增 ${LABEL_META[label].zh}框`);
        paintStage();
        paintEditor();
    };
    bar.querySelector("#ml-add-char").addEventListener("click", () => addBox("character"));
    bar.querySelector("#ml-add-obj").addEventListener("click", () => addBox("object"));
    bar.querySelector("#ml-add-txt").addEventListener("click", () => addBox("text"));
    bar.querySelector("#ml-del").addEventListener("click", () => {
        if (!data.items.length) return;
        data.items.splice(STATE.layoutSelIdx, 1);
        STATE.layoutSelIdx = Math.max(0, STATE.layoutSelIdx - 1);
        markDirty("✓ 已删除选中画框");
        paintStage();
        paintEditor();
    });
    bar.querySelector("#ml-save").addEventListener("click", async () => {
        markDirty("✓ 画框编辑已写回节点");
        if (typeof doGenerate === "function") await doGenerate();
    });
    bar.querySelector("#ml-run").addEventListener("click", async () => {
        markDirty("✓ 画框已写回节点，正在提交出图…");
        if (PANEL?.mask) PANEL.mask.style.display = "none";
        if (typeof app?.queuePrompt === "function") {
            app.queuePrompt(0, 1);
        }
    });

    requestAnimationFrame(() => {
        paintStage();
        paintEditor();
        if (hasPose) refreshPoseBg();
    });
}
