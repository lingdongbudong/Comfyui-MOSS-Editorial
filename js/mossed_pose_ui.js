/* =============================================================================
 * Comfyui-MOSS-Editorial · 「⑤ 姿势参考（深度图自动对齐画框）」面板模块
 *
 * 图库来源与致谢：
 *   Gia (@giaaibusi) · POSE-DB-02 (https://ai-pose-depth-gallery.pages.dev/)
 * ========================================================================== */

let _poseStyleDone = false;
function ensurePoseStyles() {
    if (_poseStyleDone) return;
    _poseStyleDone = true;
    const st = document.createElement("style");
    st.id = "mossed-pose-style";
    st.textContent = `
    .mp-wrap{display:flex;flex-direction:column;height:100%;min-height:0;gap:8px;padding:10px 14px;box-sizing:border-box;color:var(--k2-text,#e6e8ef)}
    .mp-credit{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:6px 10px;
      background:var(--k2-soft,rgba(61,106,134,.18));border:1px solid var(--k2-accent,#3d6a86);border-radius:8px;font-size:12px;color:var(--k2-text2,#c8d8e8)}
    .mp-credit a{color:var(--k2-octext,#7cc4ff);text-decoration:none;font-weight:500}
    .mp-credit a:hover{text-decoration:underline}
    .mp-bar{display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:8px 10px;
      background:var(--k2-surface,#1d1f26);border:1px solid var(--k2-line,#2e313c);border-radius:10px}
    .mp-bar input[type="text"],.mp-bar select,.mp-bar input[type="number"]{
      background:var(--k2-bg2,#121318);color:var(--k2-text,#e6e8ef);border:1px solid var(--k2-line2,#3c404e);border-radius:7px;padding:5px 9px;font-size:12.5px}
    .mp-bar button{background:var(--k2-surface2,#262933);color:var(--k2-text,#e6e8ef);border:1px solid var(--k2-line2,#3c404e);border-radius:7px;padding:5px 10px;font-size:12.5px;cursor:pointer}
    .mp-bar button:hover{background:var(--k2-hover,#323746);border-color:var(--k2-hoverline,#5a6178)}
    .mp-bar button.danger{background:rgba(196,60,70,.18);border-color:rgba(196,60,70,.52);color:#e06c75}
    .mp-bar button.danger:hover{background:rgba(196,60,70,.28)}
    .mp-chk{display:inline-flex;align-items:center;gap:5px;font-size:12.5px;color:var(--k2-text2,#d2d6e2);cursor:pointer;user-select:none}
    .mp-chips{display:flex;flex-wrap:wrap;align-items:center;gap:5px;font-size:12px}
    .mp-chip-lbl{color:var(--k2-dim,#8c93a5);font-size:11.5px;margin-right:2px;white-space:nowrap}
    .mp-chip{padding:3px 9px;border-radius:6px;border:1px solid var(--k2-line2,#353947);background:var(--k2-surface2,#20232b);color:var(--k2-text2,#b9becb);cursor:pointer}
    .mp-chip:hover{background:var(--k2-hover,#2a2e38);color:var(--k2-text,#fff)}
    .mp-chip.on{background:var(--k2-accent,#235789);border-color:var(--k2-accent2,#4da3ff);color:#fff;font-weight:500}
    .mp-main{display:flex;flex:1;min-height:0;gap:12px;overflow:hidden}
    .mp-grid-col{flex:1;display:flex;flex-direction:column;min-height:0;overflow:hidden}
    .mp-grid{flex:1;overflow-y:auto;display:grid;grid-template-columns:repeat(auto-fill,minmax(136px,1fr));grid-auto-rows:max-content;gap:10px;padding-right:4px;align-content:start}
    .mp-card{background:var(--k2-surface,#181a20);border:1px solid var(--k2-line,#2c2f3a);border-radius:9px;overflow:hidden;cursor:pointer;display:flex;flex-direction:column;transition:border-color .12s;height:auto}
    .mp-card:hover{border-color:var(--k2-hoverline,#56627a)}
    .mp-card.on{border-color:var(--k2-accent,#4da3ff);box-shadow:0 0 0 1px var(--k2-accent,#4da3ff) inset}
    .mp-card img{width:100%;height:178px;flex:none;object-fit:contain;background:#050608;display:block}
    .mp-card .info{padding:6px 7px;font-size:11.5px;line-height:1.35;color:var(--k2-text,#d6dae5);flex:none}
    .mp-card .meta{font-size:10.5px;color:var(--k2-dim,#8e95a6);margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
    .mp-pager{display:flex;align-items:center;justify-content:center;gap:10px;padding:6px 0 0;font-size:12px;color:var(--k2-dim,#9ea5b5)}
    .mp-pager button{background:var(--k2-surface2,#242731);color:var(--k2-text,#d8dce6);border:1px solid var(--k2-line2,#3a3e4d);border-radius:6px;padding:3px 10px;cursor:pointer}
    .mp-pager button:hover:not(:disabled){background:var(--k2-hover,#2e3340)}
    .mp-pager button:disabled{opacity:.4;cursor:not-allowed}
    .mp-pv-col{flex:0 0 280px;display:flex;flex-direction:column;gap:8px;background:var(--k2-surface,#14161b);border:1px solid var(--k2-line,#2b2e39);border-radius:10px;padding:10px;overflow-y:auto}
    .mp-pv-col h4{margin:0;font-size:13px;color:var(--k2-text,#dfe3ee)}
    .mp-pv-box{width:100%;min-height:240px;background:#07080b;border:1px solid var(--k2-line2,#2f3340);border-radius:8px;display:flex;align-items:center;justify-content:center;overflow:hidden}
    .mp-pv-box img{max-width:100%;max-height:360px;object-fit:contain;display:block}
    .mp-pv-note{font-size:11.5px;line-height:1.5;color:var(--k2-dim,#99a0b2)}
    `;
    document.head.appendChild(st);
}

