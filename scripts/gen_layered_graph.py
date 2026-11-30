# -*- coding: utf-8 -*-
"""手绘《分层调用关系图》图2-1/图2-2（PIL，替代过宽的 PlantUML 图）
纵向分层 + 网格排布，正交流线，保证接近方形、文字清晰。
"""
from PIL import Image, ImageDraw, ImageFont

IMG_DIR = r"D:\代码项目\毕业设计\docs\diagrams"

F_CLS = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 18)      # 类名
F_URL = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 11)         # URL/中文说明
F_LAYER = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 20)    # 层标题
F_LABEL = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 15)  # 方法名标签（加粗）
F_LABEL_CN = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 15)  # 中文标签（雅黑粗体，防缺字）
F_DB = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 16)

BOX_W, BOX_H = 280, 66
GAP_X, GAP_Y = 24, 18
MARGIN = 44
LAYER_TITLE_H = 48
LAYER_PAD = 16
DB_W, DB_H = 260, 116

C_BOX = (255, 255, 255)
C_BORDER = (60, 60, 60)
C_LAYER = (120, 120, 120)
C_TEXT = (20, 20, 20)
C_URL = (90, 90, 90)
C_ARROW = (70, 70, 70)
C_LABEL = (0, 60, 140)


def text_w(font, s):
    return font.getbbox(s)[2] - font.getbbox(s)[0]


def fit_name(font, name, max_w):
    f = font
    while text_w(f, name) > max_w and f.size > 12:
        f = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", f.size - 1)
    return f


def draw_box(draw, x0, y0, x1, y1, name, url=None):
    draw.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=C_BOX,
                           outline=C_BORDER, width=2)
    f = fit_name(F_CLS, name, x1 - x0 - 16)
    if url:
        cy = y0 + 23
        draw.text(((x0 + x1) / 2, cy), name, font=f, fill=C_TEXT, anchor="mm")
        draw.text(((x0 + x1) / 2, y0 + 48), url, font=F_URL, fill=C_URL, anchor="mm")
    else:
        draw.text(((x0 + x1) / 2, (y0 + y1) / 2), name, font=f, fill=C_TEXT, anchor="mm")


def draw_db(draw, x0, y0, x1, y1, name, url=None):
    draw.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=(245, 248, 252),
                           outline=C_BORDER, width=2)
    f = fit_name(F_DB, name, x1 - x0 - 16)
    draw.text(((x0 + x1) / 2, y0 + 18), name, font=f, fill=C_TEXT, anchor="mm")
    if url:
        lines = url.split("\n")
        ly = y1 - 16 * len(lines) - 8
        for ln in lines:
            draw.text(((x0 + x1) / 2, ly), ln, font=F_URL, fill=C_URL, anchor="mm")
            ly += 15


def layout_layer(draw, y, title, rows, components, kind):
    max_row_w = 0
    row_infos = []
    for row in rows:
        n = len(row)
        w = n * BOX_W + (n - 1) * GAP_X
        max_row_w = max(max_row_w, w)
        row_infos.append((row, w))
    if kind == "db":
        max_row_w = max(max_row_w, 3 * DB_W + 2 * GAP_X)
        layer_h = LAYER_TITLE_H + DB_H + 2 * LAYER_PAD
    else:
        layer_h = LAYER_TITLE_H + len(rows) * BOX_H + (len(rows) - 1) * GAP_Y + 2 * LAYER_PAD
    layer_w = max_row_w + 2 * LAYER_PAD
    pos = {}
    y_top = y
    draw.rounded_rectangle([MARGIN, y_top, MARGIN + layer_w, y_top + layer_h],
                           radius=10, fill=(250, 250, 252), outline=C_LAYER, width=2)
    draw.text((MARGIN + 20, y_top + 9), title, font=F_LAYER, fill=(40, 40, 80), anchor="lm")
    cy = y_top + LAYER_TITLE_H + LAYER_PAD
    if kind == "db":
        w = 3 * DB_W + 2 * GAP_X
        x0 = MARGIN + LAYER_PAD + (max_row_w - w) / 2
        for i, cid in enumerate(rows[0]):
            bx0 = x0 + i * (DB_W + GAP_X)
            name, url = components[cid]
            draw_db(draw, bx0, cy, bx0 + DB_W, cy + DB_H, name, url)
            pos[cid] = (bx0 + DB_W / 2, cy, bx0, cy, bx0 + DB_W, cy + DB_H)
    else:
        for row, w in row_infos:
            x0 = MARGIN + LAYER_PAD + (max_row_w - w) / 2
            for i, cid in enumerate(row):
                bx0 = x0 + i * (BOX_W + GAP_X)
                by0 = cy
                name, url = components[cid]
                draw_box(draw, bx0, by0, bx0 + BOX_W, by0 + BOX_H, name, url)
                pos[cid] = (bx0 + BOX_W / 2, by0, bx0, by0, bx0 + BOX_W, by0 + BOX_H)
            cy += BOX_H + GAP_Y
    return y_top + layer_h, pos, MARGIN + layer_w


