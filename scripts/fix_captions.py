"""分步修复 - 先修图 1.2 保存，再修图 2.2 保存"""
import copy, docx
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

DOCX = r'd:\代码项目\毕业设计\docs\JavaEE期末大作业_音乐推荐系统分析报告.docx'
d = docx.Document(DOCX)

def make_caption_p(text):
    new_p = OxmlElement('w:p')
    pPr = OxmlElement('w:pPr')
    jc = OxmlElement('w:jc'); jc.set(qn('w:val'), 'center'); pPr.append(jc)
    rPr = OxmlElement('w:rPr')
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'), 'FangSong')
    rFonts.set(qn('w:hAnsi'), 'FangSong')
    rFonts.set(qn('w:eastAsia'), 'FangSong')
    rPr.append(rFonts)
    sz = OxmlElement('w:sz'); sz.set(qn('w:val'), '18'); rPr.append(sz)
    pPr.append(rPr)
    new_p.append(pPr)
    run = OxmlElement('w:r')
    run_rPr = OxmlElement('w:rPr')
    run_rPr.append(copy.deepcopy(rFonts))
    run_rPr.append(copy.deepcopy(sz))
    run.append(run_rPr)
    t = OxmlElement('w:t'); t.set(qn('xml:space'), 'preserve'); t.text = text
    run.append(t); new_p.append(run)
    return new_p


# ========================================
# Step 1: 修复图 1.2
#  p[34] 当前混合了文字 run 和图片 run
#  只保留含 drawing 的那个 run
# ========================================
print("Step 1: 修复图 1.2")
p34 = d.paragraphs[34]

# 分离图片 run 和文字 run
img_run = None
text_runs = []
for child in list(p34._p):
    if child.tag == qn('w:r'):
        blips = child.findall('.//' + qn('a:blip'))
        if blips:
            img_run = child
        else:
            text_runs.append(child)

print(f"  删除文字 run {len(text_runs)} 个，保留图片 run")
for tr in text_runs:
    p34._p.remove(tr)

# 确保 p[34] 居中
pPr = p34._p.find(qn('w:pPr'))
if pPr is None:
    pPr = OxmlElement('w:pPr'); p34._p.insert(0, pPr)
jc = pPr.find(qn('w:jc'))
if jc is None:
    jc = OxmlElement('w:jc'); pPr.append(jc)
jc.set(qn('w:val'), 'center')

# 在 p[34] 后插入图注
caption_p = make_caption_p("图 1.2  项目包结构与各包职责")
p34._p.addnext(caption_p)

# 保存 Step 1
d.save(DOCX)
print("  ✅ 图 1.2 修复完成并保存")
del d  # 释放


# ========================================
# Step 2: 重新加载，修复图 2.2
# ========================================
print("\nStep 2: 修复图 2.2")
d = docx.Document(DOCX)

# 重新找段落索引（因为插入了新段落，索引可能变了）
# 搜索：哪段是 "图 2.2 播放歌曲核心流程"
# 哪段含图片 rId16（原始图 2.2 的图片）
caption_22_idx = None
img_22_idx = None
for i, p in enumerate(d.paragraphs):
    txt = p.text.strip()
    blips = p._element.findall('.//' + qn('a:blip'))
    # 图注文字
    if '图 2.2' in txt and 'SongServiceImpl.recordPlay' in txt:
        caption_22_idx = i
    # 图片段落：找 rId16 或紧跟在图 2.1 图注之后那张
    for b in blips:
        rid = b.get(qn('r:embed'))
        # 原始图 2.2 是 rId16，但插入了新段落 rId 可能不变
        # 我们用另一种方式：在图 2.1 之后的第二张图就是图 2.2
        pass

# 更简单：按顺序找。先找图 2.1 的位置，然后往后找
prev_img_idx = None
caption_21_idx = None
for i, p in enumerate(d.paragraphs):
    txt = p.text.strip()
    blips = p._element.findall('.//' + qn('a:blip'))
    if '图 2.1' in txt and '分层调用' in txt:
        caption_21_idx = i
        break

print(f"  图 2.1 图注在 p[{caption_21_idx}]")

# 从 caption_21_idx 开始往后找图片段落和图注文字
for i in range(caption_21_idx, len(d.paragraphs)):
    p = d.paragraphs[i]
    txt = p.text.strip()
    blips = p._element.findall('.//' + qn('a:blip'))
    if blips and img_22_idx is None:
        img_22_idx = i
        print(f"  图 2.2 图片在 p[{i}]")
    if '图 2.2' in txt and 'SongServiceImpl.recordPlay' in txt:
        caption_22_idx = i
        print(f"  图 2.2 原图注在 p[{i}]")

print(f"  caption_22_idx={caption_22_idx}, img_22_idx={img_22_idx}")

# 情况 A：图注在图片上方（caption_22_idx < img_22_idx）→ 删除上方的图注，在图片下方新建
# 情况 B：图注在图片下方（img_22_idx < caption_22_idx）→ 已经正确，跳过
if caption_22_idx is not None and img_22_idx is not None:
    if caption_22_idx < img_22_idx:
        print(f"  图注在图片上方（p[{caption_22_idx}] < p[{img_22_idx}]），需要移动到下方")
        
        # 1) 从原文提取图注文字
        p_cap = d.paragraphs[caption_22_idx]
        cap_text = p_cap.text.strip()
        print(f"  提取图注: {cap_text}")
        
        # 2) 删除原位置的图注段落（从后往前删避免索引变化）
        p_cap._p.getparent().remove(p_cap._p)
        print(f"  已删除原位置图注")
        
        # 3) 因为删除了一个段落，img_22_idx 现在指向的段落已经变成了原来的下一个
        #    我们需要重新找到图片段落
        #    更稳妥：直接用删除前保存的 elem 引用
        #    但删除后元素已经脱离树了，所以我们重新找一次
        for j, p in enumerate(d.paragraphs):
            blips = p._element.findall('.//' + qn('a:blip'))
            if blips:
                # 检查是不是图 2.2 那张（不是图 2.1 的）
                # 找 caption_21_idx 之后的第一张图片就是图 2.2
                if j > caption_21_idx:
                    img_p = p
                    print(f"  重新定位图片在 p[{j}]")
                    break
        
        # 4) 在图片段落后面插入新的图注
        new_cap = make_caption_p(cap_text)
        img_p._p.addnext(new_cap)
        print(f"  已在图片下方插入新图注")
        
        # 给新图注加居中
        # (make_caption_p 已经加了 center jc)
    else:
        print(f"  图注已在图片下方，无需修复")

d.save(DOCX)
print(f"\n✅ 全部完成并保存: {DOCX}")

# 最终验证
print("\n=== 三张图最终位置 ===")
d = docx.Document(DOCX)
for i, p in enumerate(d.paragraphs):
    blips = p._element.findall('.//' + qn('a:blip'))
    txt = p.text.strip()
    if blips or '图' in txt[:3]:
        marker = 'IMG' if blips else '   '
        print(f'[{i}] {marker} align={str(p.alignment):10s} | {repr(txt[:90])}')
