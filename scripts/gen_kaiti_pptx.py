# -*- coding: utf-8 -*-
"""
开题答辩 PPT 生成脚本
音乐资源推荐与歌单管理系统 · 基于 Spring Boot 的混合推荐引擎与双端应用
风格：Linear 深色科技（黑底 + 荧光绿 acid-lime 点缀）
"""
import sys
sys.path.insert(0, r'd:\代码项目\毕业设计\scripts\libs')

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from lxml import etree

# ============================================================
# 主题色板 (Linear Style)
# ============================================================
VOID     = RGBColor(0x08, 0x09, 0x0a)   # 主背景
CARBON   = RGBColor(0x0f, 0x10, 0x11)   # 卡片背景
OBSIDIAN = RGBColor(0x16, 0x17, 0x18)   # 次级卡片
GRAPHITE = RGBColor(0x23, 0x25, 0x2a)   # 边框
SMOKE    = RGBColor(0x38, 0x3b, 0x3f)
ASH      = RGBColor(0x62, 0x66, 0x6d)
FOG      = RGBColor(0x8a, 0x8f, 0x98)
MIST     = RGBColor(0xd0, 0xd6, 0xe0)
BONE     = RGBColor(0xe5, 0xe5, 0xe6)
PAPER    = RGBColor(0xff, 0xff, 0xff)

ACID_LIME   = RGBColor(0xe4, 0xf2, 0x22)   # 主强调色 / 荧光绿
PULSE_GREEN = RGBColor(0x27, 0xa6, 0x44)
SIGNAL_TEAL = RGBColor(0x02, 0xb8, 0xcc)
IRIS_VIOLET = RGBColor(0x63, 0x66, 0xf1)
CORAL_RED   = RGBColor(0xeb, 0x57, 0x57)

# ============================================================
# 幻灯片尺寸常量
# ============================================================
SLIDE_W = Inches(13.333)   # 标准 16:9 4:3 或 宽于标准
SLIDE_H = Inches(7.5)
# 实际我们用 13.333 x 7.5 = 4:3 比例... 不，用 13.333 x 7.5 ≈ 16:9 但高度7.5 是 4:3
# 重新选：13.333 x 7.5 不行，应该是 13.333 x 7.5 = 16:9...不对 13.333/7.5 = 1.7778 = 16/9 ✓ 正确！
MARGIN_X = Inches(0.7)
MARGIN_Y = Inches(0.55)
CONTENT_X = MARGIN_X
CONTENT_Y = MARGIN_Y + Inches(0.4)  # 留顶部 chrome
CONTENT_W = SLIDE_W - MARGIN_X * 2
CONTENT_H = SLIDE_H - MARGIN_Y * 2 - Inches(0.5)

# ============================================================
# 辅助函数
# ============================================================
def set_slide_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_rect(slide, x, y, w, h, fill_color=None, line_color=None, line_width=None, radius=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE, x, y, w, h)
    shape.shadow.inherit = False
    if fill_color:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
    else:
        shape.fill.background()
    if line_color:
        shape.line.color.rgb = line_color
        if line_width:
            shape.line.width = Pt(line_width)
    else:
        shape.line.fill.background()
    if radius:
        # 调整圆角 (ppt 默认是 0.5，我们设小一点 0.05)
        sp = shape._element
        prstGeom = sp.find(qn('a:prstGeom'), sp.nsmap) if hasattr(sp, 'nsmap') else None
        # python-pptx 对 round rect 默认 0.05", 足够用了
    return shape

def add_text(slide, x, y, w, h, text, font_size=14, color=MIST, bold=False, alignment=PP_ALIGN.LEFT, font_name='微软雅黑'):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Emu(0)
    tf.margin_right = Emu(0)
    tf.margin_top = Emu(0)
    tf.margin_bottom = Emu(0)
    if isinstance(text, list):
        for i, line in enumerate(text):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = alignment
            run = p.add_run()
            run.text = line
            run.font.size = Pt(font_size)
            run.font.bold = bold
            run.font.color.rgb = color
            run.font.name = font_name
            # 设置东亚字体
            rPr = run._r.get_or_add_rPr()
            ea = rPr.find(qn('a:ea'))
            if ea is None:
                ea = etree.SubElement(rPr, qn('a:ea'))
            ea.set('typeface', font_name)
    else:
        p = tf.paragraphs[0]
        p.alignment = alignment
        run = p.add_run()
        run.text = text
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.color.rgb = color
        run.font.name = font_name
        rPr = run._r.get_or_add_rPr()
        ea = rPr.find(qn('a:ea'))
        if ea is None:
            ea = etree.SubElement(rPr, qn('a:ea'))
        ea.set('typeface', font_name)
    return tb

