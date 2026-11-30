# -*- coding: utf-8 -*-
"""纯 Python 给 8 页 PPT 加 XML 切换效果"""
import sys, zipfile, shutil, os, re, glob
sys.path.insert(0, r'd:\代码项目\毕业设计\scripts\libs')
from lxml import etree

pptx_path = r'd:\代码项目\毕业设计\defense\开题答辩_8页_2026.pptx'
TMPDIR = r'd:\代码项目\毕业设计\scripts\_pptx_tmp'

print("=== 加切换效果 ===")
if os.path.exists(TMPDIR): shutil.rmtree(TMPDIR)
os.makedirs(TMPDIR)
with zipfile.ZipFile(pptx_path, 'r') as zf: zf.extractall(TMPDIR)

transitions = [
    ('p:fade',       {}),
    ('p:push',       {'dir': 'r'}),
    ('p:wipe',       {'dir': 'l'}),
    ('p:split',      {'orient': 'horz', 'dir': 'out'}),
    ('p:push',       {'dir': 'r'}),
    ('p:reveal',     {'dir': 'r'}),
    ('p:blinds',     {'orient': 'horz'}),
    ('p:fade',       {}),
]

PPT_NS = {'p': 'http://schemas.openxmlformats.org/presentationml/2006/main'}
slide_xmls = sorted(glob.glob(os.path.join(TMPDIR, 'ppt', 'slides', 'slide*.xml')),
                    key=lambda x: int(re.search(r'slide(\d+)\.xml', x).group(1)))

for idx, xml in enumerate(slide_xmls):
    tag, attrs = transitions[idx]
    tree = etree.parse(xml); root = tree.getroot()
    for old in root.findall('{http://schemas.openxmlformats.org/presentationml/2006/main}transition'):
        root.remove(old)
    trans = etree.SubElement(root, '{http://schemas.openxmlformats.org/presentationml/2006/main}transition')
    trans.set('advClick', '1')
    trans.set('spd', 'med' if tag not in ['p:fade'] else ('slow' if idx in [0,7] else 'fast'))
    pfx, local = tag.split(':')
    full_tag = f'{{{PPT_NS[pfx]}}}{local}'
    typ = etree.SubElement(trans, full_tag)
    for k, v in attrs.items(): typ.set(k, v)
    tree.write(xml, xml_declaration=True, encoding='UTF-8', standalone=True)
    print(f"  Slide {idx+1}: {tag.split(':')[1]}")

out_zip = pptx_path + '.new'
if os.path.exists(out_zip): os.remove(out_zip)
with zipfile.ZipFile(out_zip, 'w', zipfile.ZIP_DEFLATED) as zf:
    for folder_name, _, filenames in os.walk(TMPDIR):
        for fn in filenames:
            fp = os.path.join(folder_name, fn)
            zf.write(fp, os.path.relpath(fp, TMPDIR))
shutil.move(out_zip, pptx_path); shutil.rmtree(TMPDIR)
print("✅ 切换效果已写入 XML")
