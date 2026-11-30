# -*- coding: utf-8 -*-
"""
从 wallhaven.cc 抓取正方形动漫封面图，下载到 covers 目录。

使用公开 API v1: https://wallhaven.cc/api/v1/search
API 支持 ratios=1x1 精确过滤正方形，每页 24 条，无需爬虫。
"""

import os
import sys
import time
import random
import requests
from tqdm import tqdm

# ========== 配置 ==========
TARGET_DIR = r"d:\代码项目\毕业设计\music-recommendation\src\main\resources\static\images\covers"
TARGET_COUNT = 80          # 下载目标数量
API = "https://wallhaven.cc/api/v1/search"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
}
# =========================


def fetch_wallpapers(sorting="toplist", top_range="3M", max_pages=5):
    """从 wallhaven API 获取正方形动漫壁纸列表。"""
    params = {
        "categories": "110",     # anime
        "purity": "100",         # sfw
        "sorting": sorting,
        "topRange": top_range,
        "ratios": "1x1",
        "page": 1,
    }
    if sorting == "random":
        params.pop("topRange", None)

    items = []
    for page in range(1, max_pages + 1):
        params["page"] = page
        for attempt in range(3):
            try:
                resp = requests.get(API, params=params, headers=HEADERS, timeout=20)
                resp.raise_for_status()
                break
            except Exception as e:
                if attempt == 2:
                    print(f"  [!] page {page} fail: {e}")
                    break
                time.sleep(2 + attempt)
        else:
            continue

        data = resp.json()
        batch = data.get("data", [])
        if not batch:
            break
        items.extend(batch)
        meta = data.get("meta", {})
        print(f"  [page {page}] got {len(batch)}  (total={meta.get('total','?')}, last_page={meta.get('last_page','?')})")

        # API 限速 45/min
        time.sleep(random.uniform(0.5, 1.2))

        if page >= meta.get("last_page", page):
            break

    return items


def gather_candidates():
    """从多个来源收集候选壁纸，去重。"""
    print("==> 1) toplist 3M + 1x1")
    top_items = fetch_wallpapers("toplist", "3M", max_pages=5)

    print("\n==> 2) random + 1x1 (补充)")
    rand_items = fetch_wallpapers("random", max_pages=5)

    seen = set()
    unique = []
    for x in top_items + rand_items:
        if x["id"] not in seen:
            seen.add(x["id"])
            unique.append(x)

    print(f"\n去重后共 {len(unique)} 张候选")
    # 打乱让来源混合
    random.shuffle(unique)
    return unique[:TARGET_COUNT + 10]  # 多拿几张备用


def download_one(item, save_dir, idx):
    """下载单张图片，返回 (成功路径, 文件扩展名) 或 (None, None)。"""
    path = item.get("path")  # 原图 URL
    if not path:
        # 备用缩略图
        path = item.get("thumbs", {}).get("large")
    if not path:
        return None, None

    ext = os.path.splitext(path)[1].lower()
    if ext not in (".jpg", ".jpeg", ".png"):
        ext = ".jpg"

    dest = os.path.join(save_dir, f"cover_{idx}{ext}")
    if os.path.exists(dest) and os.path.getsize(dest) > 10_000:
        return dest, ext

    for attempt in range(3):
        try:
            resp = requests.get(path, headers=HEADERS, timeout=30, stream=True)
            resp.raise_for_status()
            with open(dest, "wb") as f:
                for chunk in resp.iter_content(8192):
                    f.write(chunk)
            return dest, ext
        except Exception as e:
            if attempt == 2:
                print(f"  [!] download fail {idx}: {e}")
            else:
                time.sleep(1 + attempt)

    return None, None


def main():
    os.makedirs(TARGET_DIR, exist_ok=True)

    candidates = gather_candidates()
    if not candidates:
        print("!!! 没有拿到任何候选，退出")
        sys.exit(1)

    success = 0
    ext_map = {}  # cover_N -> ext (用于后续数据库脚本)
    skipped = 0

    with tqdm(total=TARGET_COUNT, desc="Downloading", unit="img") as bar:
        for i, item in enumerate(candidates, start=1):
            if success >= TARGET_COUNT:
                break
            path, ext = download_one(item, TARGET_DIR, success + 1)
            if path:
                ext_map[f"cover_{success + 1}"] = ext
                success += 1
                bar.update(1)
            else:
                skipped += 1

    print(f"\n==> 完成: 成功 {success}, 跳过 {skipped}")

    # 生成扩展名映射，供 update_db.py 使用
    map_path = os.path.join(os.path.dirname(TARGET_DIR), "cover_ext_map.py")
    # 简单写一个 Python dict
    with open(os.path.join(TARGET_DIR, ".ext_map.txt"), "w", encoding="utf-8") as f:
        for k, v in sorted(ext_map.items()):
            f.write(f"{k}{v}\n")
    print(f"扩展名映射已写入 covers/.ext_map.txt")


if __name__ == "__main__":
    main()
