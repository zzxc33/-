# -*- coding: utf-8 -*-
"""生成项目包结构图 package_tree.png（双栏布局，基于真实代码目录）
包结构树改为左右两栏，降低图片高宽比，便于嵌入 Word 与正文同页排版。
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = r"D:\代码项目\毕业设计\music-recommendation\src\main\java\com\music\recommendation"

def scan(base_dir):
    tree = {}
    for name in os.listdir(base_dir):
        p = os.path.join(base_dir, name)
        if os.path.isdir(p):
            tree[name] = scan(p)
        elif name.endswith(".java"):
            tree.setdefault("(files)", []).append(name)
    return tree

tree = scan(BASE)

def render(tree, indent, lines):
    for k in sorted(tree.keys(), key=lambda x: (x != "(files)", x)):
        if k == "(files)":
            for f in sorted(tree[k]):
                lines.append(("file", indent, f))
        else:
            lines.append(("dir", indent, k))
            render(tree[k], indent + "    ", lines)

lines = []
render(tree, "", lines)

# 按包（块）为单位分栏，保证包不被拆开：贪心将块分给较矮的一栏
blocks = []
cur = None
for kind, ind, text in lines:
    if kind == "dir":
        cur = [(kind, ind, text)]
        blocks.append(cur)
    else:
        if cur is None:
            cur = []
            blocks.append(cur)
        cur.append((kind, ind, text))

colA, colB = [], []
hA = hB = 0
for b in sorted(blocks, key=len, reverse=True):
    if hA <= hB:
        colA.extend(b); hA += len(b)
    else:
        colB.extend(b); hB += len(b)

font_size = 22
font_file = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", font_size)
font_dir = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", font_size)
INDENT = 24
line_h = 30
pad_x, pad_y, margin, gap = 22, 16, 12, 46

def col_width(col):
    w = 0
    for kind, ind, text in col:
        f = font_dir if kind == "dir" else font_file
        w = max(w, f.getbbox(text)[2] + INDENT * (len(ind) // 4))
    return w

wa, wb = col_width(colA), col_width(colB)
height = max(len(colA), len(colB)) * line_h + pad_y * 2
img_w = margin * 2 + pad_x * 2 + wa + gap + wb
img_h = height + margin * 2
img = Image.new("RGB", (img_w, img_h), "white")
draw = ImageDraw.Draw(img)

def draw_col(col, x0, y0):
    y = y0
    for kind, ind, text in col:
        color = (0, 90, 160) if kind == "dir" else (40, 40, 40)
        f = font_dir if kind == "dir" else font_file
        draw.text((x0 + pad_x + INDENT * (len(ind) // 4), y), text, font=f, fill=color)
        y += line_h

draw_col(colA, margin, margin + pad_y)
draw_col(colB, margin + pad_x * 2 + wa + gap, margin + pad_y)

draw.rectangle([margin, margin, img_w - margin, img_h - margin], outline=(180, 180, 180), width=1)
img.save(r"D:\代码项目\毕业设计\docs\diagrams\package_tree.png")
print("saved package_tree.png", img.size, "aspect=%.2f" % (img.size[1] / img.size[0]))
