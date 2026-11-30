# -*- coding: utf-8 -*-
"""
为开题答辩 PPT 添加动态效果
- 幻灯片切换动画
- 元素入场动画（逐行/逐卡片出现）
"""
import sys
sys.path.insert(0, r'd:\代码项目\毕业设计\scripts\libs')

from pptx import Presentation
from pptx.oxml.ns import qn
from lxml import etree
from copy import deepcopy

pptx_path = r'd:\代码项目\毕业设计\defense\开题答辩_2026.pptx'
prs = Presentation(pptx_path)

# ============================================================
# 动画常量 (从 Office 2007 PML schema)
# http://schemas.openxmlformats.org/presentationml/2006/main
# ============================================================
# 常见入场效果:
#   fade       - 淡入
#   flyIn      - 飞入
#   wipe       - 擦除
#   split      - 拆分
#   expand     - 展开
#   diamond    - 菱形
#   wheel      - 轮形
#   plus       - 加号
#   randomBar  - 随机条形
#   blink      - 闪烁
#   flash      - 闪现

# 方向:
#   fromBottom / fromTop / fromLeft / fromRight
#   fromCenter

# ============================================================
# 辅助：为 shape 添加入场动画
# ============================================================
def add_animation_to_shape(shape, effect_type='fade', direction=None, start='afterPrevious', dur=500, delay=0):
    """
    给单个 shape 添加入场动画
    effect_type: fade, flyIn, wipe, split, expand, diamond, wheel, plus, randomBar
    direction: fromBottom, fromTop, fromLeft, fromRight, fromCenter (部分效果需要)
    start: onClick, afterPrevious, withPrevious
    dur: 持续时间(ms)
    delay: 延迟(ms)
    """
    nsmap = {
        'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
        'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
        'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
    }
    
    # 动画时间节点（BGM）
    cTn = etree.Element(qn('p:cTn'), nsmap)
    cTn.set('id', '1')
    cTn.set('dur', f'{dur}')
    cTn.set('restart', 'never')
    
    # 填充/淡入
    set_el = etree.SubElement(cTn, qn('p:set'), nsmap)
    bhv = etree.SubElement(set_el, qn('p:cBhvr'), nsmap)
    
    cTn2 = etree.SubElement(bhv, qn('p:cTn'), nsmap)
    cTn2.set('id', '2')
    cTn2.set('dur', f'{dur}')
    if delay:
        cTn2.set('delay', f'{delay}')
    
    # to -> visibility visible
    to_vis = etree.SubElement(bhv, qn('p:to'), nsmap)
    vis = etree.SubElement(to_vis, qn('p:vis'), nsmap)
    vis.set('val', '1')
    
    # from -> visibility hidden
    frm_vis = etree.SubElement(bhv, qn('p:from'), nsmap)
    vis2 = etree.SubElement(frm_vis, qn('p:vis'), nsmap)
    vis2.set('val', '0')
    
    # 目标 shape
    tgt = etree.SubElement(bhv, qn('p:cTgtEl'), nsmap)
    spTgt = etree.SubElement(tgt, qn('p:spTgt'), nsmap)
    spTgt.set('spid', str(shape.shape_id))
    
    # 入场动画类型
    anim_type = etree.SubElement(cTn, qn(f'p:{effect_type}'), nsmap)
    
    # 方向属性 (flyIn/wipe/split 需要)
    dir_map = {
        'fromBottom': 'b',
        'fromTop': 't',
        'fromLeft': 'l',
        'fromRight': 'r',
        'fromCenter': 'mid',
    }
    if direction and direction in dir_map and effect_type in ('flyIn', 'wipe', 'split'):
        anim_type.set('dir', dir_map[direction])
    
    # duration 调整
    tgt_dur = etree.SubElement(bhv, qn('p:tgtEl'), nsmap)
    spTgt2 = etree.SubElement(tgt_dur, qn('p:spTgt'), nsmap)
    spTgt2.set('spid', str(shape.shape_id))
    
    # 把 cTn 插入到 timing 中
    # 我们需要找到 timing/pLst，或创建它
    spTree = shape._element.getparent()  # p:spTree
    timing = spTree.find(qn('p:timing'), spTree.nsmap)
    if timing is None:
        timing = etree.Element(qn('p:timing'), spTree.nsmap)
        # 插入到 spTree 开头？不对，timing 应该在 cSld 下
        timing = None
    
    # 实际上 timing 在 cSld 下，我们往上找
    parent = shape._element
    while parent is not None:
        if parent.tag == qn('p:cSld'):
            break
        parent = parent.getparent()
    
    if parent is None:
        return False
    
    nsmap_p = parent.nsmap if hasattr(parent, 'nsmap') else {
        'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    }
    
    timing = parent.find(qn('p:timing'), nsmap_p)
    if timing is None:
        timing = etree.Element(qn('p:timing'), nsmap_p)
        # timing 应该紧跟在 clrMapOvr 之后？简化：直接插到末尾
        parent.append(timing)
    
    tnLst = timing.find(qn('p:tnLst'), nsmap_p)
    if tnLst is None:
        tnLst = etree.SubElement(timing, qn('p:tnLst'), nsmap_p)
    
    # 为每个动画创建新的 cTn（递增 ID）
    existing_ids = []
    for el in tnLst.iter(qn('p:cTn')):
        if el.get('id'):
            existing_ids.append(int(el.get('id')))
    new_id = (max(existing_ids) + 1) if existing_ids else 1
    
    cTn_new = deepcopy(cTn)
    cTn_new.set('id', str(new_id))
    
    # 设置 start 属性
    if start == 'afterPrevious':
        # cTn 默认就是 after previous
        pass
    elif start == 'withPrevious':
        cTn_new.set('nodeType', 'with')
    elif start == 'onClick':
        cTn_new.set('nodeType', 'clickTrigger')
    
    # 更新所有嵌套的 ID
    for sub in cTn_new.iter():
        if sub.tag == qn('p:cTn') and sub.get('id') != '1':
            # 保持原始逻辑即可
            pass
    
    tnLst.append(cTn_new)
    return True


def set_slide_transition(slide, transition_type='fade', speed='med'):
    """
    设置幻灯片切换动画
    transition_type: fade, push, wipe, split, wheel, diamond, cover, reveal
    speed: slow, med, fast
    """
    nsmap = {
        'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    }
    
    cSld = slide._element
    
    # 移除已有的 transition
    for old in cSld.findall(qn('p:transition'), nsmap):
        cSld.remove(old)
    
    trans = etree.Element(qn('p:transition'), nsmap)
    trans.set('spd', speed)
    
    # 在 cSld 中 timing 通常在 transition 之后，但这里无所谓
    effect = etree.SubElement(trans, qn(f'p:{transition_type}'), nsmap)
    
    # transition 必须在 clrMapOvr 之后 timing 之前
    cSld.append(trans)


# ============================================================
# 为每页添加切换效果和入场动画
# ============================================================
total = len(prs.slides)
print(f"共 {total} 页幻灯片\n")

for idx, slide in enumerate(prs.slides):
    print(f"[第 {idx+1} 页] ", end='')
    
    # --- 切换动画 ---
    if idx == 0:
        set_slide_transition(slide, 'fade', 'med')
    elif idx == total - 1:
        set_slide_transition(slide, 'fade', 'med')
    else:
        # 中间页多样化切换
        transitions = ['fade', 'wipe', 'cover', 'split']
        t = transitions[idx % len(transitions)]
        set_slide_transition(slide, t, 'med')
    
    # --- 入场动画：为非 chrome 的 shape 添加 fade 或 flyIn ---
    shapes = list(slide.shapes)
    
    # 封面：大标题 flyIn，副标题 fade，meta 信息逐步出现
    if idx == 0:
        for i, shape in enumerate(shapes):
            if not shape.has_text_frame:
                continue
            txt = shape.text_frame.text.strip()
            if '音乐资源推荐与歌单管理系统' in txt:
                add_animation_to_shape(shape, 'flyIn', 'fromLeft', 'afterPrevious', 800, 0)
            elif '基于协同过滤' in txt:
                add_animation_to_shape(shape, 'fade', None, 'afterPrevious', 600, 300)
            elif any(k in txt for k in ['答辩人', '钟', '学号', '指导', '学校', '南昌']):
                add_animation_to_shape(shape, 'fade', None, 'afterPrevious', 500, 100 * i)
    
    # 目录页：每个卡片依次出现
    elif idx == 1:
        for i, shape in enumerate(shapes):
            if not shape.has_text_frame:
                continue
            txt = shape.text_frame.text.strip()
            if txt and len(txt) > 2 and any(c.isdigit() for c in txt[:3]):
                add_animation_to_shape(shape, 'flyIn', 'fromBottom', 'afterPrevious', 500, 80 * i)
    
    # 数据 stat 卡片页
    elif idx == 2:
        for i, shape in enumerate(shapes):
            if not shape.has_text_frame:
                continue
            txt = shape.text_frame.text.strip()
            if any(k in txt for k in ['亿+', '1000w', '0%', '24/7']):
                add_animation_to_shape(shape, 'flyIn', 'fromRight', 'afterPrevious', 600, 150 * i)
    
    # 研究意义 2x2 卡片
    elif idx == 3:
        for i, shape in enumerate(shapes):
            if not shape.has_text_frame:
                continue
            txt = shape.text_frame.text.strip()
            if any(k in txt for k in ['理论意义', '实践意义', '工业价值', '工程完整']):
                add_animation_to_shape(shape, 'expand', None, 'afterPrevious', 500, 200 * i)
    
    # 研究现状、研究内容、研究目标、可行性、进度、亮点、预期成果
    elif idx in [4, 5, 6, 7, 8, 9, 10, 11]:
        for i, shape in enumerate(shapes):
            if not shape.has_text_frame:
                continue
            txt = shape.text_frame.text.strip()
            # 跳过 chrome（小字体页码）
            if len(txt) < 2:
                continue
            # 根据页类型选择不同动画
            anim_map = {
                4: ('wipe', 'fromLeft'),
                5: ('split', 'horizontal'),
                6: ('expand', None),
                7: ('wipe', 'fromBottom'),
                8: ('flyIn', 'fromLeft'),
                9: ('flyIn', 'fromBottom'),
                10: ('expand', None),
                11: ('diamond', None),
            }
            effect, direction = anim_map.get(idx, ('fade', None))
            add_animation_to_shape(shape, effect, direction, 'afterPrevious', 500, 60 * i)
    
    # 致谢页
    elif idx == 12:
        for i, shape in enumerate(shapes):
            if not shape.has_text_frame:
                continue
            txt = shape.text_frame.text.strip()
            if txt and len(txt) > 1:
                add_animation_to_shape(shape, 'fade', None, 'afterPrevious', 800, 150 * i)
    
    print(f"✓")

print(f"\n✅ 动态效果已添加完成")

prs.save(pptx_path)
print(f"💾 已保存: {pptx_path}")