def draw_arrow(draw, pos, src, dst, label, y_level):
    sx = pos[src][0]
    tx = pos[dst][0]
    syb = pos[src][5]
    tyt = pos[dst][1]
    y1 = syb + 4
    y2 = tyt - 4
    draw.line([(sx, y1), (sx, y_level)], fill=C_ARROW, width=2)
    draw.line([(sx, y_level), (tx, y_level)], fill=C_ARROW, width=2)
    draw.line([(tx, y_level), (tx, y2)], fill=C_ARROW, width=2)
    draw.polygon([(tx, y2), (tx - 5, y2 - 9), (tx + 5, y2 - 9)], fill=C_ARROW)
    lf = F_LABEL_CN if any(ord(c) > 127 for c in label) else F_LABEL
    draw.text(((sx + tx) / 2, y_level - 14), label, font=lf, fill=C_LABEL, anchor="mm")


def build(layers, arrows, out, arrow_h):
    W = 0
    H = MARGIN * 2
    layer_hs = []
    for i, ly in enumerate(layers):
        rows = ly["rows"]
        max_w = 0
        for row in rows:
            w = len(row) * BOX_W + (len(row) - 1) * GAP_X
            max_w = max(max_w, w)
        if ly.get("kind") == "db":
            lh = LAYER_TITLE_H + DB_H + 2 * LAYER_PAD
            max_w = max(max_w, 3 * DB_W + 2 * GAP_X)
        else:
            lh = LAYER_TITLE_H + len(rows) * BOX_H + (len(rows) - 1) * GAP_Y + 2 * LAYER_PAD
        layer_hs.append(lh)
        W = max(W, max_w + 2 * LAYER_PAD)
        H += lh
        if i != len(layers) - 1:
            H += arrow_h
    W += 2 * MARGIN
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)
    y = MARGIN
    all_pos = {}
    tops = []
    for i, ly in enumerate(layers):
        tops.append(y)
        y, pos, _ = layout_layer(draw, y, ly["title"], ly["rows"], ly["components"],
                                 ly.get("kind", "layer"))
        all_pos.update(pos)
        if i != len(layers) - 1:
            y += arrow_h
    layer_index = {}
    for i, ly in enumerate(layers):
        for row in ly["rows"]:
            for cid in row:
                layer_index[cid] = i
    from collections import defaultdict
    arrow_groups = defaultdict(list)
    for src, dst, label in arrows:
        arrow_groups[layer_index[src]].append((src, dst, label))
    for li, group in arrow_groups.items():
        base_y = tops[li] + layer_hs[li] + 24
        step = max(20, min(26, (arrow_h - 50) // max(1, len(group))))
        for j, (src, dst, label) in enumerate(group):
            draw_arrow(draw, all_pos, src, dst, label, base_y + j * step)
    img.save(out)
    print(f"saved {out}: {W}x{H} aspect={H / W:.2f}")


# ============ 图2-1 Controller → Service ============
comp1 = {
    "PC": ("PlaylistController", "/playlist/**"),
    "SC": ("SongController", "/song/**"),
    "MAC": ("MusicApiController", "/api/**"),
    "AUTH": ("AuthApiController", "/api/auth/**"),
    "LC": ("LoginController", "/login /register"),
    "HC": ("HomeController", "/index"),
    "AC": ("AdminController", "/admin/**"),
    "PS": ("PlaylistService", None),
    "SS": ("SongService", None),
    "US": ("UserService", None),
    "CUDS": ("CustomUserDetailsService", None),
    "HYB": ("HybridRecommenderServiceImpl", None),
    "UR": ("UserRepository", "数据访问层直连"),
}
arrows1 = [
    ("PC", "PS", "apiAddSong"),
    ("PC", "UR", "isPlaylistOwner"),
    ("SC", "SS", "apiSearch"),
    ("MAC", "SS", "recordPlay"),
    ("MAC", "PS", "apiCreate"),
    ("MAC", "UR", "myPlaylists"),
    ("LC", "US", "register"),
    ("HC", "SS", "getRecommendedSongs"),
    ("AC", "US", "toggleBan"),
    ("AC", "SS", "saveSong"),
    ("AUTH", "US", "login"),
]
layers1 = [
    {"title": "Controller 层（web 入口）", "rows": [
        ["PC", "SC", "MAC"],
        ["AUTH", "LC", "HC"],
        ["AC"],
    ], "components": comp1},
    {"title": "Service 层（业务逻辑）", "rows": [
        ["PS", "SS", "US"],
        ["CUDS", "HYB", "UR"],
    ], "components": comp1},
]
build(layers1, arrows1, f"{IMG_DIR}\\layered_call_graph_1.png", arrow_h=320)

# ============ 图2-2 Service → Repository → DB ============
comp2 = {
    "PS": ("PlaylistService", None),
    "SS": ("SongService", None),
    "US": ("UserService", None),
    "CUDS": ("CustomUserDetailsService", None),
    "HYB": ("HybridRecommenderServiceImpl", None),
    "PR": ("PlaylistRepository", None),
    "PSR": ("PlaylistSongRepository", None),
    "SR": ("SongRepository", None),
    "USIR": ("UserSongInteractionRepository", None),
    "CR": ("CommentRepository", None),
    "UR": ("UserRepository", None),
    "DB_PL": ("playlists", "playlist_songs"),
    "DB_S": ("songs", "user_song_interactions\ncomments\nsong_vectors"),
    "DB_U": ("users", "user 表（角色/密码）"),
}
arrows2 = [
    ("PS", "PR", "findByUserId"),
    ("PS", "PSR", "existsByPlaylistIdAndSongId"),
    ("PS", "SR", "getPlaylistSongs"),
    ("SS", "SR", "searchByKeyword"),
    ("SS", "USIR", "recordPlay"),
    ("SS", "HYB", "recommend"),
    ("US", "UR", "findByUsername"),
    ("CUDS", "UR", "loadUserByUsername"),
    ("HYB", "SR", "findAllByOrderByPlayCountDesc"),
    ("HYB", "USIR", "countByUserId"),
    ("PR", "DB_PL", "JPA CRUD"),
    ("PSR", "DB_PL", "INSERT"),
    ("SR", "DB_S", "JPQL @Query"),
    ("USIR", "DB_S", "聚合查询"),
    ("CR", "DB_S", "列表查询"),
    ("UR", "DB_U", "findByUsername"),
]
layers2 = [
    {"title": "Service 层（业务逻辑）", "rows": [
        ["PS", "SS", "US"],
        ["CUDS", "HYB"],
    ], "components": comp2},
    {"title": "Repository 层（数据访问，对应 Mapper）", "rows": [
        ["PR", "PSR", "SR"],
        ["USIR", "CR", "UR"],
    ], "components": comp2},
    {"title": "数据库 MySQL（schema.sql 建表）", "kind": "db", "rows": [
        ["DB_PL", "DB_S", "DB_U"],
    ], "components": comp2},
]
build(layers2, arrows2, f"{IMG_DIR}\\layered_call_graph_2.png", arrow_h=210)
