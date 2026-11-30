# -*- coding: utf-8 -*-
"""修改封面副标题"""
import sys
sys.path.insert(0, r'd:\代码项目\毕业设计\scripts\libs')

from pptx import Presentation
from pptx.oxml.ns import qn

pptx_path = r'd:\代码项目\毕业设计\defense\开题答辩_2026.pptx'
prs = Presentation(pptx_path)

slide = prs.slides[0]  # 封面是第 1 页（index=0）

# 遍历所有 shape，找到副标题文本框
old_subtitle = '基于 Spring Boot 的混合推荐引擎与双端应用'
new_subtitle = '基于协同过滤与内容推荐的混合推荐系统研究'

for shape in slide.shapes:
    if shape.has_text_frame:
        tf = shape.text_frame
        full_text = '\n'.join([p.text for p in tf.paragraphs])
        if old_subtitle in full_text:
            # 修改段落文字（保留样式）
            for p in tf.paragraphs:
                if old_subtitle in p.text:
                    # 保留第一个 run 的样式
                    if p.runs:
                        p.runs[0].text = new_subtitle
                        # 清空其他 runs
                        for run in p.runs[1:]:
                            run.text = ''
                        print(f"✅ 已修改副标题: {new_subtitle}")
                    break
            break
else:
    print("❌ 未找到副标题文本，尝试直接遍历所有文本内容...")
    for i, shape in enumerate(slide.shapes):
        if shape.has_text_frame:
            txt = '\n'.join([p.text for p in shape.text_frame.paragraphs])
            print(f"  Shape[{i}]: {txt[:60]}...")

prs.save(pptx_path)
print(f"💾 已保存: {pptx_path}")