export function syncPoseFromNode(STATE, node, getW) {
    STATE.poseId = getW(node, "姿势参考")?.value || "";
    if (STATE.poseId) STATE.lastPoseId = STATE.poseId;
    STATE.poseMode = getW(node, "姿势模式")?.value || "精准深度";
    const al = getW(node, "姿势对齐人物框")?.value;
    STATE.poseAlign = (al === true || al === "true" || al === 1);
    const st = parseFloat(getW(node, "姿势控制强度")?.value);
    STATE.poseStrength = Number.isFinite(st) ? st : 0.85;
}

export function writePoseToNode(STATE, node, getW, app) {
    if (!node) return;
    const wp = getW(node, "姿势参考");
    if (wp) { wp.value = STATE.poseId || ""; wp.callback?.(wp.value); }
    const wm = getW(node, "姿势模式");
    if (wm) { wm.value = STATE.poseMode || "精准深度"; wm.callback?.(wm.value); }
    const wa = getW(node, "姿势对齐人物框");
    if (wa) { wa.value = !!STATE.poseAlign; wa.callback?.(wa.value); }
    const ws = getW(node, "姿势控制强度");
    if (ws) { ws.value = Number(STATE.poseStrength ?? 0.85); ws.callback?.(ws.value); }
    node.__mossedRefreshSum?.();
    app?.graph?.setDirtyCanvas(true, true);
}