def add_chrome(slide, page_num, total, section='开题答辩 · OPENING DEFENSE'):
    """顶部条和底部页码"""
    # 顶部细线
    line_top = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(0.38), SLIDE_W, Pt(1.2))
    line_top.fill.solid()
    line_top.fill.fore_color.rgb = SMOKE
    line_top.line.fill.background()
    
    # 左侧小圆点
    dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.7), Inches(0.25), Inches(0.15), Inches(0.15))
    dot.fill.solid()
    dot.fill.fore_color.rgb = ACID_LIME
    dot.line.fill.background()
    
    add_text(slide, Inches(0.95), Inches(0.18), Inches(6), Inches(0.35),
             'MUSIC · RECOMMENDATION · 2026', font_size=10, color=FOG, bold=False)
    add_text(slide, SLIDE_W - Inches(3), Inches(0.18), Inches(2.3), Inches(0.35),
             section, font_size=10, color=FOG, bold=False, alignment=PP_ALIGN.RIGHT)
    
    # 底部细线
    line_bot = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, SLIDE_H - Inches(0.45), SLIDE_W, Pt(1.2))
    line_bot.fill.solid()
    line_bot.fill.fore_color.rgb = SMOKE
    line_bot.line.fill.background()
    
    add_text(slide, Inches(0.7), SLIDE_H - Inches(0.42), Inches(7), Inches(0.35),
             '音乐资源推荐与歌单管理系统', font_size=10, color=FOG)
    
    # 页码
    page_str = f"{page_num:02d} / {total:02d}"
    add_text(slide, SLIDE_W - Inches(3), SLIDE_H - Inches(0.42), Inches(2.3), Inches(0.35),
             page_str, font_size=10, color=FOG, alignment=PP_ALIGN.RIGHT)
    # 荧光页码数字
    add_text(slide, SLIDE_W - Inches(2.65), SLIDE_H - Inches(0.42), Inches(0.6), Inches(0.35),
             f"{page_num:02d}", font_size=10, color=ACID_LIME, bold=True, alignment=PP_ALIGN.RIGHT)

def add_title(slide, kicker, title):
    """添加幻灯片 kicker + title"""
    add_text(slide, CONTENT_X, CONTENT_Y, Inches(10), Inches(0.3),
             kicker, font_size=10, color=ACID_LIME, bold=True)
    add_text(slide, CONTENT_X, CONTENT_Y + Inches(0.35), CONTENT_W, Inches(0.7),
             title, font_size=32, color=PAPER, bold=True)
    # 装饰线
    deco = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, CONTENT_X, CONTENT_Y + Inches(1.1), Inches(0.6), Pt(2.5))
    deco.fill.solid()
    deco.fill.fore_color.rgb = ACID_LIME
    deco.line.fill.background()
    return CONTENT_Y + Inches(1.35)

# ============================================================
# 创建演示文稿
# ============================================================
prs = Presentation()
prs.slide_width = SLIDE_W
prs.slide_height = SLIDE_H

total_slides = 13

blank_layout = prs.slide_layouts[6]

# ============================================================
# SLIDE 1: 封面
# ============================================================
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, VOID)

# 右侧装饰环
ring = slide.shapes.add_shape(MSO_SHAPE.OVAL, SLIDE_W - Inches(3.5), Inches(1.8), Inches(4.5), Inches(4.5))
ring.fill.background()
ring.line.color.rgb = GRAPHITE
ring.line.width = Pt(2)
ring2 = slide.shapes.add_shape(MSO_SHAPE.OVAL, SLIDE_W - Inches(3.1), Inches(2.2), Inches(3.7), Inches(3.7))
ring2.fill.background()
ring2.line.color.rgb = ACID_LIME
ring2.line.width = Pt(1.2)
ring2.line.dash_style = 4  # dash

# Kicker
kicker_box = slide.shapes.add_textbox(Inches(0.8), Inches(2.4), Inches(7), Inches(0.4))
kicker_tf = kicker_box.text_frame
kicker_tf.word_wrap = True
p = kicker_tf.paragraphs[0]
p.alignment = PP_ALIGN.LEFT
run = p.add_run()
run.text = 'UNDERGRADUATE THESIS · 2026'
run.font.size = Pt(11)
run.font.color.rgb = ACID_LIME
run.font.bold = True
run.font.name = '微软雅黑'

# 装饰横线
deco_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(2.85), Inches(0.6), Pt(2.5))
deco_bar.fill.solid()
deco_bar.fill.fore_color.rgb = ACID_LIME
deco_bar.line.fill.background()

# 主标题
title_box = slide.shapes.add_textbox(Inches(0.8), Inches(3.05), Inches(9), Inches(1.4))
title_tf = title_box.text_frame
title_tf.word_wrap = True
p = title_tf.paragraphs[0]
p.alignment = PP_ALIGN.LEFT
run = p.add_run()
run.text = '音乐资源推荐与歌单管理系统'
run.font.size = Pt(40)
run.font.bold = True
run.font.color.rgb = PAPER
run.font.name = '微软雅黑'

# 副标题
sub_box = slide.shapes.add_textbox(Inches(0.8), Inches(4.5), Inches(9), Inches(0.5))
sub_tf = sub_box.text_frame
p = sub_tf.paragraphs[0]
run = p.add_run()
run.text = '基于 Spring Boot 的混合推荐引擎与双端应用'
run.font.size = Pt(20)
run.font.color.rgb = FOG
run.font.name = '微软雅黑'

# 分割线
sep = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(5.25), Inches(2.5), Pt(1))
sep.fill.solid()
sep.fill.fore_color.rgb = GRAPHITE
sep.line.fill.background()

