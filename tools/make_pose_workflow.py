# -*- coding: utf-8 -*-
"""基于现有 MOSS-Image-SFT_出题节点已接线.json 派生带 MOSSImageControl 姿势深度控制的工作流。"""
import json
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "workflows", "MOSS-Image-SFT_出题节点已接线.json")
DST = os.path.join(HERE, "workflows", "MOSS-Image-SFT_画框+姿势深度控制.json")

wf = json.load(open(SRC, encoding="utf-8"))
wf["last_node_id"] = 249
wf["last_link_id"] = 319

# 更新 248 (MOSSEditorialBuilder) 输出口与默认姿势控件
for n in wf["nodes"]:
    if n["id"] == 248:
        n["outputs"] = [
            {"localized_name": "提示词", "name": "提示词", "type": "STRING", "links": [312]},
            {"localized_name": "自检报告", "name": "自检报告", "type": "STRING", "links": []},
            {"localized_name": "元数据", "name": "元数据", "type": "STRING", "links": []},
            {"localized_name": "姿势深度图", "name": "姿势深度图", "type": "IMAGE", "links": [315]},
            {"localized_name": "姿势强度", "name": "姿势强度", "type": "FLOAT", "links": [316]},
        ]
        n["widgets_values_named"]["姿势参考"] = ""
        n["widgets_values_named"]["姿势对齐人物框"] = True
        n["widgets_values_named"]["姿势控制强度"] = 0.75
    elif n["id"] == 172:  # VAELoader 增加连向 249.vae
        n["outputs"][0]["links"] = [212, 317]
    elif n["id"] == 164:  # KSampler 的正负面条件改为接 249 输出
        for inp in n["inputs"]:
            if inp["name"] == "positive":
                inp["link"] = 318
            elif inp["name"] == "negative":
                inp["link"] = 319

# 新增 249: MOSSImageControl
wf["nodes"].append({
    "id": 249,
    "type": "MOSSImageControl",
    "pos": [1680.0, 2660.0],
    "size": [290.0, 210.0],
    "flags": {},
    "order": 13,
    "mode": 0,
    "inputs": [
        {"name": "positive", "type": "CONDITIONING", "link": 204},
        {"name": "negative", "type": "CONDITIONING", "link": 205},
        {"name": "vae", "type": "VAE", "link": 317},
        {"name": "strength", "type": "FLOAT", "widget": {"name": "strength"}, "link": 316},
        {"name": "start_percent", "type": "FLOAT", "widget": {"name": "start_percent"}, "link": None},
        {"name": "end_percent", "type": "FLOAT", "widget": {"name": "end_percent"}, "link": None},
        {"name": "color_map", "type": "IMAGE", "link": None},
        {"name": "depth_map", "type": "IMAGE", "link": 315},
    ],
    "outputs": [
        {"name": "positive", "type": "CONDITIONING", "links": [318]},
        {"name": "negative", "type": "CONDITIONING", "links": [319]},
    ],
    "title": "MOSS 姿势深度控制（不选姿势时强度=0自动旁路）",
    "properties": {"Node name for S&R": "MOSSImageControl"},
    "widgets_values": [0.75, 0.0, 0.75],
    "color": "#233",
    "bgcolor": "#2a4555",
})

# 重定向 link 204 / 205 到 249，并追加 315..319
new_links = []
for lk in wf["links"]:
    if lk[0] == 204:
        new_links.append([204, 170, 0, 249, 0, "CONDITIONING"])
    elif lk[0] == 205:
        new_links.append([205, 171, 0, 249, 1, "CONDITIONING"])
    else:
        new_links.append(lk)

new_links.extend([
    [315, 248, 3, 249, 7, "IMAGE"],
    [316, 248, 4, 249, 3, "FLOAT"],
    [317, 172, 0, 249, 2, "VAE"],
    [318, 249, 0, 164, 1, "CONDITIONING"],
    [319, 249, 1, 164, 2, "CONDITIONING"],
])
wf["links"] = new_links

with open(DST, "w", encoding="utf-8") as fh:
    json.dump(wf, fh, ensure_ascii=False, indent=1)
print("Wrote", DST)