export async function renderPoseTab(ctx) {
    const {
        body, STATE, CUR, PANEL, api, app, getW, renderSide,
        invalidateLayoutOnSelect, switchToPoseMode, switchToMotifMode,
    } = ctx;
    const rerender = () => renderPoseTab(ctx);
    ensurePoseStyles();
    if (STATE.poseQ === undefined) STATE.poseQ = "";
    if (STATE.poseSeries === undefined) STATE.poseSeries = "";
    if (STATE.poseAngle === undefined) STATE.poseAngle = "";
    if (STATE.poseCat === undefined) STATE.poseCat = "";
    if (STATE.poseOffset === undefined) STATE.poseOffset = 0;
    const PAGE = 48;

    body.innerHTML = `<div class="mp-wrap"><div class="mp-pv-note">正在加载 POSE-DB-02 全站深度图索引…</div></div>`;

    let data = null;
    async function loadList(refresh = false) {
        const q = new URLSearchParams({
            q: STATE.poseQ || "",
            series: STATE.poseSeries || "",
            angle: STATE.poseAngle || "",
            cat: STATE.poseCat || "",
            offset: String(STATE.poseOffset || 0),
            limit: String(PAGE),
            refresh: refresh ? "1" : "",
        });
        const r = await api.fetchApi("/mossed/poses?" + q.toString());
        if (r.status === 404) {
            throw new Error("后端路由 /mossed/poses 尚未加载（HTTP 404），请彻底重启 ComfyUI 后再打开此页。");
        }
        if (!r.ok) {
            const txt = await r.text().catch(() => "");
            throw new Error(`HTTP ${r.status} ${txt.slice(0, 120)}`);
        }
        return await r.json();
    }

    try {
        data = await loadList(false);
    } catch (e) {
        body.innerHTML = `<div class="mp-wrap"><div class="mp-pv-note" style="color:#ff8a8a">加载 POSE-DB-02 失败：${e.message || e}</div></div>`;
        return;
    }

    const wrap = document.createElement("div");
    wrap.className = "mp-wrap";

    // 版权致谢条
    const credit = document.createElement("div");
    credit.className = "mp-credit";
    credit.innerHTML = `
      <span>深度图全站图库引用自 <b>Gia (@giaaibusi)</b> · <a href="https://ai-pose-depth-gallery.pages.dev/" target="_blank" rel="noopener noreferrer">POSE-DB-02 (ai-pose-depth-gallery.pages.dev)</a>（共 ${data.facets?.total || 0} 张，按需本地缓存，仅作创作参考）</span>
      <span id="mp-cur-badge" style="color:#ffd479">${STATE.poseId ? `当前深度图：${STATE.poseId}` : "当前：场景母题模式（点任意深度图卡片即切换为深度图）"}</span>
    `;
    wrap.appendChild(credit);

    // 顶部控制栏
    const curMode = STATE.poseMode || "精准深度";
    const bar = document.createElement("div");
    bar.className = "mp-bar";
    bar.innerHTML = `
      <input type="text" id="mp-q" placeholder="搜索编号/中文姿态（如 P001、扶墙、回眸）" style="width:225px"/>
      <label class="mp-chk" title="选择姿势控制方式：仅转画框可 100% 解放人物身材比例；宽松深度可柔化人偶边缘大幅松绑身材">
        控制模式
        <select id="mp-mode">
          <option value="精准深度" ${curMode === "精准深度" ? "selected" : ""}>精准深度（1:1复刻）</option>
          <option value="宽松深度" ${curMode === "宽松深度" ? "selected" : ""}>宽松深度（柔化松绑身材）</option>
          <option value="仅转画框" ${curMode === "仅转画框" ? "selected" : ""}>仅转画框（零深度·不锁身材）</option>
        </select>
      </label>
      <label class="mp-chk" title="将选中的深度图自动按「④ 画框布局」中蓝色人物框的位置与大小精准贴合">
        <input type="checkbox" id="mp-align" ${STATE.poseAlign ? "checked" : ""}/> 对齐人物框
      </label>
      <label class="mp-chk">强度
        <input type="number" id="mp-str" min="0" max="2" step="0.05" value="${STATE.poseStrength ?? 0.85}" style="width:62px"/>
      </label>
      <button id="mp-restore" style="${!STATE.poseId && STATE.lastPoseId ? "" : "display:none"}" title="快速恢复上次选中的深度图">↩ 恢复上次深度图</button>
      <button id="mp-clear" class="danger" ${STATE.poseId ? "" : "disabled"}>↪ 切回场景母题</button>
      <button id="mp-refresh" title="重新从 POSE-DB-02 在线刷新全站索引">🔄 刷新索引</button>
    `;
    const qIn = bar.querySelector("#mp-q");
    qIn.value = STATE.poseQ || "";
    wrap.appendChild(bar);

    const makeRow = (labelText) => {
        const row = document.createElement("div");
        row.className = "mp-chips";
        const lbl = document.createElement("span");
        lbl.className = "mp-chip-lbl";
        lbl.textContent = labelText;
        row.appendChild(lbl);
        return row;
    };
    const addChip = (row, label, active, onClick) => {
        const b = document.createElement("button");
        b.className = "mp-chip" + (active ? " on" : "");
        b.textContent = label;
        b.addEventListener("click", onClick);
        row.appendChild(b);
    };

    // 第 1 层：系統（按原作者 POSE-DB-02 逻辑，切系統时自动清空不匹配的姿态分类）
    const rowSer = makeRow("系統");
    addChip(rowSer, `全部 ${data.facets?.total || 0}`, !STATE.poseSeries, () => {
        STATE.poseSeries = ""; STATE.poseCat = ""; STATE.poseOffset = 0;
        rerender();
    });
    for (const s of (data.facets?.series || [])) {
        addChip(rowSer, `${s.key} ${s.count}`, STATE.poseSeries === s.key, () => {
            STATE.poseSeries = s.key; STATE.poseCat = ""; STATE.poseOffset = 0;
            rerender();
        });
    }
    const sep = document.createElement("span");
    sep.style.cssText = "color:#454a5c;margin:0 4px";
    sep.textContent = "|";
    rowSer.appendChild(sep);
    const angLbl = document.createElement("span");
    angLbl.className = "mp-chip-lbl";
    angLbl.textContent = "视角";
    rowSer.appendChild(angLbl);
    addChip(rowSer, "全部", !STATE.poseAngle, () => {
        STATE.poseAngle = ""; STATE.poseOffset = 0;
        rerender();
    });
    for (const a of (data.facets?.angles || [])) {
        addChip(rowSer, `${a.key} ${a.count}`, STATE.poseAngle === a.key, () => {
            STATE.poseAngle = a.key; STATE.poseOffset = 0;
            rerender();
        });
    }
    wrap.appendChild(rowSer);

    // 第 2 层：分類（随当前所选系統动态联动，与原作者 POSE-DB-02 分类体验一致）
    const rowCat = makeRow("分類");
    addChip(rowCat, "全部分类", !STATE.poseCat, () => {
        STATE.poseCat = ""; STATE.poseOffset = 0;
        rerender();
    });
    for (const c of (data.facets?.cats || [])) {
        addChip(rowCat, `${c.key} ${c.count}`, STATE.poseCat === c.key, () => {
            STATE.poseCat = c.key; STATE.poseOffset = 0;
            rerender();
        });
    }
    wrap.appendChild(rowCat);

    // 主体双栏：左侧网格 + 右侧对齐深度图实时预览
    const main = document.createElement("div");
    main.className = "mp-main";

    const gridCol = document.createElement("div");
    gridCol.className = "mp-grid-col";
    const grid = document.createElement("div");
    grid.className = "mp-grid";
    gridCol.appendChild(grid);

    const pager = document.createElement("div");
    pager.className = "mp-pager";
    gridCol.appendChild(pager);

    const pvCol = document.createElement("div");
    pvCol.className = "mp-pv-col";
    pvCol.innerHTML = `
      <h4>画框对齐深度图预览（${STATE.aspect || "9:16"}）</h4>
      <div class="mp-pv-box" id="mp-pv-box"><span class="mp-pv-note">点击左侧任意姿势卡片即可预览并写回节点</span></div>
      <div class="mp-pv-note" id="mp-pv-info">
        深度图采用「白近黑远」规范，与本机 <b>MOSSImageControl</b> 节点原生匹配。<br/>
        开启「自动对齐人物框」后，插件会按「④ 画框布局」中蓝色人物框的精确位置与比例将人偶深度图贴入目标画布，与提示词画框 100% 重合。
      </div>
    `;
    main.appendChild(gridCol);
    main.appendChild(pvCol);
    wrap.appendChild(main);

    body.innerHTML = "";
    body.appendChild(wrap);

    function updateModeHint() {
        const info = pvCol.querySelector("#mp-pv-info");
        if (!info) return;
        const m = STATE.poseMode || "精准深度";
        if (m === "仅转画框") {
            info.innerHTML = `<b>模式：仅转画框（不锁身材）</b><br/>
              已将所选深度图自动拆解为<b>头部/上肢/下肢多部位姿势画框 + 中文动作描述</b>，并自动将 <b>姿势强度归零（0.0）</b> 旁路深度节点，100% 释放角色原本的身材与头身比！<br/>
              切换到「<b>④ 画框布局</b>」即可直观查看并自由拖动各个部位画框。`;
        } else if (m === "宽松深度") {
            info.innerHTML = `<b>模式：宽松深度（柔化松绑身材）</b><br/>
              已对 3D 人偶深度图做强柔化模糊，抹平尖锐的胸腰臀边缘，仅保留大致肢体走向。<br/>
              💡 <b>最佳配合</b>：请把工作流中 <b>MOSSImageControl</b> 节点的 <code>end_percent</code> 调到 <b>0.25 ~ 0.35</b>（8 步里只在前 2 步定姿势，后 6 步自由重塑角色身材）！`;
        } else {
            info.innerHTML = `<b>模式：精准深度（1:1 复刻）</b><br/>
              深度图采用「白近黑远」规范，与本机 <b>MOSSImageControl</b> 节点原生匹配，适合需要 1:1 还原复杂肢体与手势的场景。`;
        }
    }
    updateModeHint();

    function syncBarButtons() {
        const clrBtn = bar.querySelector("#mp-clear");
        const rstBtn = bar.querySelector("#mp-restore");
        if (clrBtn) clrBtn.disabled = !STATE.poseId;
        if (rstBtn) {
            const showRst = !STATE.poseId && !!STATE.lastPoseId;
            rstBtn.style.display = showRst ? "" : "none";
            if (showRst) rstBtn.textContent = `↩ 恢复深度图（${STATE.lastPoseId}）`;
        }
    }
    syncBarButtons();

    async function refreshPreview() {
        const box = pvCol.querySelector("#mp-pv-box");
        const badge = credit.querySelector("#mp-cur-badge");
        const m = STATE.poseMode || "精准深度";
        syncBarButtons();
        if (badge) {
            badge.textContent = STATE.poseId
                ? (m === "仅转画框"
                    ? `当前深度图：${STATE.poseId}（仅转画框 · 深度强度 0.0）`
                    : `当前深度图：${STATE.poseId}（${m} · 强度 ${Number(STATE.poseStrength ?? 0.85).toFixed(2)}）`)
                : "当前：场景母题模式（点击左侧任意深度图卡片即可切换为深度图）";
        }
        updateModeHint();
        if (!STATE.poseId) {
            box.innerHTML = `<span class="mp-pv-note">当前生效的是<b>场景母题</b>（姿势强度 0.0，深度控制已旁路）。<br/>点击左侧任意深度图卡片即可立即切换为深度图模式。</span>`;
            return;
        }
        box.innerHTML = `<span class="mp-pv-note">正在按当前模式生成预览…</span>`;
        try {
            const r = await api.fetchApi("/mossed/pose/preview", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    pose_id: STATE.poseId,
                    pose_mode: m,
                    aspect: STATE.aspect || "9:16",
                    align: !!STATE.poseAlign,
                    motif: STATE.motif || "",
                    layout: STATE.layoutData || null,
                }),
            });
            if (!r.ok) throw new Error("HTTP " + r.status);
            const blob = await r.blob();
            const url = URL.createObjectURL(blob);
            box.innerHTML = "";
            const im = document.createElement("img");
            im.src = url;
            im.onload = () => URL.revokeObjectURL(url);
            box.appendChild(im);
        } catch (e) {
            box.innerHTML = `<span class="mp-pv-note" style="color:#ff8a8a">预览失败：${e.message || e}</span>`;
        }
    }

    // 渲染卡片网格
    for (const item of (data.items || [])) {
        const card = document.createElement("div");
        card.className = "mp-card" + (STATE.poseId === item.id ? " on" : "");
        card.dataset.poseId = item.id;
        const thumbSrc = typeof api?.apiURL === "function"
            ? api.apiURL(`/mossed/pose/img/thumb/${encodeURIComponent(item.id)}`)
            : `/mossed/pose/img/thumb/${encodeURIComponent(item.id)}`;
        const zhName = item.name_zh || item.name || item.series_zh;
        card.innerHTML = `
          <img loading="lazy" src="${thumbSrc}" alt="${item.id}"/>
          <div class="info">
            <div><b>${item.code || item.id}</b> · ${item.angle_zh}</div>
            <div class="meta" title="${zhName}">${item.cat_zh}｜${zhName}</div>
          </div>
        `;
        card.addEventListener("click", () => {
            if (typeof switchToPoseMode === "function") {
                switchToPoseMode(item.id, {
                    label: `${item.code} ${item.angle_zh} ${zhName}`,
                    skipPageRerender: true,
                });
            } else {
                STATE.poseId = item.id;
                STATE.lastPoseId = item.id;
                writePoseToNode(STATE, CUR, getW, app);
                invalidateLayoutOnSelect?.(STATE, CUR, getW);
                renderSide?.();
                PANEL?.stat(`✓ 已切换为深度图：${item.code} ${item.angle_zh} ${zhName}（${STATE.poseMode || "精准深度"}）`);
            }
            grid.querySelectorAll(".mp-card.on").forEach((c) => c.classList.remove("on"));
            card.classList.add("on");
            refreshPreview();
        });
        grid.appendChild(card);
    }

    // 分页器
    const total = data.total || 0;
    const curPage = Math.floor((STATE.poseOffset || 0) / PAGE) + 1;
    const maxPage = Math.max(1, Math.ceil(total / PAGE));
    const prevBtn = document.createElement("button");
    prevBtn.textContent = "上一页";
    prevBtn.disabled = curPage <= 1;
    prevBtn.addEventListener("click", () => { STATE.poseOffset = Math.max(0, STATE.poseOffset - PAGE); rerender(); });
    const nextBtn = document.createElement("button");
    nextBtn.textContent = "下一页";
    nextBtn.disabled = curPage >= maxPage;
    nextBtn.addEventListener("click", () => { STATE.poseOffset += PAGE; rerender(); });
    const infoSpan = document.createElement("span");
    infoSpan.textContent = `第 ${curPage} / ${maxPage} 页 · 共 ${total} 张深度图`;
    pager.append(prevBtn, infoSpan, nextBtn);

    // 绑定顶部交互
    let qTimer = null;
    qIn.addEventListener("input", () => {
        clearTimeout(qTimer);
        qTimer = setTimeout(() => {
            STATE.poseQ = qIn.value.trim();
            STATE.poseOffset = 0;
            rerender();
        }, 350);
    });
    bar.querySelector("#mp-mode").addEventListener("change", (ev) => {
        STATE.poseMode = ev.target.value || "精准深度";
        writePoseToNode(STATE, CUR, getW, app);
        invalidateLayoutOnSelect?.(STATE, CUR, getW);
        renderSide?.();
        PANEL?.stat(`✓ 姿势控制模式已切换为「${STATE.poseMode}」` + (STATE.poseMode === "仅转画框" ? "（深度强度已自动归零，可在④画框布局查看多部位姿势框）" : ""));
        refreshPreview();
    });
    bar.querySelector("#mp-align").addEventListener("change", (ev) => {
        STATE.poseAlign = !!ev.target.checked;
        writePoseToNode(STATE, CUR, getW, app);
        PANEL?.stat(STATE.poseAlign ? "✓ 姿势深度图将自动对齐「④ 画框布局」人物框" : "✓ 姿势深度图改为全画布居中");
        refreshPreview();
    });
    bar.querySelector("#mp-str").addEventListener("change", (ev) => {
        STATE.poseStrength = Math.max(0, Math.min(2, parseFloat(ev.target.value) || 0));
        writePoseToNode(STATE, CUR, getW, app);
        PANEL?.stat(`✓ 姿势控制强度已设为 ${STATE.poseStrength.toFixed(2)}`);
        refreshPreview();
    });
    bar.querySelector("#mp-restore")?.addEventListener("click", () => {
        if (!STATE.lastPoseId) return;
        const pid = STATE.lastPoseId;
        if (typeof switchToPoseMode === "function") {
            switchToPoseMode(pid, { skipPageRerender: true });
        } else {
            STATE.poseId = pid;
            writePoseToNode(STATE, CUR, getW, app);
            invalidateLayoutOnSelect?.(STATE, CUR, getW);
            renderSide?.();
        }
        grid.querySelectorAll(".mp-card").forEach((c) => {
            c.classList.toggle("on", c.dataset.poseId === pid);
        });
        refreshPreview();
    });
    bar.querySelector("#mp-clear").addEventListener("click", () => {
        if (typeof switchToMotifMode === "function") {
            switchToMotifMode("已切回场景母题", { skipPageRerender: true });
        } else {
            if (STATE.poseId) STATE.lastPoseId = STATE.poseId;
            STATE.poseId = "";
            writePoseToNode(STATE, CUR, getW, app);
            invalidateLayoutOnSelect?.(STATE, CUR, getW);
            renderSide?.();
            PANEL?.stat("✓ 已取消姿势参考，已恢复母题场景预览");
        }
        grid.querySelectorAll(".mp-card.on").forEach((c) => c.classList.remove("on"));
        refreshPreview();
    });
    bar.querySelector("#mp-refresh").addEventListener("click", async () => {
        PANEL?.stat("正在从 POSE-DB-02 在线刷新全站索引…");
        await loadList(true);
        rerender();
    });

    if (STATE.poseId) refreshPreview();
}