# Meta 信息
meta_data = [
    ('答辩人', '钟  靖'),
    ('学　号', '120230730'),
    ('指导老师', '—— 老师'),
    ('学　校', '南昌应用技术师范学院'),
]
for i, (label, value) in enumerate(meta_data):
    col = i % 2
    row = i // 2
    x = Inches(0.8) + Inches(col * 3.2)
    y = Inches(5.5) + Inches(row * 0.6)
    
    add_text(slide, x, y, Inches(1.5), Inches(0.3), label, font_size=9, color=FOG)
    add_text(slide, x, y + Inches(0.25), Inches(2.5), Inches(0.35), value, font_size=14, color=BONE, bold=True)

# 右下小文字
add_text(slide, SLIDE_W - Inches(2.5), SLIDE_H - Inches(0.7), Inches(2.2), Inches(0.4),
         'OPENING DEFENSE', font_size=10, color=ASH, alignment=PP_ALIGN.RIGHT)


# ============================================================
# SLIDE 2: 目录 / Agenda
# ============================================================
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, VOID)
add_chrome(slide, 2, total_slides)
add_title(slide, 'AGENDA', '汇报提纲')

toc_items = [
    ('01', '课题背景与研究意义', '为什么做这个课题'),
    ('02', '国内外研究现状', '推荐系统发展脉络'),
    ('03', '研究内容与目标', '三路算法 + 动态混合'),
    ('04', '技术路线与方法', '分层架构 + 双通道鉴权'),
    ('05', '系统实现亮点', '双端应用 + 管理后台'),
    ('06', '可行性分析', '技术 / 数据 / 时间'),
    ('07', '进度安排', '16 周六阶段'),
    ('08', '预期成果', '系统 + 论文 + 评估'),
]

start_y = CONTENT_Y + Inches(1.4)
for i, (num, title, desc) in enumerate(toc_items):
    col = i % 2
    row = i // 2
    x = CONTENT_X + Inches(col * 6.35)
    y = start_y + Inches(row * 0.82)
    
    # 卡片
    card = add_rect(slide, x, y, Inches(6.05), Inches(0.72), fill_color=OBSIDIAN, line_color=GRAPHITE, line_width=1)
    
    # 编号
    add_text(slide, x + Inches(0.2), y + Inches(0.08), Inches(0.6), Inches(0.55),
             num, font_size=13, color=ACID_LIME, bold=True)
    # 标题
    add_text(slide, x + Inches(0.85), y + Inches(0.05), Inches(5), Inches(0.32),
             title, font_size=15, color=BONE, bold=True)
    # 描述
    add_text(slide, x + Inches(0.85), y + Inches(0.37), Inches(5), Inches(0.3),
             desc, font_size=11, color=FOG)


# ============================================================
# SLIDE 3: 课题背景
# ============================================================
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, VOID)
add_chrome(slide, 3, total_slides)
content_start = add_title(slide, '01 · BACKGROUND', '课题背景')

# 左侧：文字
left_x = CONTENT_X
left_w = Inches(7.8)

add_text(slide, left_x, content_start, left_w, Inches(0.6),
         '海量曲库下，用户迷失在选择中', font_size=26, color=PAPER, bold=True)

text_y = content_start + Inches(0.7)
paragraphs = [
    '数字音乐产业爆发式增长，曲库动辄上千万首。面对如此海量的资源，传统的排行榜、分类浏览、关键词搜索已无法满足用户个性化需求——"不知道自己想听什么"成为常态。',
    '推荐系统正是解决这一矛盾的核心技术，能够在没有明确查询的情况下，主动为用户推送可能感兴趣的内容。',
]
for p_text in paragraphs:
    add_text(slide, left_x, text_y, left_w, Inches(0.9), p_text, font_size=13.5, color=MIST)
    text_y += Inches(1.0)

# 右侧：四个 stat 卡片
right_x = CONTENT_X + left_w + Inches(0.35)
right_w = CONTENT_W - left_w - Inches(0.35)
stat_h = Inches(1.35)
stat_gap = Inches(0.22)
stat_w = (right_w - stat_gap) / 2

stats = [
    ('5亿+',     '全球在线音乐订阅用户'),
    ('1000w+',   '主流平台曲库规模（首）'),
    ('0%',       '传统浏览方式的个性化能力'),
    ('24/7',     '推荐系统持续在线服务'),
]

for i, (num, label) in enumerate(stats):
    col = i % 2
    row = i // 2
    x = right_x + stat_w * col + stat_gap * col
    y = content_start + stat_h * row + stat_gap * row
    
    card = add_rect(slide, x, y, stat_w, stat_h, fill_color=OBSIDIAN, line_color=GRAPHITE, line_width=1)
    # 左色条
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, Pt(3), stat_h)
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACID_LIME
    bar.line.fill.background()
    
    add_text(slide, x + Inches(0.25), y + Inches(0.2), stat_w - Inches(0.3), Inches(0.6),
             num, font_size=30, color=ACID_LIME, bold=True)
    add_text(slide, x + Inches(0.25), y + Inches(0.82), stat_w - Inches(0.3), Inches(0.4),
             label, font_size=11, color=FOG)


