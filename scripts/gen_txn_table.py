# -*- coding: utf-8 -*-
"""生成《事务清单表》PNG 图片，供 JavaEE 期末大作业分析报告使用。
内容与 gen_report_docx.py 表2 一致（依据源码 Grep 盘点）。
输出：docs/diagrams/txn_table.png
"""
from PIL import Image, ImageDraw, ImageFont

OUT = r"D:\代码项目\毕业设计\docs\diagrams\txn_table.png"
F_BODY = r"C:\Windows\Fonts\msyh.ttc"     # 微软雅黑
F_HEAD = r"C:\Windows\Fonts\msyhbd.ttc"   # 微软雅黑粗体

HEADERS = ["事务方法/位置", "事务类型", "涉及表", "是否多表写入", "备注"]
ROWS = [
    ["SongServiceImpl.recordPlay\n（L111）", "@Transactional", "songs、user_song_interactions", "是", "@Caching 清除歌曲/热门/推荐缓存"],
    ["SongServiceImpl.recordLike\n（L141）", "@Transactional", "songs、user_song_interactions", "是", "点赞切换 + 计数增减"],
    ["PlaylistServiceImpl.addSongToPlaylist\n（L77）", "@Transactional", "playlist_songs", "否", "含 exists 去重 + count 排序 + insert"],
    ["PlaylistServiceImpl.removeSongFromPlaylist（L93）", "@Transactional", "playlist_songs", "否", "deleteByPlaylistIdAndSongId"],
    ["PlaylistServiceImpl.deletePlaylist（L100）", "@Transactional", "playlists", "否", "子表删除依赖 DB 外键级联"],
    ["DataInitializer.run（种子数据）", "TransactionTemplate\n（编程式）", "users、playlists、playlist_songs 等", "是", "CommandLineRunner 幂等初始化"],
]
# 各列宽度（像素）
COL_W = [430, 240, 360, 180, 560]
MARGIN = 24
FONT_BODY = 18
FONT_HEAD = 20
PAD_X, PAD_Y = 12, 10
HEAD_BG = (31, 78, 121)         # 深蓝表头
HEAD_LINE = (31, 78, 121)       # 表头底线
GRID = (150, 150, 150)          # 网格线
BODY_FG = (40, 40, 40)
HEAD_FG = (255, 255, 255)       # 表头白字


def wrap(draw, text, font, max_w):
    """按像素宽度自动换行，返回行列表。"""
    lines = []
    for raw in text.split("\n"):
        if not raw:
            lines.append("")
            continue
        cur = ""
        for ch in raw:
            if draw.textlength(cur + ch, font=font) <= max_w:
                cur += ch
            else:
                lines.append(cur)
                cur = ch
        lines.append(cur)
    return lines


def main():
    f_body = ImageFont.truetype(F_BODY, FONT_BODY)
    f_head = ImageFont.truetype(F_HEAD, FONT_HEAD)

    # 预排版：计算每格内容行数与行高
    cell_lines = []  # [row][col] -> [line, ...]
    for r in ROWS:
        row_lines = []
        for c, cell in enumerate(r):
            lines = wrap(ImageDraw.Draw(Image.new("RGB", (1, 1))), cell, f_body,
                         COL_W[c] - 2 * PAD_X)
            row_lines.append(lines)
        cell_lines.append(row_lines)

    def row_height(lines_list):
        h = 0
        for ls in lines_list:
            h = max(h, len(ls))
        return h * (FONT_BODY + 12) + 2 * PAD_Y

    head_h = FONT_HEAD + 16 + 2 * PAD_Y
    table_w = sum(COL_W) + 2 * MARGIN
    row_hs = [row_height(rl) for rl in cell_lines]
    table_h = head_h + sum(row_hs) + 4  # 4px 底部余量
    W, H = table_w, table_h + 2 * MARGIN

    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)

    x0, y0 = MARGIN, MARGIN

    # 表头
    x = x0
    for c, htxt in enumerate(HEADERS):
        draw.rectangle([x, y0, x + COL_W[c], y0 + head_h], fill=HEAD_BG)
        draw.text((x + PAD_X, y0 + PAD_Y), htxt, font=f_head, fill=HEAD_FG)
        x += COL_W[c]
    draw.line([x0, y0 + head_h, x0 + table_w - 2 * MARGIN, y0 + head_h],
              fill=HEAD_LINE, width=3)

    # 数据行
    y = y0 + head_h
    for i, rl in enumerate(cell_lines):
        h = row_hs[i]
        x = x0
        for c in range(len(HEADERS)):
            lines = rl[c]
            ty = y + PAD_Y
            for ln in lines:
                draw.text((x + PAD_X, ty), ln, font=f_body, fill=BODY_FG)
                ty += FONT_BODY + 12
            x += COL_W[c]
        if i < len(cell_lines) - 1:
            draw.line([x0, y + h, x0 + table_w - 2 * MARGIN, y + h], fill=GRID, width=1)
        y += h
    # 外框
    draw.rectangle([x0, y0, x0 + table_w - 2 * MARGIN, y0 + head_h + sum(row_hs)],
                   outline=GRID, width=2)
    # 列分隔线
    x = x0
    for c in range(len(COL_W) - 1):
        x += COL_W[c]
        draw.line([x, y0, x, y0 + head_h + sum(row_hs)], fill=GRID, width=1)

    img.save(OUT)
    print("saved", OUT, img.size)


if __name__ == "__main__":
    main()
