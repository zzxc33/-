# -*- coding: utf-8 -*-
"""
开题答辩 PPT 生成脚本（8 页精简版 · 对齐开题报告 5 模块）
1. 选题依据及研究意义 → 背景 + 4 维意义
2. 选题研究现状
3. 研究内容（基本思路 + 技术路线） 拆两页
4. 论文提纲（含选题 + 主体框架）
5. 研究进程安排（含一稿/二稿/定稿）

风格：Linear 深色科技（黑底 + 荧光绿 acid-lime）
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
VOID     = RGBColor(0x08, 0x09, 0x0a)
CARBON   = RGBColor(0x0f, 0x10, 0x11)
OBSIDIAN = RGBColor(0x16, 0x17, 0x18)
GRAPHITE = RGBColor(0x23, 0x25, 0x2a)
SMOKE    = RGBColor(0x38, 0x3b, 0x3f)
FOG      = RGBColor(0x8a, 0x8f, 0x98)
MIST     = RGBColor(0xd0, 0xd6, 0xe0)
BONE     = RGBColor(0xe5, 0xe5, 0xe6)
PAPER    = RGBColor(0xff, 0xff, 0xff)

ACID_LIME   = RGBColor(0xe4, 0xf2, 0x22)
PULSE_GREEN = RGBColor(0x27, 0xa6, 0x44)
SIGNAL_TEAL = RGBColor(0x02, 0xb8, 0xcc)
IRIS_VIOLET = RGBColor(0x63, 0x66, 0xf1)
CORAL_RED   = RGBColor(0xeb, 0x57, 0x57)

# ============================================================
# 尺寸常量
# ============================================================
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
MARGIN_X = Inches(0.7)
MARGIN_Y = Inches(0.55)
CONTENT_X = MARGIN_X
CONTENT_Y = MARGIN_Y + Inches(0.4)
CONTENT_W = SLIDE_W - MARGIN_X * 2
CONTENT_H = SLIDE_H - MARGIN_Y * 2 - Inches(0.5)
TOTAL = 8

# ============================================================
# 辅助函数
# ============================================================
def set_slide_bg(slide, color):
    fill = slide.background.fill; fill.solid(); fill.fore_color.rgb = color

def add_rect(slide, x, y, w, h, fill_color=None, line_color=None, line_width=None, radius=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE, x, y, w, h)
    shape.shadow.inherit = False
    if fill_color:
        shape.fill.solid(); shape.fill.fore_color.rgb = fill_color
    else: shape.fill.background()
    if line_color:
        shape.line.color.rgb = line_color
        if line_width: shape.line.width = Pt(line_width)
    else: shape.line.fill.background()
    return shape

def _set_ea(run, font_name):
    rPr = run._r.get_or_add_rPr()
    ea = rPr.find(qn('a:ea'))
    if ea is None: ea = etree.SubElement(rPr, qn('a:ea'))
    ea.set('typeface', font_name)

def add_text(slide, x, y, w, h, text, font_size=14, color=MIST, bold=False, alignment=PP_ALIGN.LEFT, font_name='微软雅黑'):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Emu(0)
    if isinstance(text, list):
        for i, line in enumerate(text):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = alignment
            run = p.add_run(); run.text = line
            run.font.size = Pt(font_size); run.font.bold = bold
            run.font.color.rgb = color; run.font.name = font_name
            _set_ea(run, font_name)
    else:
        p = tf.paragraphs[0]; p.alignment = alignment
        run = p.add_run(); run.text = text
        run.font.size = Pt(font_size); run.font.bold = bold
        run.font.color.rgb = color; run.font.name = font_name
        _set_ea(run, font_name)
    return tb

def add_chrome(slide, page_num, section='开题答辩 · OPENING DEFENSE'):
    # 顶部细线
    top = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(0.38), SLIDE_W, Pt(1.2))
    top.fill.solid(); top.fill.fore_color.rgb = SMOKE; top.line.fill.background()
    # 荧光点
    dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.7), Inches(0.25), Inches(0.15), Inches(0.15))
    dot.fill.solid(); dot.fill.fore_color.rgb = ACID_LIME; dot.line.fill.background()
    add_text(slide, Inches(0.95), Inches(0.18), Inches(6), Inches(0.35),
             'MUSIC · RECOMMENDATION · 2026', font_size=10, color=FOG)
    add_text(slide, SLIDE_W - Inches(3), Inches(0.18), Inches(2.3), Inches(0.35),
             section, font_size=10, color=FOG, alignment=PP_ALIGN.RIGHT)
    # 底部细线
    bot = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, SLIDE_H - Inches(0.45), SLIDE_W, Pt(1.2))
    bot.fill.solid(); bot.fill.fore_color.rgb = SMOKE; bot.line.fill.background()
    add_text(slide, Inches(0.7), SLIDE_H - Inches(0.42), Inches(7), Inches(0.35),
             '音乐资源推荐与歌单管理系统', font_size=10, color=FOG)
    page_str = f"{page_num:02d} / {TOTAL:02d}"
    add_text(slide, SLIDE_W - Inches(3), SLIDE_H - Inches(0.42), Inches(2.3), Inches(0.35),
             page_str, font_size=10, color=FOG, alignment=PP_ALIGN.RIGHT)
    add_text(slide, SLIDE_W - Inches(2.65), SLIDE_H - Inches(0.42), Inches(0.6), Inches(0.35),
             f"{page_num:02d}", font_size=10, color=ACID_LIME, bold=True, alignment=PP_ALIGN.RIGHT)

def add_kicker_title(slide, kicker, title):
    add_text(slide, CONTENT_X, CONTENT_Y, Inches(10), Inches(0.3),
             kicker, font_size=10, color=ACID_LIME, bold=True)
    add_text(slide, CONTENT_X, CONTENT_Y + Inches(0.35), CONTENT_W, Inches(0.65),
             title, font_size=28, color=PAPER, bold=True)
    deco = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, CONTENT_X, CONTENT_Y + Inches(1.0), Inches(0.5), Pt(2.5))
    deco.fill.solid(); deco.fill.fore_color.rgb = ACID_LIME; deco.line.fill.background()
    return CONTENT_Y + Inches(1.25)

# ============================================================
# 创建演示文稿
# ============================================================
prs = Presentation()
prs.slide_width = SLIDE_W
prs.slide_height = SLIDE_H
blank_layout = prs.slide_layouts[6]

# ============================================================
# SLIDE 1: 封面
# ============================================================
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, VOID)

ring = slide.shapes.add_shape(MSO_SHAPE.OVAL, SLIDE_W - Inches(3.5), Inches(1.8), Inches(4.5), Inches(4.5))
ring.fill.background(); ring.line.color.rgb = GRAPHITE; ring.line.width = Pt(2)
ring2 = slide.shapes.add_shape(MSO_SHAPE.OVAL, SLIDE_W - Inches(3.1), Inches(2.2), Inches(3.7), Inches(3.7))
ring2.fill.background(); ring2.line.color.rgb = ACID_LIME; ring2.line.width = Pt(1.2); ring2.line.dash_style = 4

add_text(slide, Inches(0.8), Inches(2.4), Inches(7), Inches(0.4),
         'UNDERGRADUATE THESIS · 2026', font_size=11, color=ACID_LIME, bold=True)
deco_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(2.85), Inches(0.6), Pt(2.5))
deco_bar.fill.solid(); deco_bar.fill.fore_color.rgb = ACID_LIME; deco_bar.line.fill.background()

add_text(slide, Inches(0.8), Inches(3.05), Inches(9.5), Inches(1.4),
         '音乐资源推荐与歌单管理系统', font_size=40, color=PAPER, bold=True)
# 改副标题（按用户之前要求）
add_text(slide, Inches(0.8), Inches(4.5), Inches(10), Inches(0.5),
         '基于协同过滤与内容推荐的混合推荐系统研究', font_size=20, color=FOG)

sep = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(5.25), Inches(2.5), Pt(1))
sep.fill.solid(); sep.fill.fore_color.rgb = GRAPHITE; sep.line.fill.background()

meta_data = [
    ('答辩人', '钟  靖'),
    ('学　号', '120230730'),
    ('指导老师', '—— 老师'),
    ('学　校', '南昌应用技术师范学院'),
]
for i, (label, value) in enumerate(meta_data):
    col = i % 2; row = i // 2
    x = Inches(0.8) + Inches(col * 3.2); y = Inches(5.5) + Inches(row * 0.6)
    add_text(slide, x, y, Inches(1.5), Inches(0.3), label, font_size=9, color=FOG)
    add_text(slide, x, y + Inches(0.25), Inches(2.5), Inches(0.35), value, font_size=14, color=BONE, bold=True)


# ============================================================
# SLIDE 2: 选题依据及研究意义（模块 1）
# ============================================================
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, VOID)
add_chrome(slide, 2, '模块一 · 选题依据及研究意义')
content_start = add_kicker_title(slide, 'MODULE 01 · BACKGROUND & SIGNIFICANCE', '选题依据及研究意义')

# 左侧文字
left_x = CONTENT_X; left_w = Inches(7.8)
add_text(slide, left_x, content_start, left_w, Inches(0.5),
         '海量曲库下，"不知道自己想听什么"成常态', font_size=20, color=PAPER, bold=True)
text_y = content_start + Inches(0.55)
paras = [
    '数字音乐曲库规模达上千万首，传统排行榜/分类/搜索已无法满足个性化需求。推荐系统是解决信息过载的核心技术。',
    '单一算法各有缺陷：协同过滤有冷启动；内容推荐缺多样性；深度学习训练成本高。混合策略可扬长避短。',
]
for p_text in paras:
    add_text(slide, left_x, text_y, left_w, Inches(0.75), p_text, font_size=12.5, color=MIST)
    text_y += Inches(0.82)

# 右侧：数据 + 意义
right_x = CONTENT_X + left_w + Inches(0.35)
right_w = CONTENT_W - left_w - Inches(0.35)

# 2 个 stat 紧凑版
stats = [('5亿+', '订阅用户'), ('1000w+', '曲库规模')]
stat_h = Inches(0.85)
for i, (num, label) in enumerate(stats):
    y = content_start + Inches(0.15) + i * (stat_h + Inches(0.15))
    c = add_rect(slide, right_x, y, right_w, stat_h, fill_color=OBSIDIAN, line_color=GRAPHITE, line_width=1)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, right_x, y, Pt(3), stat_h)
    bar.fill.solid(); bar.fill.fore_color.rgb = ACID_LIME; bar.line.fill.background()
    add_text(slide, right_x + Inches(0.25), y + Inches(0.15), right_w - Inches(0.3), Inches(0.45),
             num, font_size=26, color=ACID_LIME, bold=True)
    add_text(slide, right_x + Inches(0.25), y + Inches(0.58), right_w - Inches(0.3), Inches(0.25),
             label, font_size=10, color=FOG)

# 下面 2×2 意义小卡片（更紧凑）
sig_y = content_start + Inches(2.35)
sig_h = Inches(1.35)
sig_w = (right_w - Inches(0.18)) / 2
sigs = [
    ('理论', 'CF+CB加权融合，冷启动对比实验', ACID_LIME),
    ('实践', 'Web + 小程序 双端一套后端', SIGNAL_TEAL),
    ('工业', '推荐引擎管理后台实时监控', IRIS_VIOLET),
    ('工程', '完整业务闭环而非算法原型', PULSE_GREEN),
]
for i, (t, b, ac) in enumerate(sigs):
    col = i % 2; row = i // 2
    x = right_x + sig_w * col + Inches(0.18) * col
    y = sig_y + sig_h * row + Inches(0.15) * row
    add_rect(slide, x, y, sig_w, sig_h, fill_color=OBSIDIAN, line_color=GRAPHITE, line_width=1, radius=Inches(0.05))
    top = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, sig_w, Pt(2.5))
    top.fill.solid(); top.fill.fore_color.rgb = ac; top.line.fill.background()
    add_text(slide, x + Inches(0.2), y + Inches(0.18), sig_w - Inches(0.3), Inches(0.35),
             t, font_size=15, color=PAPER, bold=True)
    add_text(slide, x + Inches(0.2), y + Inches(0.55), sig_w - Inches(0.3), Inches(0.7),
             b, font_size=10.5, color=MIST)


# ============================================================
# SLIDE 3: 选题研究现状（模块 2）
# ============================================================
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, VOID)
add_chrome(slide, 3, '模块二 · 选题研究现状')
content_start = add_kicker_title(slide, 'MODULE 02 · STATE OF THE ART', '选题研究现状')

items = [
    ('①', '协同过滤 CF', '最早广泛应用的推荐方法。UserCF / ItemCF 两种范式。Amazon 大规模应用 ItemCF 奠定工业主流地位。硬伤：冷启动 + 数据稀疏。'),
    ('②', '内容推荐 CB', '独立于用户行为数据，不存在新物品冷启动问题。缺点：推荐同质化，缺乏惊喜度。'),
    ('③', '混合推荐', '加权融合、级联混合、特征组合等方式扬长避短。Spotify Discover Weekly 即是多信号融合产物。深度学习训练成本高、可解释性弱。'),
    ('⚠', '现有不足', '学术论文多聚焦算法精度对比，少关注工程完整性；毕设项目常简化为算法原型，缺少完整业务闭环。'),
]

start_y = content_start + Inches(0.05)
for i, (num, title, body) in enumerate(items):
    y = start_y + Inches(0.85) * i
    add_rect(slide, CONTENT_X, y, CONTENT_W, Inches(0.75), fill_color=OBSIDIAN, line_color=GRAPHITE, line_width=1, radius=Inches(0.04))
    num_color = CORAL_RED if num == '⚠' else ACID_LIME
    add_text(slide, CONTENT_X + Inches(0.2), y + Inches(0.12), Inches(0.5), Inches(0.55),
             num, font_size=14, color=num_color, bold=True)
    add_text(slide, CONTENT_X + Inches(0.85), y + Inches(0.03), Inches(3), Inches(0.35),
             title, font_size=15, color=BONE, bold=True)
    add_text(slide, CONTENT_X + Inches(0.85), y + Inches(0.36), CONTENT_W - Inches(1.2), Inches(0.35),
             body, font_size=12.5, color=MIST)


# ============================================================
# SLIDE 4: 研究内容·基本思路（模块 3，第一页）
# ============================================================
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, VOID)
add_chrome(slide, 4, '模块三 · 研究内容（基本思路）')
content_start = add_kicker_title(slide, 'MODULE 03 · RESEARCH CONTENT', '研究内容 · 基本思路')

# 左侧：3 个算法模块（紧凑 2 行）
algo_x = CONTENT_X
algo_w = Inches(7.8)
algo_y = content_start
add_text(slide, algo_x, algo_y, algo_w, Inches(0.3),
         '核心算法三路', font_size=12, color=ACID_LIME, bold=True)
algo_y += Inches(0.35)

algos = [
    ('协同过滤', 'UserCF + ItemCF。皮尔逊相关系数（Jaccard 退化），隐式反馈（点赞=2 / 播放=1）。', ACID_LIME),
    ('内容推荐', '风格标签提取 → 用户画像向量 → 余弦相似度计算，独立于用户行为数据。', PULSE_GREEN),
    ('混合推荐引擎', '四路加权融合（CF + CB + 热门 + 探索）。动态权重：冷启动 / 稀少 / 充足 三阶段自适应。', SIGNAL_TEAL),
]
for i, (t, b, ac) in enumerate(algos):
    y = algo_y + Inches(0.68) * i
    add_rect(slide, algo_x, y, algo_w, Inches(0.58), fill_color=OBSIDIAN, line_color=GRAPHITE, line_width=1, radius=Inches(0.04))
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, algo_x, y, Pt(3), Inches(0.58))
    bar.fill.solid(); bar.fill.fore_color.rgb = ac; bar.line.fill.background()
    add_text(slide, algo_x + Inches(0.18), y + Inches(0.06), Inches(2.2), Inches(0.28),
             t, font_size=13, color=BONE, bold=True)
    add_text(slide, algo_x + Inches(2.35), y + Inches(0.1), algo_w - Inches(2.5), Inches(0.4),
             b, font_size=11.5, color=MIST)

# 右侧：工程 3 项（数据/鉴权/前端）+ 6 目标 紧凑
right_x = CONTENT_X + algo_w + Inches(0.35)
right_w = CONTENT_W - algo_w - Inches(0.35)

# 顶部 3 项工程
eng_y = algo_y
eng_h = Inches(0.55)
engs = [('数据模型', '5 表 + 隐式交互'), ('双通道鉴权', 'Session + JWT'), ('双端前端', 'Web + 小程序')]
for i, (t, b) in enumerate(engs):
    y = eng_y + eng_h * i + Inches(0.12) * i
    add_rect(slide, right_x, y, right_w, eng_h, fill_color=OBSIDIAN, line_color=GRAPHITE, line_width=1, radius=Inches(0.04))
    add_text(slide, right_x + Inches(0.15), y + Inches(0.05), right_w - Inches(0.25), Inches(0.25),
             t, font_size=12, color=ACID_LIME, bold=True)
    add_text(slide, right_x + Inches(0.15), y + Inches(0.27), right_w - Inches(0.25), Inches(0.25),
             b, font_size=10.5, color=MIST)

# 6 个研究目标（紧凑 grid，2×3 小块）
obj_y = eng_y + Inches(2.1)
obj_h = Inches(1.2)
obj_w = (right_w - Inches(0.18)) / 2
add_text(slide, right_x, obj_y, right_w, Inches(0.3),
         '研究目标（6 项）', font_size=12, color=ACID_LIME, bold=True)
obj_y += Inches(0.3)
objs = [
    ('①', '算法量化评估'),
    ('②', '冷启动测试'),
    ('③', '双端完整系统'),
    ('④', '推荐管理后台'),
    ('⑤', '系统工程优化'),
    ('⑥', '双通道鉴权'),
]
for i, (num, t) in enumerate(objs):
    col = i % 2; row = i // 2
    x = right_x + obj_w * col + Inches(0.18) * col
    y = obj_y + obj_h * row + Inches(0.12) * row
    add_rect(slide, x, y, obj_w, obj_h, fill_color=OBSIDIAN, line_color=GRAPHITE, line_width=1, radius=Inches(0.05))
    add_text(slide, x + Inches(0.15), y + Inches(0.1), Inches(0.4), Inches(0.45),
             num, font_size=18, color=ACID_LIME, bold=True)
    add_text(slide, x + Inches(0.55), y + Inches(0.15), obj_w - Inches(0.7), Inches(0.9),
             t, font_size=12, color=BONE, bold=True)


# ============================================================
# SLIDE 5: 研究内容·技术路线（模块 3，第二页）
# ============================================================
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, VOID)
add_chrome(slide, 5, '模块三 · 研究内容（技术路线）')
content_start = add_kicker_title(slide, 'MODULE 03 · TECH ROUTE & METHOD', '研究内容 · 技术路线与方法')

# 左：四层架构
arch_x = CONTENT_X; arch_w = Inches(7.8)
layers = [
    ('CLIENT', '双端前端  |  Thymeleaf Web + 微信小程序', IRIS_VIOLET),
    ('API', 'REST / 页面  |  Spring Security · JwtAuthFilter · CSRF+CORS', ACID_LIME),
    ('SERVICE', '业务 + 推荐引擎  |  CF / CB / 混合 / 热门 + 探索', PULSE_GREEN),
    ('DATA', '持久层  |  Spring Data JPA + MySQL 8.0 + Caffeine', SIGNAL_TEAL),
]
layer_h = Inches(0.8)
layer_gap = Inches(0.3)
for i, (label, content, color) in enumerate(layers):
    y = content_start + i * (layer_h + layer_gap)
    rect = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, arch_x, y, arch_w, layer_h)
    rect.shadow.inherit = False
    rect.fill.solid(); rect.fill.fore_color.rgb = OBSIDIAN
    rect.line.color.rgb = color; rect.line.width = Pt(1.5)
    band = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, arch_x, y, Pt(4), layer_h)
    band.fill.solid(); band.fill.fore_color.rgb = color; band.line.fill.background()
    add_text(slide, arch_x + Inches(0.25), y + Inches(0.15), Inches(1.6), Inches(0.3),
             label, font_size=11, color=color, bold=True)
    add_text(slide, arch_x + Inches(1.85), y + Inches(0.18), arch_w - Inches(2), Inches(0.45),
             content, font_size=13, color=BONE, bold=True)
    if i < len(layers) - 1:
        add_text(slide, arch_x + arch_w / 2 - Inches(0.1), y + layer_h + Pt(0.5), Inches(0.2), Inches(0.3),
                 '▼', font_size=12, color=SMOKE, bold=True)

# 右：技术方法 + 可行性（紧凑）
right_x = CONTENT_X + arch_w + Inches(0.35)
right_w = CONTENT_W - arch_w - Inches(0.35)

add_text(slide, right_x, content_start, right_w, Inches(0.3),
         '研究方法', font_size=12, color=ACID_LIME, bold=True)
y = content_start + Inches(0.32)
methods = [
    '协同过滤：皮尔逊+Jaccard 融合',
    '内容推荐：余弦相似度 + 用户画像',
    '混合策略：四路加权 + 动态权重',
    '评估：留出法 20% · P/R/NDCG',
]
for m in methods:
    add_text(slide, right_x, y, right_w, Inches(0.3),
             '• ' + m, font_size=10.5, color=MIST)
    y += Inches(0.26)

add_text(slide, right_x, y + Inches(0.15), right_w, Inches(0.3),
         '可行性', font_size=12, color=ACID_LIME, bold=True)
y += Inches(0.48)
feas = [
    ('技术', 'Spring Boot 全家桶成熟可用'),
    ('数据', 'Python 生成 555 歌 / 130 用户 / 7393 交互'),
    ('时间', '核心功能已全部实现'),
]
for label, body in feas:
    add_text(slide, right_x, y, Inches(0.7), Inches(0.3), label, font_size=10, color=ACID_LIME, bold=True)
    add_text(slide, right_x + Inches(0.7), y, right_w - Inches(0.8), Inches(0.3),
             body, font_size=10.5, color=MIST)
    y += Inches(0.32)


# ============================================================
# SLIDE 6: 论文提纲（模块 4 · 含选题 + 主体框架）
# ============================================================
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, VOID)
add_chrome(slide, 6, '模块四 · 论文提纲')
content_start = add_kicker_title(slide, 'MODULE 04 · THESIS OUTLINE', '论文提纲')

# 左侧：选题信息
left_x = CONTENT_X; left_w = Inches(4.2)
add_text(slide, left_x, content_start, left_w, Inches(0.3),
         '论文选题', font_size=12, color=ACID_LIME, bold=True)
add_rect(slide, left_x, content_start + Inches(0.35), left_w, Inches(1.6), fill_color=OBSIDIAN, line_color=GRAPHITE, line_width=1, radius=Inches(0.05))
add_text(slide, left_x + Inches(0.18), content_start + Inches(0.5), left_w - Inches(0.3), Inches(1.3),
         ['音乐资源推荐与歌单管理系统设计与实现',
          '',
          '—— 基于 Spring Boot 的混合推荐引擎与双端应用'],
         font_size=12.5, color=BONE, bold=True)

# 右侧：论文主体框架（7 章树状）
right_x = CONTENT_X + left_w + Inches(0.35)
right_w = CONTENT_W - left_w - Inches(0.35)
add_text(slide, right_x, content_start, right_w, Inches(0.3),
         '论文主体框架（7 章）', font_size=12, color=ACID_LIME, bold=True)

chapters = [
    ('第1章 引言', '研究背景 · 研究意义 · 国内外现状 · 本文工作', IRIS_VIOLET),
    ('第2章 相关技术', 'Spring Boot 3.2 · Spring Security · 推荐算法理论（CF / CB / 混合）', PULSE_GREEN),
    ('第3章 系统分析与设计', '需求分析 · 总体架构 · 数据库设计（5 表 ER 图）· 鉴权方案', SIGNAL_TEAL),
    ('第4章 推荐引擎核心实现', '协同过滤（皮尔逊+Jaccard / UserCF+ItemCF）· 内容推荐 · 四路混合 · 动态权重', ACID_LIME),
    ('第5章 系统实现', '后端分层实现 · Thymeleaf Web 端 · 微信小程序端 · 推荐管理后台', IRIS_VIOLET),
    ('第6章 实验结果与分析', '留出法评估 · Precision/Recall/NDCG · 三算法对比 · 冷启动测试', CORAL_RED),
    ('第7章 总结与展望', '工作总结 · 不足分析 · 未来方向', PULSE_GREEN),
]

ch_y = content_start + Inches(0.35)
ch_h = Inches(0.55)
for i, (ch_title, ch_body, ac) in enumerate(chapters):
    y = ch_y + ch_h * i + Inches(0.07) * i
    add_rect(slide, right_x, y, right_w, ch_h, fill_color=OBSIDIAN, line_color=GRAPHITE, line_width=1, radius=Inches(0.03))
    band = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, right_x, y, Pt(3), ch_h)
    band.fill.solid(); band.fill.fore_color.rgb = ac; band.line.fill.background()
    add_text(slide, right_x + Inches(0.15), y + Inches(0.04), Inches(2.6), Inches(0.28),
             ch_title, font_size=12, color=BONE, bold=True)
    add_text(slide, right_x + Inches(2.7), y + Inches(0.1), right_w - Inches(2.85), Inches(0.38),
             ch_body, font_size=10.5, color=MIST)


# ============================================================
# SLIDE 7: 研究进程安排（模块 5 · 含一稿/二稿/定稿）
# ============================================================
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, VOID)
add_chrome(slide, 7, '模块五 · 研究进程安排')
content_start = add_kicker_title(slide, 'MODULE 05 · TIMELINE', '研究进程安排')

# 上半：6 阶段进度（3×2 紧凑 grid）
timeline = [
    ('WEEK 01-03', '文献调研·开题', '推荐系统文献 · 平台调研 · 技术选型 · 开题报告'),
    ('WEEK 04-06', '骨架搭建', 'Spring Boot · 5 表设计 · 双通道鉴权 · 验证码 · CRUD'),
    ('WEEK 07-09', '推荐引擎核心', 'CF（皮尔逊+Jaccard）· 内容推荐 · 混合 · N+1 修复'),
    ('WEEK 10-11', '业务完善·双端', '歌单 · 搜索 · 管理后台 · Thymeleaf · REST · 小程序'),
    ('WEEK 12-13', '测试·评估', '留出法评估 · P/R/NDCG · 40+ 端点回归 · 性能测试'),
    ('WEEK 14-16', '论文·答辩', '格式合规 · 推荐引擎章节 · 实验评估章节 · PPT · 系统演示'),
]
card_w = (CONTENT_W - Inches(0.35)) / 3
card_h = Inches(1.15)
phase_colors = [IRIS_VIOLET, ACID_LIME, PULSE_GREEN, SIGNAL_TEAL, CORAL_RED, IRIS_VIOLET]
tl_y = content_start
for i, (week, title, body) in enumerate(timeline):
    col = i % 3; row = i // 3
    x = CONTENT_X + card_w * col + Inches(0.35) * col
    y = tl_y + card_h * row + Inches(0.15) * row
    add_rect(slide, x, y, card_w, card_h, fill_color=OBSIDIAN, line_color=GRAPHITE, line_width=1, radius=Inches(0.05))
    accent = phase_colors[i]
    week_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x + Inches(0.12), y + Inches(0.1), Inches(1.3), Inches(0.3))
    week_box.fill.solid(); week_box.fill.fore_color.rgb = accent; week_box.line.fill.background()
    add_text(slide, x + Inches(0.12), y + Inches(0.1), Inches(1.3), Inches(0.3),
             week, font_size=9, color=VOID, bold=True, alignment=PP_ALIGN.CENTER)
    add_text(slide, x + Inches(0.12), y + Inches(0.48), card_w - Inches(0.25), Inches(0.28),
             title, font_size=13, color=BONE, bold=True)
    add_text(slide, x + Inches(0.12), y + Inches(0.75), card_w - Inches(0.25), Inches(0.35),
             body, font_size=10, color=MIST)

# 下半：一稿 / 二稿 / 定稿 时间节点
milestone_y = tl_y + card_h * 2 + Inches(0.35) + Inches(0.15)
add_text(slide, CONTENT_X, milestone_y, Inches(3), Inches(0.3),
         '论文撰写里程碑', font_size=12, color=ACID_LIME, bold=True)
ms_y = milestone_y + Inches(0.35)

# 三个节点横向
ms_items = [
    ('WEEK 13', '一稿完成', '系统实现 + 实验结果章节成稿', IRIS_VIOLET),
    ('WEEK 15', '二稿完成', '格式整改 + 数据补全 + 评阅反馈处理', SIGNAL_TEAL),
    ('WEEK 16', '定稿答辩', '查重过审 · 排版定稿 · 制作答辩 PPT', ACID_LIME),
]
ms_w = (CONTENT_W - Inches(0.35)) / 3
ms_h = Inches(0.7)
for i, (week, title, body, ac) in enumerate(ms_items):
    x = CONTENT_X + ms_w * i + Inches(0.35) * i
    y = ms_y
    add_rect(slide, x, y, ms_w, ms_h, fill_color=OBSIDIAN, line_color=ac, line_width=1.5, radius=Inches(0.05))
    # 小圆点标识
    dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, x + Inches(0.25), y + Inches(0.18), Inches(0.25), Inches(0.25))
    dot.fill.solid(); dot.fill.fore_color.rgb = ac; dot.line.fill.background()
    add_text(slide, x + Inches(0.58), y + Inches(0.12), Inches(1), Inches(0.25),
             week, font_size=11, color=ac, bold=True)
    add_text(slide, x + Inches(0.58), y + Inches(0.35), ms_w - Inches(0.7), Inches(0.25),
             title + ' · ' + body, font_size=10.5, color=MIST)


# ============================================================
# SLIDE 8: 致谢 Q&A
# ============================================================
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, VOID)

ring = slide.shapes.add_shape(MSO_SHAPE.OVAL, SLIDE_W/2 - Inches(3), SLIDE_H/2 - Inches(2.5), Inches(6), Inches(5))
ring.fill.background(); ring.line.color.rgb = GRAPHITE; ring.line.width = Pt(1.5)

add_text(slide, Inches(0.5), Inches(1.6), SLIDE_W - Inches(1), Inches(0.4),
         'THANK YOU', font_size=11, color=ACID_LIME, bold=True, alignment=PP_ALIGN.CENTER)
add_text(slide, Inches(0.5), Inches(2.1), SLIDE_W - Inches(1), Inches(1.2),
         '恳请各位老师', font_size=52, color=PAPER, bold=True, alignment=PP_ALIGN.CENTER)
add_text(slide, Inches(0.5), Inches(3.2), SLIDE_W - Inches(1), Inches(1.2),
         '批评指正', font_size=52, color=PAPER, bold=True, alignment=PP_ALIGN.CENTER)
deco = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, SLIDE_W/2 - Inches(0.4), Inches(4.55), Inches(0.8), Pt(2.5))
deco.fill.solid(); deco.fill.fore_color.rgb = ACID_LIME; deco.line.fill.background()
add_text(slide, Inches(0.5), Inches(4.75), SLIDE_W - Inches(1), Inches(0.5),
         '欢迎提问  ·  Q & A', font_size=18, color=FOG, alignment=PP_ALIGN.CENTER)

meta_items = [('答辩人', '钟  靖'), ('学号', '120230730'), ('指导老师', '—— 老师')]
meta_y = Inches(5.6)
for i, (label, value) in enumerate(meta_items):
    total_w = Inches(8)
    x = SLIDE_W / 2 - total_w / 2 + total_w * i / len(meta_items)
    add_text(slide, x, meta_y, Inches(2.5), Inches(0.25), label, font_size=9, color=FOG, alignment=PP_ALIGN.CENTER)
    add_text(slide, x, meta_y + Inches(0.22), Inches(2.5), Inches(0.35),
             value, font_size=14, color=BONE, bold=True, alignment=PP_ALIGN.CENTER)


# ============================================================
# 保存
# ============================================================
output_path = r'd:\代码项目\毕业设计\defense\开题答辩_8页_2026.pptx'
prs.save(output_path)
print(f"✅ 已生成: {output_path}")
print(f"   共 {len(prs.slides)} 页，对齐开题报告 5 模块")