# ============================================================
# SLIDE 4: 研究意义
# ============================================================
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, VOID)
add_chrome(slide, 4, total_slides)
content_start = add_title(slide, '01 · SIGNIFICANCE', '研究意义')

cards_data = [
    ('理论意义', '深入探讨协同过滤与内容推荐的实现细节，提出加权融合的混合推荐策略，用冷启动场景对比实验验证混合策略相对单一算法的实际优势。', ACID_LIME),
    ('实践意义', '构建覆盖用户认证、歌曲管理、歌单收藏、播放交互、推荐展示的完整链路。同时提供 Thymeleaf Web 端和微信小程序端，后端 REST API 双通道服务。', SIGNAL_TEAL),
    ('工业价值', '内置推荐引擎管理后台，管理员可实时查看算法运行状态、用户分布和各算法单独推荐结果，便于调试和效果评估。', IRIS_VIOLET),
    ('工程完整', '区别于"只做算法原型"的常见毕设，本项目实现了完整的业务闭环，让推荐引擎在真实用户交互中发挥作用。', PULSE_GREEN),
]

start_y = content_start + Inches(0.2)
card_w = (CONTENT_W - Inches(0.35)) / 2
card_h = Inches(2.0)
for i, (title, body, accent) in enumerate(cards_data):
    col = i % 2
    row = i // 2
    x = CONTENT_X + card_w * col + Inches(0.35) * col
    y = start_y + card_h * row + Inches(0.3) * row
    
    card = add_rect(slide, x, y, card_w, card_h, fill_color=OBSIDIAN, line_color=GRAPHITE, line_width=1.2, radius=Inches(0.08))
    # 顶部色条
    top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, card_w, Pt(3))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = accent
    top_bar.line.fill.background()
    
    add_text(slide, x + Inches(0.25), y + Inches(0.3), card_w - Inches(0.4), Inches(0.5),
             title, font_size=20, color=PAPER, bold=True)
    add_text(slide, x + Inches(0.25), y + Inches(0.85), card_w - Inches(0.4), Inches(1.0),
             body, font_size=12.5, color=MIST)


# ============================================================
# SLIDE 5: 国内外研究现状
# ============================================================
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, VOID)
add_chrome(slide, 5, total_slides)
content_start = add_title(slide, '02 · STATE OF THE ART', '国内外研究现状')

items = [
    ('①', '协同过滤 CF', '最早广泛应用的推荐方法，分为 UserCF 与 ItemCF。Amazon 大规模应用 ItemCF 奠定其工业主流地位，但存在冷启动与数据稀疏两大硬伤。'),
    ('②', '内容推荐 CB', '独立于用户行为数据，不存在新物品冷启动问题，但推荐结果容易同质化，缺乏惊喜度。'),
    ('③', '混合推荐 Hybrid', '当前研究热点，通过加权融合、级联混合、特征组合等方式扬长避短。Spotify Discover Weekly 即是多信号融合产物。'),
    ('⚠', '现有研究不足', '学术论文多聚焦算法精度对比，较少关注工程完整性；毕设项目常简化为算法原型，缺少完整业务闭环。'),
]

start_y = content_start + Inches(0.2)
for i, (num, title, body) in enumerate(items):
    y = start_y + Inches(0.9) * i
    item_w = CONTENT_W
    add_rect(slide, CONTENT_X, y, item_w, Inches(0.78), fill_color=OBSIDIAN, line_color=GRAPHITE, line_width=1, radius=Inches(0.04))
    
    # 编号
    num_color = CORAL_RED if num == '⚠' else ACID_LIME
    add_text(slide, CONTENT_X + Inches(0.2), y + Inches(0.13), Inches(0.5), Inches(0.55),
             num, font_size=14, color=num_color, bold=True)
    # 标题
    add_text(slide, CONTENT_X + Inches(0.85), y + Inches(0.05), item_w - Inches(6), Inches(0.35),
             title, font_size=15, color=BONE, bold=True)
    # 正文
    add_text(slide, CONTENT_X + Inches(0.85), y + Inches(0.38), item_w - Inches(1.2), Inches(0.35),
             body, font_size=12.5, color=MIST)


# ============================================================
# SLIDE 6: 研究内容
# ============================================================
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, VOID)
add_chrome(slide, 6, total_slides)
content_start = add_title(slide, '03 · RESEARCH CONTENT', '研究内容')

# 6 个小卡片
cards = [
    ('ALGO · 01', '协同过滤', 'UserCF + ItemCF 双模式。皮尔逊相关系数为主，Jaccard 为辅的相似度融合。隐式反馈（点赞=2 / 播放=1）转换为偏好评分。', ACID_LIME),
    ('ALGO · 02', '内容推荐', '从用户交互歌曲提取风格标签构建用户画像向量，计算候选歌曲与用户画像的余弦相似度。', PULSE_GREEN),
    ('ALGO · 03', '混合推荐引擎', '四路加权融合（CF + CB + 热门 + 探索）。动态权重调整——冷启动 / 稀少 / 充足三阶段自适应。', SIGNAL_TEAL),
    ('DATA', '数据模型', '五大核心表：User、Song、Playlist、PlaylistSong、UserSongInteraction。隐式行为驱动推荐。', IRIS_VIOLET),
    ('AUTH', '双通道鉴权', 'Web 端 Spring Security 表单登录 + Session + CSRF；小程序端 JwtAuthFilter + Token 鉴权。', CORAL_RED),
    ('FE', '双端前端', 'Thymeleaf Web 端（Fragment 复用 + 自定义播放器）+ 微信小程序原生框架（WXML/WXSS）。', ACID_LIME),
]

