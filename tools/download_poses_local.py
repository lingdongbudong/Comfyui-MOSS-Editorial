# -*- coding: utf-8 -*-
"""多线程离线缓存 POSE-DB-02 全站 1,439 张缩略图与高清深度图到本地 poses_cache/。

声明：深度图素材归 Gia (@giaaibusi) · POSE-DB-02 (https://ai-pose-depth-gallery.pages.dev/) 所有，
仅供个人本地离线高速加载使用，请勿将 poses_cache/ 打包二次分发。
"""
from __future__ import annotations

import concurrent.futures
import os
import sys
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import pose_bridge as P


def _download_one(args):
    pid, kind = args
    for attempt in range(3):
        p = P.fetch_pose_file(pid, kind=kind)
        if p and os.path.isfile(p) and os.path.getsize(p) > 500:
            return True
        time.sleep(0.4 * (attempt + 1))
    return False


def main():
    rows = P.load_index(False)
    print(f"开始离线缓存 POSE-DB-02 全站 {len(rows)} 张深度图（缩略图 + 原寸深度图）...")
    t0 = time.time()

    # 先下全站缩略图（页面秒开）
    tasks_thumb = [(r["id"], "thumb") for r in rows]
    ok_t = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as ex:
        for i, res in enumerate(ex.map(_download_one, tasks_thumb), 1):
            if res:
                ok_t += 1
            if i % 300 == 0 or i == len(tasks_thumb):
                print(f"  [缩略图] {i}/{len(tasks_thumb)} (成功 {ok_t}, 耗时 {time.time() - t0:.1f}s)")

    # 再下全站原寸深度图（出图与预览零网络延迟）
    tasks_full = [(r["id"], "full") for r in rows]
    ok_f = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex:
        for i, res in enumerate(ex.map(_download_one, tasks_full), 1):
            if res:
                ok_f += 1
            if i % 300 == 0 or i == len(tasks_full):
                print(f"  [原寸深度图] {i}/{len(tasks_full)} (成功 {ok_f}, 耗时 {time.time() - t0:.1f}s)")

    # 统计总占用空间
    total_bytes = 0
    for d in (P.CACHE_THUMBS, P.CACHE_FULL):
        if os.path.isdir(d):
            for f in os.listdir(d):
                total_bytes += os.path.getsize(os.path.join(d, f))
    print(f"完成！缩略图 {ok_t}/{len(rows)}，原寸深度图 {ok_f}/{len(rows)}，总占用 {total_bytes / 1024 / 1024:.1f} MB，总耗时 {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
