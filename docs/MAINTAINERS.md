# 维护者指南（MAINTAINERS）

本指南面向项目维护者与希望阅读源码、本地二次定制自用的开发者，说明目录架构、核心不变量（修改前必读红线）与测试验证流程。

---

## 目录结构

```text
Comfyui-MOSS-Editorial/
├── __init__.py               # ComfyUI 节点注册与 WEB_DIRECTORY 声明
├── mossed_node.py            # MOSSEditorialBuilder 节点实现与 /mossed/* HTTP 路由
├── moss_assembler.py         # MOSS-Image 官方规范提示词组装器与单行紧凑 JSON 编译器
├── pose_bridge.py            # POSE-DB-02 深度图索引加载、本地缓存读取与画框对齐合成
├── anima_bridge.py           # 角色库与服装库桥接（优先本地 Anima，离线自动回退内置快照）
├── zh_tags.py                # 英文服装/外貌标签 → 自然中文映射词典与翻译引擎
├── js/
│   ├── mossed_panel.js       # 主设置面板（角色/服装/场景/侧栏/节点摘要/高度收紧/免责声明）
│   ├── mossed_layout_ui.js   # ④ 画框布局可视化中文 BBox 编辑器
│   └── mossed_pose_ui.js     # ⑤ 姿势参考深度图浏览器与对齐预览
├── presets/                  # 场景母题、角色与服装快照、姿势索引与中文姿态名
├── thumbs/                   # 场景母题缩略图（.webp）
├── poses_cache/              # 离线内置 POSE-DB-02 深度图库（full/ 与 thumbs/）
├── workflows/                # 双轨切换主力工作流、精简示例工作流与使用说明
├── tools/                    # 词库同步、清单构建、深度图本地化下载等维护脚本
├── tests/
│   └── test_mossed.py        # 端到端冒烟与官方规范回归测试
├── docs/
│   ├── USAGE.md              # 完整使用手册
│   └── MAINTAINERS.md        # 本文件
├── LICENSE                   # PolyForm Strict License 1.0.0 + 附加来源说明
├── NOTICE.md                 # 中英双语条款与第三方素材归属声明
└── pyproject.toml            # ComfyUI 插件元信息
```

---

## 改代码前必读红线

### 1. MOSS-Image 官方 Layout JSON 规范
- `moss_assembler.py` 的 `render_layout_json()` 最终输出**必须严格保持 4 个根字段**：`summary`、`items`、`bbox_coord_space`（`"abs_centralized"`）、`bbox_format`（`"yxyx"`）。
- **禁止**在最终送入模型的 JSON 中输出 `width`、`height` 或 `id`、`role`、`children` 等草稿字段。
- **必须**输出单行紧凑 JSON（`separators=(",", ":")`）；`mossed_node.py` 注入外部 `触发词输入` 后也必须保持单行紧凑 JSON。
- 坐标换算遵循官方 `compile_prompt.py`：先按 16 倍数对齐画布，左上 `math.floor`、右下 `math.ceil`，夹紧合法区间并保证正面积，再减画布中心转 `yxyx`。

### 2. 正面提示词规范
- **画风独立首句**：无论 `MOSS画框JSON` 的 `summary.caption` 还是 `中文自然语言` 首段，画风句必须排在最前面（`交给风格 LoRA` 除外）。
- **禁止在正面提示词里写否定词或人类操作注释**：避免“不受3D素体限制”“不要僵硬照搬3D人偶”“不额外添加无关服饰”“不要凭空手持武器”“（可在画框中自由补充背景）”等反向激活词与噪音。
- **单人物单框**：遵循官方规则，不把同一人物拆分成头部/上肢/下肢多个重叠框，也不强塞全图 `[0, 0, 1, 1]` 空背景 `object` 框。
- **尊重角色原作年龄与锚点**：通过 `_char_persona_hint()` 与 `_char_extra_anchors_zh()`（必须使用正则单词边界 `\b`，防 `flowing` 误判为 `wing`）准确保留角色原本气质、发色、瞳色与标志特征。

### 3. 场景母题 ↔ 深度图互切与防冲突
- 在 `js/mossed_panel.js` 与 `js/mossed_pose_ui.js` 中，场景选择与深度图选择共用 `switchToMotifMode` / `switchToPoseMode` 双向切换机制，并自动记录 `STATE.lastPoseId`。
- 节点初始化 `syncStateFromNode()` 必须先调用 `syncPoseFromNode()` 再调用 `syncLayoutFromNode()`，保证画框缓存上下文键拿到正确的姿势状态。
- 后端 `mossed_node.py` 在 `姿势参考` 非空时自动跳过 `场景随机池` 抽取，避免清空用户手动画框。

### 4. ComfyUI Vue 现代节点与共存隔离
- 本插件所有节点类名（`MOSSEditorialBuilder`）、HTTP 路由（`/mossed/*`）、元数据键（`mossed_prompt`）、DOM 类名（`.mossed-*`）必须与 `Comfyui-K2-Editorial` 保持 100% 隔离。
- 新增隐藏控件时必须同步加入 `js/mossed_panel.js` 顶部的 `HIDDEN` 数组；节点创建与加载工作流时由 `compactNodeSize()` 自动收紧高度，避免隐藏控件撑出空白长条。

---

## 测试基线与日常验证

每次修改后端或前端代码后，必须通过以下全部校验：

```bash
# 1. 后端端到端与官方规范回归测试（覆盖 103 条母题、9 档风格、三档姿势、单行 JSON、纯净度等）
python tests/test_mossed.py

# 2. 前端脚本语法检查
node --check js/mossed_panel.js
node --check js/mossed_layout_ui.js
node --check js/mossed_pose_ui.js
```

---

## 维护工具脚本说明（`tools/`）

| 脚本 | 用途 |
| --- | --- |
| `tools/build_manifest.py` | 扫描 `presets/seeds_*.json` 与 `thumbs/motifs/` 重建 `presets/manifest.json` |
| `tools/download_poses_local.py` | 将 POSE-DB-02 全站缩略图与完整深度图批量下载离线化到 `poses_cache/` |
| `tools/sync_k2_assets.py` | 从本地 `Comfyui-K2-Editorial` 同步角色/服装快照到 `presets/anima/` |
| `tools/build_moss_outfit_ext.py` | 维护 MOSS 专属中文服装扩展库 |
| `tools/enrich_zh_layouts.py` | 为场景母题补全中文槽位与结构化布局 |