start_y = content_start + Inches(0.1)
card_w = (CONTENT_W - Inches(0.35)) / 3
card_h = Inches(1.55)
for i, (tag, title, body, accent) in enumerate(cards):
    col = i % 3
    row = i // 3
    x = CONTENT_X + card_w * col + Inches(0.35) * col
    y = start_y + card_h * row + Inches(0.25) * row
    
    card = add_rect(slide, x, y, card_w, card_h, fill_color=OBSIDIAN, line_color=GRAPHITE, line_width=1, radius=Inches(0.06))
    # 左上小标记
    marker = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x + Inches(0.15), y + Inches(0.15), Inches(0.4), Pt(2))
    marker.fill.solid()
    marker.fill.fore_color.rgb = accent
    marker.line.fill.background()
    
    add_text(slide, x + Inches(0.15), y + Inches(0.28), card_w - Inches(0.3), Inches(0.25),
             tag, font_size=9, color=FOG)
    add_text(slide, x + Inches(0.15), y + Inches(0.5), card_w - Inches(0.3), Inches(0.35),
             title, font_size=16, color=BONE, bold=True)
    add_text(slide, x + Inches(0.15), y + Inches(0.88), card_w - Inches(0.3), Inches(0.6),
             body, font_size=11.5, color=MIST)


# ============================================================
# SLIDE 7: 研究目标
# ============================================================
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, VOID)
add_chrome(slide, 7, total_slides)
content_start = add_title(slide, '03 · OBJECTIVES', '研究目标')

objectives = [
    ('①', '算法量化评估', '采用留出法（Hold-Out，20%留作测试集）计算 Precision@K、Recall@K、NDCG@K，验证混合策略优于单一算法。'),
    ('②', '冷启动测试', '新用户冷启动场景下，专门测试热门推荐 + 随机打散兜底策略的有效性。'),
    ('③', '完整双端系统', '构建 Web 端 + 微信小程序端，后端 REST API 同时服务两端，实现真正的双端适配。'),
    ('④', '管理后台', '推荐引擎管理后台，支持实时监控、算法诊断、权重查看和一键评估。'),
    ('⑤', '工程优化', 'N+1 查询修复（批量 IN 查询 + 内存分组）、Gzip 压缩、静态资源 7 天缓存、DOM 引用缓存。'),
    ('⑥', '双通道鉴权', 'Web Session + 小程序 JWT Token 双通道，保证不同客户端的安全访问。'),
]

start_y = content_start + Inches(0.15)
card_w = (CONTENT_W - Inches(0.35)) / 2
card_h = Inches(1.5)
for i, (num, title, body) in enumerate(objectives):
    col = i % 2
    row = i // 2
    x = CONTENT_X + card_w * col + Inches(0.35) * col
    y = start_y + card_h * row + Inches(0.2) * row
    
    card = add_rect(slide, x, y, card_w, card_h, fill_color=OBSIDIAN, line_color=GRAPHITE, line_width=1, radius=Inches(0.06))
    
    # 编号
    add_text(slide, x + Inches(0.2), y + Inches(0.15), Inches(0.5), Inches(0.5),
             num, font_size=22, color=ACID_LIME, bold=True)
    # 标题
    add_text(slide, x + Inches(0.75), y + Inches(0.18), card_w - Inches(1), Inches(0.35),
             title, font_size=16, color=BONE, bold=True)
    # 正文
    add_text(slide, x + Inches(0.2), y + Inches(0.62), card_w - Inches(0.4), Inches(0.8),
             body, font_size=12, color=MIST)


# ============================================================
# SLIDE 8: 技术路线
# ============================================================
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, VOID)
add_chrome(slide, 8, total_slides)
content_start = add_title(slide, '04 · TECHNICAL ROUTE', '技术路线')

# 四层架构图，用原生形状
layers = [
    ('CLIENT', '双端前端  |  Thymeleaf Web + 微信小程序原生', IRIS_VIOLET),
    ('API', 'REST API / 页面渲染  |  SecurityConfig · JwtAuthFilter · CSRF + CORS', ACID_LIME),
    ('SERVICE', '业务 + 推荐引擎  |  协同过滤 / 内容推荐 / 混合推荐 / 热门 + 探索', PULSE_GREEN),
    ('DATA', '持久层  |  Spring Data JPA + MySQL 8.0 / Caffeine 本地缓存', SIGNAL_TEAL),
]

diagram_x = CONTENT_X + Inches(0.3)
diagram_w = CONTENT_W - Inches(0.6)
layer_h = Inches(0.9)
layer_gap = Inches(0.4)

