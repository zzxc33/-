# -*- coding: utf-8 -*-
"""
更新 songs 表的 cover_url 为本地封面路径。
用法: python update_covers_db.py
"""

import os
import pymysql

DB_CFG = dict(
    host="localhost", port=3306,
    user="root", password="123",
    database="music_recommendation", charset="utf8mb4",
)

COVERS_DIR = r"d:\代码项目\毕业设计\music-recommendation\src\main\resources\static\images\covers"

def build_ext_map():
    """读取 .ext_map.txt 返回 {cover_1: '.jpg', cover_2: '.png', ...}"""
    path = os.path.join(COVERS_DIR, ".ext_map.txt")
    ext_map = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            # 格式: cover_1.jpg 或 cover_11.png
            name, ext = os.path.splitext(line)
            ext_map[name] = ext.lower()
    return ext_map


def main():
    ext_map = build_ext_map()
    print(f"已加载 {len(ext_map)} 个封面扩展名映射")

    conn = pymysql.connect(**DB_CFG)
    cur = conn.cursor()

    cur.execute("SELECT id FROM songs ORDER BY id")
    song_ids = [r[0] for r in cur.fetchall()]
    print(f"songs 总数: {len(song_ids)}")

    updated = 0
    for i, sid in enumerate(song_ids, start=1):
        name = f"cover_{i}"
        ext = ext_map.get(name)
        if not ext:
            print(f"  [!] 缺少封面: {name}, 跳过 song {sid}")
            continue
        # 本地静态资源路径 — Spring Boot /static/ 在根路径下
        local_url = f"/images/covers/{name}{ext}"
        cur.execute("UPDATE songs SET cover_url = %s WHERE id = %s", (local_url, sid))
        updated += 1

    conn.commit()
    print(f"已更新 {updated} / {len(song_ids)} 首歌曲")

    # 抽查
    cur.execute("SELECT id, cover_url FROM songs ORDER BY id LIMIT 5")
    for row in cur.fetchall():
        print(" ", row)

    cur.close()
    conn.close()


if __name__ == "__main__":
    main()
