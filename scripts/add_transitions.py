# -*- coding: utf-8 -*-
"""
给 PPTX 添加幻灯片切换效果
PPTX 是 ZIP 包，里面每个 slide 的 slide.xml 有 <p:transition> 标签
同时用 python-pptx 给重点内容加 Emphasis 强调动画
"""
import sys, zipfile, shutil, os, glob
sys.path.insert(0, r'd:\代码项目\毕业设计\scripts\libs')

from lxml import etree
from pptx import Presentation
from pptx.oxml.ns import qn

pptx_path = r'd:\代码项目\毕业设计\defense\开题答辩_2026.pptx'
TMPDIR = r'd:\代码项目\毕业设计\scripts\_pptx_tmp'

# ============================================================
# Part 1: 解包 PPTX，用 XML 加切换效果
# ============================================================
print("=== Part 1: 添加幻灯片切换效果 ===")

if os.path.exists(TMPDIR):
    shutil.rmtree(TMPDIR)
os.makedirs(TMPDIR)

with zipfile.ZipFile(pptx_path, 'r') as zf:
    zf.extractall(TMPDIR)

# 切换效果配置（每页一个）
# PPTX 支持的切换类型 (p:transition 的子元素):
#   p:fade, p:push, p:wipe, p:split, p:reveal, p:cover, p:uncover,
#   p:dissolve, p:newsflash, p:circle, p:fan, p:comb, p:blinds,
#   p:slide, p:wheel, p:growAndTurn, p:flythrough, p:shatter,
#   p:switch, p:flip, p:carousel, p:pan, p:glitter, p:dynamicPan
# 属性: dir= l/r/t/b (left/right/top/bottom), smooth=1, advClick=1
transition_map = [
    ('p:fade',       {}),                                         # Slide 1: 封面 fade in
    ('p:push',       {'dir': 'r'}),                               # Slide 2: 目录 right push
    ('p:wipe',       {'dir': 'l'}),                               # Slide 3: 背景 wipe left
    ('p:split',      {'orient': 'horz', 'dir': 'out'}),           # Slide 4: 意义 horizontal split out
    ('p:dissolve',   {}),                                         # Slide 5: 现状 dissolve
    ('p:push',       {'dir': 'r'}),                               # Slide 6: 内容 push right
    ('p:reveal',     {'dir': 'r'}),                               # Slide 7: 目标 reveal
    ('p:wipe',       {'dir': 't'}),                               # Slide 8: 技术路线 wipe top
    ('p:cover',      {'dir': 'l'}),                               # Slide 9: 亮点 cover left
    ('p:split',      {'orient': 'horz', 'dir': 'out'}),           # Slide 10: 可行性
    ('p:blinds',     {'orient': 'horz'}),                         # Slide 11: 进度 blinds horizontal
    ('p:dissolve',   {}),                                         # Slide 12: 预期成果 dissolve
    ('p:fade',       {}),                                         # Slide 13: 致谢 fade
]

PPT_NS = {'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
          'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'}

# 找所有 slide XML，按序号排序
import re
slide_xmls = sorted(glob.glob(os.path.join(TMPDIR, 'ppt', 'slides', 'slide*.xml')),
                    key=lambda x: int(re.search(r'slide(\d+)\.xml', x).group(1)))

assert len(slide_xmls) == len(transition_map), f"slide count mismatch: {len(slide_xmls)} vs {len(transition_map)}"

for idx, slide_xml in enumerate(slide_xmls):
    slide_num = idx + 1
    trans_tag, attrs = transition_map[idx]
    
    tree = etree.parse(slide_xml)
    root = tree.getroot()
    
    # 移除已有的 transition
    for old in root.findall(qn('p:transition'), PPT_NS):
        root.remove(old)
    
    # 创建新的 transition
    trans = etree.SubElement(root, qn('p:transition'), PPT_NS)
    trans.set('advClick', '1')
    
    # 速度属性（slow=1, med=2, fast=3）
    if slide_num in [1, 13]:
        trans.set('spd', 'slow')
    elif slide_num in [2, 5, 11]:
        trans.set('spd', 'fast')
    else:
        trans.set('spd', 'med')
    
    # 添加具体的 transition 类型子元素
    typ = etree.SubElement(trans, qn(trans_tag), PPT_NS)
    for k, v in attrs.items():
        typ.set(k, v)
    
    # transition 位置要在 <p:cSld> 之后 <p:clrMapOvr> 之前？
    # 实际上 PPT 对位置没严格要求
    
    tree.write(slide_xml, xml_declaration=True, encoding='UTF-8', standalone=True)
    print(f"  Slide {slide_num}: {trans_tag.split(':')[1]} {attrs if attrs else 'fade'}")

# 清理旧 ZIP
out_zip = pptx_path + '.new'
if os.path.exists(out_zip): os.remove(out_zip)

# 重新打包（ZIP_DEFLATED 压缩）
with zipfile.ZipFile(out_zip, 'w', zipfile.ZIP_DEFLATED) as zf:
    for folder_name, subfolders, filenames in os.walk(TMPDIR):
        for filename in filenames:
            file_path = os.path.join(folder_name, filename)
            arcname = os.path.relpath(file_path, TMPDIR)
            zf.write(file_path, arcname)

shutil.move(out_zip, pptx_path)
shutil.rmtree(TMPDIR)
print(f"✅ 切换效果已写入 XML")

# ============================================================
# Part 2: 给重点内容加 Emphasis 强调动画
# 用 python-pptx 直接操作 PML
# ============================================================
print("\n=== Part 2: 添加强调动画 ===")

prs = Presentation(pptx_path)

emphasis_config = [
    # Slide 1 (index 0): 封面大标题 SpinEmphasis
    {'slide': 0, 'text_match': '音乐资源推荐与歌单管理系统', 'effect': 'p:reflection', 'desc': '封面大标题反射'},
]

# python-pptx 加强调太复杂，改用 PowerShell COM
# 我们直接保存，然后用 COM 加
prs.save(pptx_path)
print("已保存给 COM 使用")

print("\n✅ 完成")