for i, (label, content, color) in enumerate(layers):
    y = content_start + Inches(0.15) + i * (layer_h + layer_gap)
    
    # 带色的矩形
    rect = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, diagram_x, y, diagram_w, layer_h)
    rect.shadow.inherit = False
    rect.fill.solid()
    rect.fill.fore_color.rgb = OBSIDIAN
    rect.line.color.rgb = color
    rect.line.width = Pt(1.5)
    
    # 左侧色带
    band = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, diagram_x, y, Pt(4), layer_h)
    band.fill.solid()
    band.fill.fore_color.rgb = color
    band.line.fill.background()
    
    # 标签
    add_text(slide, diagram_x + Inches(0.25), y + Inches(0.18), Inches(1.6), Inches(0.35),
             label, font_size=11, color=color, bold=True)
    # 内容
    add_text(slide, diagram_x + Inches(1.85), y + Inches(0.22), diagram_w - Inches(2), Inches(0.5),
             content, font_size=14, color=BONE, bold=True)
    
    # 向下箭头
    if i < len(layers) - 1:
        arrow_y = y + layer_h + Pt(2)
        add_text(slide, diagram_x + diagram_w / 2 - Inches(0.1), arrow_y, Inches(0.2), Inches(0.35),
                 '▼', font_size=14, color=SMOKE, bold=True)


# ============================================================
# SLIDE 9: 系统实现亮点
# ============================================================
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, VOID)
add_chrome(slide, 9, total_slides)

# 顶部小标题
add_text(slide, CONTENT_X, CONTENT_Y, Inches(10), Inches(0.3),
         'FEATURES · HIGHLIGHTS', font_size=10, color=ACID_LIME, bold=True)
add_text(slide, CONTENT_X, CONTENT_Y + Inches(0.35), CONTENT_W, Inches(0.7),
         '系统实现亮点', font_size=32, color=PAPER, bold=True)
deco = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, CONTENT_X, CONTENT_Y + Inches(1.1), Inches(0.6), Pt(2.5))
deco.fill.solid()
deco.fill.fore_color.rgb = ACID_LIME
deco.line.fill.background()

highlight_y = CONTENT_Y + Inches(1.55)
highlight_h = SLIDE_H - highlight_y - Inches(0.6)
highlight_w = (CONTENT_W - Inches(0.35)) / 2

highlights = [
    {
        'tag': 'FEATURE · 01',
        'title': '双端架构，一套后端',
        'body1': '后端 REST API 同时服务于 Thymeleaf 服务端渲染 Web 端和微信小程序原生移动端，实现真正的双端适配，避免重复开发。',
        'body2': 'Web 端集成自定义 HTML5 Audio 播放器（播放/暂停、进度条、循环模式、队列管理）；小程序端封装 utils/request.js 统一 API 调用。',
        'chips': ['Thymeleaf Fragment', 'Web Music Player', 'WXML/WXSS', 'REST API'],
        'title_color': IRIS_VIOLET,
    },
    {
        'tag': 'FEATURE · 02',
        'title': '混合推荐引擎 · 动态权重自调节',
        'body1': '根据用户交互数据量动态调整四路推荐策略权重：',
        'body2': '• 冷启动：热门 50% + 随机 50%\n• 稀少 (≤5条)：内容 50% + CF 20%\n• 充足 (>5条)：CF 50% + 内容 20%',
        'chips': ['UserCF / ItemCF', 'Pearson + Jaccard', 'Cosine Sim', 'Dynamic Weight'],
        'title_color': SIGNAL_TEAL,
    },
]

for i, h in enumerate(highlights):
    x = CONTENT_X + highlight_w * i + Inches(0.35) * i
    y = highlight_y
    
    card = add_rect(slide, x, y, highlight_w, highlight_h, fill_color=OBSIDIAN, line_color=GRAPHITE, line_width=1, radius=Inches(0.06))
    
    # Tag
    add_text(slide, x + Inches(0.25), y + Inches(0.2), Inches(2.5), Inches(0.3),
             h['tag'], font_size=10, color=ACID_LIME, bold=True)
    
    # Title with underline
    add_text(slide, x + Inches(0.25), y + Inches(0.5), highlight_w - Inches(0.4), Inches(0.75),
             h['title'], font_size=20, color=PAPER, bold=True)
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x + Inches(0.25), y + Inches(1.28), Inches(0.5), Pt(2))
    line.fill.solid()
    line.fill.fore_color.rgb = h['title_color']
    line.line.fill.background()
    
    # Body
    add_text(slide, x + Inches(0.25), y + Inches(1.45), highlight_w - Inches(0.4), Inches(0.9),
             h['body1'], font_size=12.5, color=MIST)
    add_text(slide, x + Inches(0.25), y + Inches(2.3), highlight_w - Inches(0.4), Inches(1.2),
             h['body2'], font_size=12.5, color=BONE if i == 1 else MIST)
    
    # Chips
    chip_y = y + highlight_h - Inches(0.7)
    for j, chip in enumerate(h['chips']):
        chip_x = x + Inches(0.25) + j * Inches(1.7)
        chip_w = Inches(1.6)
        chip_h = Inches(0.35)
        chip_bg = add_rect(slide, chip_x, chip_y, chip_w, chip_h, fill_color=None, line_color=ACID_LIME, line_width=0.8)
        add_text(slide, chip_x, chip_y + Inches(0.05), chip_w, chip_h, chip, font_size=9, color=ACID_LIME, alignment=PP_ALIGN.CENTER)


