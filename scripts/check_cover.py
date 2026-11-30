# -*- coding: utf-8 -*-
"""验证封面副标题"""
import sys
sys.path.insert(0, r'd:\代码项目\毕业设计\scripts\libs')
from pptx import Presentation

pptx_path = r'd:\代码项目\毕业设计\defense\开题答辩_2026.pptx'
prs = Presentation(pptx_path)
slide = prs.slides[0]

for i, shape in enumerate(slide.shapes):
    if shape.has_text_frame:
        txt = '\n'.join([p.text for p in shape.text_frame.paragraphs]).strip()
        if txt:
            print(f"[{i}] {txt}")
