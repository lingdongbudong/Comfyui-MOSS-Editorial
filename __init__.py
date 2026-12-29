# -*- coding: utf-8 -*-
"""Comfyui-MOSS-Editorial

MOSS-Image（Qwen3.5-9B 文本编码器）文生图母题场景换人换装提示词节点。
采用「方案 A：结构化槽位组装」：
  选母题场景 / 角色 / 服装 / 单品 / 画幅 → 输出适配 MOSS-Image 的自然语言提示词。

角色库与服装库直接桥接同级 Comfyui-Anima-Wardrobe-V6 或 Comfyui-K2-Editorial，
零冗余拷贝即可共享 2432+ 角色、角色缩略图、角色官方服装预设与 135+ 通用服装库。
可用环境变量 `MOSSED_ANIMA_SOURCE=live|k2|bundle|auto` 强制切换数据源（默认 auto）。
"""
from __future__ import annotations

__version__ = "0.1.0"

from .mossed_node import MOSSEditorialBuilder, register_routes

NODE_CLASS_MAPPINGS = {
    "MOSSEditorialBuilder": MOSSEditorialBuilder,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    "MOSSEditorialBuilder": "★ MOSS 提示词 · 场景换装",
}
WEB_DIRECTORY = "./js"

register_routes()

__all__ = [
    "NODE_CLASS_MAPPINGS",
    "NODE_DISPLAY_NAME_MAPPINGS",
    "WEB_DIRECTORY",
    "__version__",
]

print(f"[MOSS-Editorial] v{__version__} 已加载：{list(NODE_CLASS_MAPPINGS)}")