# ============================================================
# SLIDE 10: 可行性分析
# ============================================================
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, VOID)
add_chrome(slide, 10, total_slides)
content_start = add_title(slide, '06 · FEASIBILITY', '可行性分析')

feas_items = [
    ('①', '技术可行性', ['Spring Boot / Spring Data JPA / Thymeleaf / Spring Security / Kaptcha 均为成熟开源组件（Apache 2.0）', '三种推荐算法数学原理清晰（向量相似度计算），实现难度适中', '项目骨架已搭建完成，核心模块开发进展顺利']),
    ('②', '数据可行性', ['Python 脚本生成模拟数据集：', '555 首歌曲 · 130 个用户 · 7393 条交互记录', '涵盖 12 种音乐风格', '留出法（20%）划分训练/测试集，确保评估客观']),
    ('③', '时间可行性', ['核心功能已全部实现', '剩余工作：系统测试 → 推荐算法效果评估 → 毕业论文撰写 → 答辩准备', '按 16 周周期，时间安排完全可控']),
]

start_y = content_start + Inches(0.2)
card_h = Inches(1.55)
for i, (num, title, bullets) in enumerate(feas_items):
    y = start_y + card_h * i + Inches(0.25) * i
    
    card = add_rect(slide, CONTENT_X, y, CONTENT_W, card_h, fill_color=OBSIDIAN, line_color=GRAPHITE, line_width=1, radius=Inches(0.06))
    
    # 左侧大编号
    add_text(slide, CONTENT_X + Inches(0.3), y + Inches(0.2), Inches(0.8), Inches(1.1),
             num, font_size=40, color=ACID_LIME, bold=True)
    # 标题
    add_text(slide, CONTENT_X + Inches(1.2), y + Inches(0.15), Inches(2.5), Inches(0.5),
             title, font_size=20, color=PAPER, bold=True)
    
    # 列表
    bullet_y = y + Inches(0.65)
    for b_text in bullets:
        # 高亮数据行
        if any(key in b_text for key in ['555', '130', '7393', '12 种']):
            color = ACID_LIME
            bold = True
        else:
            color = MIST
            bold = False
        add_text(slide, CONTENT_X + Inches(1.2), bullet_y, CONTENT_W - Inches(1.5), Inches(0.35),
                 '• ' + b_text, font_size=12, color=color, bold=bold)
        bullet_y += Inches(0.28)


# ============================================================
# SLIDE 11: 进度安排
# ============================================================
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, VOID)
add_chrome(slide, 11, total_slides)
content_start = add_title(slide, '07 · TIMELINE', '进度安排')

timeline = [
    ('WEEK 01 - 03', '文献调研与开题', '查阅推荐系统学术文献，调研主流音乐平台推荐机制，确定技术选型，完成开题报告。'),
    ('WEEK 04 - 06', '骨架搭建与基础功能', '搭建 Spring Boot 项目，设计五大核心表，实现双通道鉴权，完成验证码与歌曲基础管理。'),
    ('WEEK 07 - 09', '推荐引擎核心实现', '依次实现协同过滤（皮尔逊 + Jaccard）、内容推荐和混合推荐，完成 N+1 查询修复。'),
    ('WEEK 10 - 11', '业务完善与双端开发', '歌单系统、搜索、推荐管理后台；Thymeleaf Web 端模板 + REST API + 微信小程序前端。'),
    ('WEEK 12 - 13', '测试与评估', '推荐质量离线评估（留出法 + Precision/Recall/NDCG），40+ 端点自动化回归测试，性能测试。'),
    ('WEEK 14 - 16', '论文撰写与答辩', '按学校格式完成毕业论文，制作答辩 PPT，准备系统演示。'),
]

start_y = content_start + Inches(0.15)
card_w = (CONTENT_W - Inches(0.35)) / 3
card_h = Inches(1.35)
for i, (week, title, body) in enumerate(timeline):
    col = i % 3
    row = i // 3
    x = CONTENT_X + card_w * col + Inches(0.35) * col
    y = start_y + card_h * row + Inches(0.25) * row
    
    card = add_rect(slide, x, y, card_w, card_h, fill_color=OBSIDIAN, line_color=GRAPHITE, line_width=1, radius=Inches(0.06))
    
    # 阶段色（交替颜色）
    phase_colors = [IRIS_VIOLET, ACID_LIME, PULSE_GREEN, SIGNAL_TEAL, CORAL_RED, IRIS_VIOLET]
    accent = phase_colors[i]
    
    week_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x + Inches(0.15), y + Inches(0.12), Inches(1.3), Inches(0.35))
    week_box.fill.solid()
    week_box.fill.fore_color.rgb = accent
    week_box.line.fill.background()
    add_text(slide, x + Inches(0.15), y + Inches(0.12), Inches(1.3), Inches(0.35),
             week, font_size=9, color=VOID, bold=True, alignment=PP_ALIGN.CENTER)
    
    add_text(slide, x + Inches(0.15), y + Inches(0.52), card_w - Inches(0.3), Inches(0.35),
             title, font_size=15, color=BONE, bold=True)
    add_text(slide, x + Inches(0.15), y + Inches(0.85), card_w - Inches(0.3), Inches(0.45),
             body, font_size=10.5, color=MIST)


# ============================================================
# SLIDE 12: 预期成果
# ============================================================
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, VOID)
add_chrome(slide, 12, total_slides)
content_start = add_title(slide, 'EXPECTED OUTPUTS', '预期成果')

outputs = [
    ('01', '完整音乐推荐系统', 
     ['Thymeleaf Web 端 + 微信小程序端', '后端 Spring Boot REST API 同时服务两端', '内置混合推荐引擎与管理后台'],
     IRIS_VIOLET),
    ('02', '毕业论文（≥10000 字）',
     ['绪论 / 相关技术 / 系统设计', '推荐引擎实现 / 实验评估 / 总结展望', '符合南昌应用技术师范学院格式规范'],
     ACID_LIME),
    ('03', '推荐效果评估报告',
     ['基于留出法的离线评估', 'Precision@K / Recall@K / NDCG@K', '对比三种算法与混合策略推荐质量'],
     PULSE_GREEN),
]

start_y = content_start + Inches(0.2)
card_w = (CONTENT_W - Inches(0.35)) / 3
card_h = SLIDE_H - start_y - Inches(0.9)

for i, (num, title, bullets, color) in enumerate(outputs):
    x = CONTENT_X + card_w * i + Inches(0.35) * i
    y = start_y
    
    card = add_rect(slide, x, y, card_w, card_h, fill_color=OBSIDIAN, line_color=GRAPHITE, line_width=1, radius=Inches(0.08))
    
    # 大编号
    add_text(slide, x + Inches(0.25), y + Inches(0.15), Inches(2), Inches(0.8),
             num, font_size=48, color=color, bold=True)
    
    # 装饰线
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x + Inches(0.25), y + Inches(1.0), card_w - Inches(0.5), Pt(1))
    line.fill.solid()
    line.fill.fore_color.rgb = GRAPHITE
    line.line.fill.background()
    
    # 标题
    add_text(slide, x + Inches(0.25), y + Inches(1.15), card_w - Inches(0.4), Inches(0.8),
             title, font_size=18, color=PAPER, bold=True)
    
    # 列表
    body_y = y + Inches(2.1)
    for b_text in bullets:
        add_text(slide, x + Inches(0.25), body_y, card_w - Inches(0.4), Inches(0.35),
                 '• ' + b_text, font_size=11.5, color=MIST)
        body_y += Inches(0.3)


# ============================================================
# SLIDE 13: 致谢 / 关闭页
# ============================================================
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, VOID)

# 全屏装饰环
ring = slide.shapes.add_shape(MSO_SHAPE.OVAL, SLIDE_W/2 - Inches(3), SLIDE_H/2 - Inches(2.5), Inches(6), Inches(5))
ring.fill.background()
ring.line.color.rgb = GRAPHITE
ring.line.width = Pt(1.5)

# Thank you 主文字
add_text(slide, Inches(0.5), Inches(1.6), SLIDE_W - Inches(1), Inches(0.4),
         'THANK YOU', font_size=11, color=ACID_LIME, bold=True, alignment=PP_ALIGN.CENTER)

add_text(slide, Inches(0.5), Inches(2.1), SLIDE_W - Inches(1), Inches(1.2),
         '恳请各位老师', font_size=52, color=PAPER, bold=True, alignment=PP_ALIGN.CENTER)
add_text(slide, Inches(0.5), Inches(3.2), SLIDE_W - Inches(1), Inches(1.2),
         '批评指正', font_size=52, color=PAPER, bold=True, alignment=PP_ALIGN.CENTER)

# 装饰线
deco_ring = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, SLIDE_W/2 - Inches(0.4), Inches(4.55), Inches(0.8), Pt(2.5))
deco_ring.fill.solid()
deco_ring.fill.fore_color.rgb = ACID_LIME
deco_ring.line.fill.background()

add_text(slide, Inches(0.5), Inches(4.75), SLIDE_W - Inches(1), Inches(0.5),
         '欢迎提问  ·  Q & A', font_size=18, color=FOG, alignment=PP_ALIGN.CENTER)

# 底部 meta
meta_items = [('答辩人', '钟  靖'), ('学号', '120230730'), ('指导老师', '—— 老师')]
meta_y = Inches(5.6)
for i, (label, value) in enumerate(meta_items):
    total_w = Inches(8)
    x = SLIDE_W / 2 - total_w / 2 + total_w * i / len(meta_items)
    add_text(slide, x, meta_y, Inches(2.5), Inches(0.25),
             label, font_size=9, color=FOG, alignment=PP_ALIGN.CENTER)
    add_text(slide, x, meta_y + Inches(0.22), Inches(2.5), Inches(0.35),
             value, font_size=14, color=BONE, bold=True, alignment=PP_ALIGN.CENTER)


# ============================================================
# 保存
# ============================================================
output_path = r'd:\代码项目\毕业设计\defense\开题答辩_2026.pptx'
prs.save(output_path)
print(f"✅ 已生成: {output_path}")
print(f"   共 {len(prs.slides)} 页")
