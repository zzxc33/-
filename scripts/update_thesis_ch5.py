# -*- coding: utf-8 -*-
"""
update_thesis_ch5.py
--------------------
将 Markdown 草稿（第5章 Node2Vec 增强版）插入到现有毕业论文的第5章位置，
替换原第5章内容，并在参考文献中追加 Node2Vec / WRF 两条文献。

南昌应用技术师范学院毕设格式：
- 一级标题：小二号黑体居中；二级：小三号黑体居中；三级：四号黑体左顶格
- 正文：宋体小四(12pt)，固定行距 25pt，首行缩进 2 字符
- 表格：三线表（顶线、表头分隔、底线）；表号小五号宋体居中；表注小五号宋体居中
- 代码块：Consolas 9pt，浅灰底，带边框

python-docx 限制：
- LaTeX 公式无法自动转 Word OMath，统一作为"公式占位块"插入，文中保留 $$...$$ 原文，
  方便后续在 Word 中手动 Alt+= 转换。
"""

import os
import re
import copy
from pathlib import Path

from docx import Document
from docx.shared import Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml

# ---------------------------------------------------------------------------
# 路径
# ---------------------------------------------------------------------------
ROOT = Path(r"d:\代码项目\毕业设计")
DOCX_PATH = ROOT / "docs" / "钟靖120230730毕业论文.docx"
MD_PATH = ROOT / "docs" / "第5章_推荐引擎核心实现_Node2Vec版.md"
OUT_PATH = ROOT / "docs" / "钟靖120230730毕业论文.docx"  # 原地覆盖（已含备份建议）

BACKUP_PATH = ROOT / "docs" / "钟靖120230730毕业论文.backup_ch5.docx"

# ---------------------------------------------------------------------------
# 工具函数：格式辅助
# ---------------------------------------------------------------------------
CN_FONT = "宋体"
GB_FONT = "Times New Roman"
CODE_FONT = "Consolas"


def _set_run_font(run, cn=CN_FONT, en=GB_FONT, size_pt=12, bold=False):
    """同时设置中文字体和西文字体，避免 Word 中英混排时字体错乱。"""
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    # 确保 rPr 存在
    r = run._element
    rPr = r.find(qn("w:rPr"))
    if rPr is None:
        rPr = parse_xml(f'<w:rPr {nsdecls("w")}></w:rPr>')
        r.insert(0, rPr)
    # 确保 rFonts 存在
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = parse_xml(
            f'<w:rFonts {nsdecls("w")} '
            f'w:eastAsia="{cn}" w:ascii="{en}" w:hAnsi="{en}"/>'
        )
        rPr.insert(0, rFonts)
    else:
        rFonts.set(qn("w:eastAsia"), cn)
        rFonts.set(qn("w:ascii"), en)
        rFonts.set(qn("w:hAnsi"), en)


def _clear_runs(paragraph):
    """清空段落里的所有 run。"""
    p = paragraph._element
    for child in list(p):
        if child.tag.endswith("}r"):
            p.remove(child)


def _make_paragraph_format(
    paragraph,
    first_line_indent_chars=2,
    line_spacing_pt=25,
    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    space_before=Pt(0),
    space_after=Pt(0),
):
    fmt = paragraph.paragraph_format
    fmt.alignment = align
    fmt.first_line_indent = Pt(first_line_indent_chars * 12)  # 2 字符 ≈ 2 * 12pt
    fmt.line_spacing = Pt(line_spacing_pt)
    fmt.line_spacing_rule = 4  # WD_LINE_SPACING.EXACTLY = 4
    fmt.space_before = space_before
    fmt.space_after = space_after
    fmt.space_within_line = Pt(0)


def _clear_paragraph_format(paragraph):
    """重置段落格式（避免沿用原段落的 Heading 样式）。"""
    pPr = paragraph._element.get_or_add_pPr()
    # 删除所有子元素除了 listPr（这里没有）
    for child in list(pPr):
        pPr.remove(child)


def _add_body_paragraph(doc, text, first_indent=True):
    """添加一段正文：宋体小四 12pt，固定行距 25pt，两端对齐。"""
    p = doc.add_paragraph()
    _clear_paragraph_format(p)
    _make_paragraph_format(
        p,
        first_line_indent_chars=2 if first_indent else 0,
        line_spacing_pt=25,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    if text:
        # 保留 LaTeX 公式原样，后续在 Word 里 Alt+= 转
        run = p.add_run(text)
        _set_run_font(run, size_pt=12, bold=False)
    return p


def _add_heading1(doc, text):
    """一级标题：小二号黑体居中。"""
    p = doc.add_paragraph()
    _clear_paragraph_format(p)
    _make_paragraph_format(
        p,
        first_line_indent_chars=0,
        line_spacing_pt=25,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_before=Pt(0),
        space_after=Pt(0),
    )
    run = p.add_run(text)
    _set_run_font(run, cn="黑体", en="Times New Roman", size_pt=18, bold=True)
    return p


def _add_heading2(doc, text):
    """二级标题：小三号黑体居中。"""
    p = doc.add_paragraph()
    _clear_paragraph_format(p)
    _make_paragraph_format(
        p,
        first_line_indent_chars=0,
        line_spacing_pt=25,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_before=Pt(0),
        space_after=Pt(0),
    )
    run = p.add_run(text)
    _set_run_font(run, cn="黑体", en="Times New Roman", size_pt=15, bold=True)
    return p


def _add_heading3(doc, text):
    """三级标题：四号黑体左顶格。"""
    p = doc.add_paragraph()
    _clear_paragraph_format(p)
    _make_paragraph_format(
        p,
        first_line_indent_chars=0,
        line_spacing_pt=25,
        align=WD_ALIGN_PARAGRAPH.LEFT,
        space_before=Pt(0),
        space_after=Pt(0),
    )
    run = p.add_run(text)
    _set_run_font(run, cn="黑体", en="Times New Roman", size_pt=14, bold=True)
    return p


def _add_code_block(doc, code_lines):
    """代码块：Consolas 9pt，浅灰底，带边框。"""
    # 合并所有代码行
    text = "\n".join(code_lines)
    # python-docx 无法直接给段落加边框和底纹，需要用 XML 手动注入
    p = doc.add_paragraph()
    _clear_paragraph_format(p)
    # 左对齐，不缩进，小行距
    fmt = p.paragraph_format
    fmt.alignment = WD_ALIGN_PARAGRAPH.LEFT
    fmt.first_line_indent = Pt(0)
    fmt.line_spacing = Pt(11)
    fmt.line_spacing_rule = 4
    fmt.space_before = Pt(6)
    fmt.space_after = Pt(6)

    run = p.add_run(text)
    run.font.name = CODE_FONT
    run.font.size = Pt(9)
    # 中英都用 Consolas
    run._element.rPr.rFonts.set(qn("w:eastAsia"), CODE_FONT)
    run._element.rPr.rFonts.set(qn("w:ascii"), CODE_FONT)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), CODE_FONT)

    # 添加浅灰底 + 细边框（XML）
    pPr = p._element.get_or_add_pPr()
    shd_xml = (
        f'<w:shd {nsdecls("w")} w:fill="F2F2F2" w:val="clear"/>'
    )
    pPr.append(parse_xml(shd_xml))
    pBdr_xml = (
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="4" w:space="4" w:color="BFBFBF"/>'
        f'  <w:left w:val="single" w:sz="4" w:space="4" w:color="BFBFBF"/>'
        f'  <w:bottom w:val="single" w:sz="4" w:space="4" w:color="BFBFBF"/>'
        f'  <w:right w:val="single" w:sz="4" w:space="4" w:color="BFBFBF"/>'
        f'</w:pBdr>'
    )
    pPr.append(parse_xml(pBdr_xml))
    return p


def _add_table_with_three_lines(doc, header_row, data_rows, table_no=None, caption=None):
    """
    三线表：顶线（1.5pt 粗）、表头下分隔线（1.5pt）、底线（1.5pt），无竖线。
    表号在表上方居中（小五号宋体）；表注在表下方居中（小五号宋体）。
    """
    # 表号
    if table_no:
        p = doc.add_paragraph()
        _clear_paragraph_format(p)
        _make_paragraph_format(p, first_line_indent_chars=0,
                               line_spacing_pt=20,
                               align=WD_ALIGN_PARAGRAPH.CENTER)
        run = p.add_run(table_no)
        _set_run_font(run, size_pt=9, bold=False)

    # 创建表格
    n_rows = 1 + len(data_rows)
    n_cols = len(header_row)
    table = doc.add_table(rows=n_rows, cols=n_cols)
    table.style = "Table Grid"   # 先设成 table grid，后面逐个单元格处理边线
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # 填充表头
    for ci, cell_text in enumerate(header_row):
        cell = table.rows[0].cells[ci]
        cell.text = ""
        p = cell.paragraphs[0]
        _clear_paragraph_format(p)
        _make_paragraph_format(p, first_line_indent_chars=0,
                               line_spacing_pt=20,
                               align=WD_ALIGN_PARAGRAPH.CENTER)
        run = p.add_run(cell_text)
        _set_run_font(run, size_pt=10.5, bold=True)

    # 填充数据
    for ri, row in enumerate(data_rows, start=1):
        for ci, cell_text in enumerate(row):
            cell = table.rows[ri].cells[ci]
            cell.text = ""
            p = cell.paragraphs[0]
            _clear_paragraph_format(p)
            _make_paragraph_format(p, first_line_indent_chars=0,
                                   line_spacing_pt=20,
                                   align=WD_ALIGN_PARAGRAPH.CENTER)
            run = p.add_run(cell_text)
            _set_run_font(run, size_pt=10.5, bold=False)

    # 设置三线表边框：顶线 + 表头底边线 + 底线，无竖线无内线
    tbl_pr = table._tbl.tblPr
    tbl_borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top    w:val="single" w:sz="16" w:space="0" w:color="000000"/>'  # 1.5pt = 16 eighths
        f'  <w:left   w:val="none"/>'
        f'  <w:bottom w:val="single" w:sz="16" w:space="0" w:color="000000"/>'
        f'  <w:right  w:val="none"/>'
        f'  <w:insideH w:val="none"/>'
        f'  <w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tbl_pr.append(tbl_borders)

    # 表头下再加一条线（在第 1 行 cells 的 tcBorders 里加 bottom）
    first_row = table.rows[0]._tr
    for tc in first_row.findall(qn("w:tc")):
        tc_pr = tc.get_or_add_tcPr()
        tc_borders = parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'  <w:bottom w:val="single" w:sz="16" w:space="0" w:color="000000"/>'
            f'</w:tcBorders>'
        )
        tc_pr.append(tc_borders)

    # 表注
    if caption:
        p = doc.add_paragraph()
        _clear_paragraph_format(p)
        _make_paragraph_format(p, first_line_indent_chars=0,
                               line_spacing_pt=20,
                               align=WD_ALIGN_PARAGRAPH.CENTER)
        run = p.add_run(caption)
        _set_run_font(run, size_pt=9, bold=False)

    return table


# ---------------------------------------------------------------------------
# Markdown 解析：简单版本，仅支持本 md 文件实际用到的语法
# ---------------------------------------------------------------------------
def parse_markdown(md_text: str):
    """
    返回一个 token 列表，每个 token 是一个 dict：
      - {"type": "heading1|2|3", "text": "..."}
      - {"type": "body", "text": "..."}          # 普通正文
      - {"type": "formula", "text": "..."}       # $$...$$ 块级公式（已剥离 $$）
      - {"type": "code", "lines": [...]}
      - {"type": "table", "header": [...], "rows": [...]}
      - {"type": "ref_heading"}                  # 参考文献标题（忽略，不写到 doc）
    """
    tokens = []
    lines = md_text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]

        # 空行 / 分隔线 / 注释开头
        if line.strip() == "" or line.strip() == "---" or line.strip().startswith(">"):
            i += 1
            continue

        # 代码块 ```
        if line.strip().startswith("```"):
            i += 1
            code_lines = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1  # 跳过闭合 ```
            tokens.append({"type": "code", "lines": code_lines})
            continue

        # ---------------------------------------------------------------------
        # 先处理"参考文献 section"：遇到就吞掉到 md 末尾（里面的 [14]/[15]
        # 由脚本后续单独插入 doc，不随章节正文写入）
        # ---------------------------------------------------------------------
        if line.strip().startswith("##") and "参考文献" in line:
            i += 1
            while i < len(lines):
                nxt = lines[i]
                if (
                    nxt.strip().startswith("##")
                    or nxt.strip().startswith("#")
                ):
                    break
                i += 1
            continue

        # 一级标题 # xxx
        if line.startswith("# ") and not line.startswith("## "):
            tokens.append({"type": "heading1", "text": line[2:].strip()})
            i += 1
            continue

        # 标题
        if line.startswith("## "):
            tokens.append({"type": "heading2", "text": line[3:].strip()})
            i += 1
            continue
        if line.startswith("### "):
            tokens.append({"type": "heading3", "text": line[4:].strip()})
            i += 1
            continue

        # Markdown 表格：以 | 开头
        if line.lstrip().startswith("|"):
            header_line = line.strip()
            sep_line = lines[i + 1].strip() if i + 1 < len(lines) else ""
            if re.match(r"^\|.*\|\s*$", header_line) and re.match(r"^\|[\s\-|:]+\|\s*$", sep_line):
                header = [c.strip() for c in header_line.strip("|").split("|")]
                rows = []
                i += 2
                while i < len(lines) and lines[i].strip().startswith("|"):
                    row = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                    rows.append(row)
                    i += 1
                tokens.append({"type": "table", "header": header, "rows": rows})
                continue

        # 公式块：$$ ... $$（可能跨多行，也可能一行）
        if line.strip().startswith("$$"):
            formula_parts = []
            # 去掉开头的 $$
            rest = line.strip()[2:]
            if rest and rest != "$$":
                # 单行闭合
                if rest.endswith("$$"):
                    formula_parts.append(rest[:-2])
                    i += 1
                else:
                    formula_parts.append(rest)
                    i += 1
                    while i < len(lines):
                        t = lines[i]
                        if t.strip().endswith("$$"):
                            formula_parts.append(t.strip()[:-2])
                            i += 1
                            break
                        formula_parts.append(t)
                        i += 1
            else:
                i += 1
                while i < len(lines):
                    t = lines[i]
                    if t.strip().startswith("$$"):
                        i += 1
                        break
                    formula_parts.append(t)
                    i += 1
            tokens.append({"type": "formula", "text": "\n".join(formula_parts).strip()})
            continue

        # 带缩进的列表项（保留原样写入正文）
        # 正文段落：收集到空行前
        para_lines = [line]
        i += 1
        while i < len(lines):
            nxt = lines[i]
            if (
                nxt.strip() == ""
                or nxt.strip() == "---"
                or nxt.strip().startswith(">")
                or nxt.startswith("##")
                or nxt.startswith("###")
                or nxt.strip().startswith("```")
                or nxt.strip().startswith("$$")
                or nxt.strip().startswith("|")
            ):
                break
            para_lines.append(nxt)
            i += 1
        # 合并段落：移除行内多余空白（但保留 LaTeX 原样）
        joined = " ".join(p.strip() for p in para_lines).strip()
        # 如果段落中包含行内公式 $...$ 也保留原样，后续手动转
        if joined:
            tokens.append({"type": "body", "text": joined})
        continue

    return tokens


# ---------------------------------------------------------------------------
# 核心：删除段落 + 插入新段
# ---------------------------------------------------------------------------
def _delete_paragraph(doc, paragraph):
    p = paragraph._element
    p.getparent().remove(p)
    p._p = p._element = None


def _find_body_start_paragraph(doc):
    """正文起点 = 文档里最后一个 Heading 1 '第1章'（目录里有一个，正文里有一个）。"""
    last = None
    for p in doc.paragraphs:
        if p.style.name == "Heading 1" and "第1章" in p.text:
            last = p
    return last


def _find_section_paragraphs(doc):
    """返回 (ch5_start, ch5_end_exclusive, ref_start, ref_last, thanks_start) 的索引。"""
    paras = doc.paragraphs
    body_start_p = _find_body_start_paragraph(doc)
    if body_start_p is None:
        print("WARN: 找不到正文里的第1章")
        return None, None, None, None, None
    body_xml = body_start_p._p  # 用 XML 元素做比较
    body_start = None
    for i, p in enumerate(paras):
        if p._p is body_xml:
            body_start = i
            break
    if body_start is None:
        # fallback: 用文本+style 双重匹配
        for i, p in enumerate(paras):
            if p.style.name == "Heading 1" and "第1章" in p.text:
                body_start = i  # 取最后一个
        # 上一个循环里它会一直覆盖 body_start，所以最终就是最后一个
        pass
    print(f"[定位] 正文起点（最后一个第1章）: 段落 {body_start}")

    ch5_start = ch5_end = None
    ref_start = None
    thanks_start = None

    for i, p in enumerate(paras):
        if i < body_start:
            continue
        t = p.text.strip()
        if p.style.name != "Heading 1":
            continue
        if ch5_start is None and "第5章" in t:
            ch5_start = i
            continue
        if ch5_start is not None and ch5_end is None and "第6章" in t:
            ch5_end = i  # exclusive
            continue
        if ref_start is None and "参考文献" in t:
            ref_start = i
            continue
        if thanks_start is None and t.replace(" ", "") == "致谢":
            thanks_start = i
            continue

    # 参考文献里的最后一条正文（在致谢之前）
    ref_last = None
    if ref_start is not None and thanks_start is not None:
        for i in range(ref_start + 1, thanks_start):
            t = paras[i].text.strip()
            if t and paras[i].style.name != "Heading 1":
                ref_last = i

    return ch5_start, ch5_end, ref_start, ref_last, thanks_start


def _get_all_paragraphs_and_tables(doc):
    """
    python-docx 的 doc.paragraphs 只包含段落，不包含表格单元格。
    我们需要遍历文档 body 中的所有 p 和 tbl 元素，保持原始顺序。
    这里返回一个混合列表，每项是 ("p", paragraph) 或 ("tbl", table_element)。
    """
    body = doc.element.body
    items = []
    ns = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    for child in body:
        tag = child.tag.rsplit("}", 1)[-1]
        if tag == "p":
            # 找到对应的 Paragraph 对象
            # doc.paragraphs 会自动遍历所有 p；这里用 pPr 后的关系保持一致太麻烦，
            # 我们改为用 body 里所有 p 的列表来定位
            pass
    # 简单稳妥方案：按 paras 原始顺序取 Paragraph 对象
    return [("p", p) for p in doc.paragraphs]


def main():
    # 0. 备份
    import shutil
    shutil.copy2(DOCX_PATH, BACKUP_PATH)
    print(f"[备份] 已备份到 {BACKUP_PATH}")

    # 1. 加载文档
    doc = Document(str(DOCX_PATH))

    # 2. 定位章节
    ch5_start, ch5_end, ref_start, ref_last, thanks_start = _find_section_paragraphs(doc)
    print(f"[定位] 第5章起点段落索引: {ch5_start}")
    print(f"[定位] 第6章起点段落索引(=第5章删除终点, 不含): {ch5_end}")
    print(f"[定位] 参考文献标题段落索引: {ref_start}")
    print(f"[定位] 最后一条参考文献索引: {ref_last}")
    print(f"[定位] 致谢标题段落索引: {thanks_start}")

    if ch5_start is None or ch5_end is None:
        print("ERROR: 未找到第5章或第6章标题，abort")
        return 1

    # 3. 读取 Markdown
    md_text = MD_PATH.read_text(encoding="utf-8")
    tokens = parse_markdown(md_text)
    print(f"[解析] Markdown 共生成 {len(tokens)} 个 token")
    for t in tokens[:10]:
        print(f"       {t['type']}: {t.get('text', t.get('lines', t.get('header', '')))[:60]}")
    print("       ...")

    # 4. 删除原第5章段落（从 ch5_start 到 ch5_end-1，共 ch5_end-ch5_start 段）
    paras_to_delete = list(doc.paragraphs)[ch5_start:ch5_end]
    print(f"[删除] 将删除 {len(paras_to_delete)} 个段落（原第5章内容）")
    for p in paras_to_delete:
        _delete_paragraph(doc, p)

    # 5. 重新定位（删除后索引已变）——我们要把新章节插到"第6章"之前
    # python-docx 没有方便的 insert_before API，所以用一个"占位段落 + move"的方式
    # 简单办法：找到当前第6章的 Paragraph 对象，把新段落逐个 insert_before 它
    # 但 python-docx Paragraph 没有 insert_before，需要操作 XML
    # 策略：把第5章的 heading1 重新加入，然后依次把所有新内容插到"当前文档最后段落"之后
    # 不对，必须插在第6章之前。让我们在删除后重新找第6章的 Heading 1

    # 5.1 重新找第6章 / 参考文献 / 致谢
    # python-docx 删除后对象身份可能变，改用"文本+样式双重匹配"直接从 doc.paragraphs 迭代。
    # 目录里有一份，正文里有一份。我们用"先找到第一个第5章（应该是目录），再找其后面的第5章"来锚正文。
    # 更简单：先找到"参考文献"出现 2 次（目录+正文），正文的那次之后紧跟着是致谢；或者直接
    # 用"正文第6章 = 最后一个 Heading 1 '第6章'" 这个规律（和第1章同理）。

    def _last_heading_with_text(doc, keyword):
        last = None
        for p in doc.paragraphs:
            if p.style.name == "Heading 1" and keyword in p.text:
                last = p
        return last

    p_ch6 = _last_heading_with_text(doc, "第6章")
    p_ref = _last_heading_with_text(doc, "参考文献")
    p_thanks_for_refs = _last_heading_with_text(doc, "致谢")

    print(f"[重新定位] 正文第6章段落文本: {p_ch6.text if p_ch6 else 'None'}")

    def _insert_paragraph_before(doc, before_paragraph):
        """
        在 before_paragraph 之前插入一个空段落并返回它。
        python-docx 的 add_paragraph 默认 append 到文档末尾，这里操作 XML。
        """
        new_p_xml = parse_xml(f'<w:p {nsdecls("w")}><w:pPr></w:pPr></w:p>')
        before_paragraph._p.addprevious(new_p_xml)
        # 通过 body 重新找到这个新段落（python-docx 没有从 XML 反查 Paragraph 的 API 给我们）
        # 简单方式：遍历 doc.paragraphs 找那个没有 text 且位置在 before_paragraph 前最近的
        for p in doc.paragraphs:
            if p._p is new_p_xml:
                return p
        # fallback：遍历 body
        body = doc.element.body
        for child in body:
            if child is new_p_xml:
                from docx.text.paragraph import Paragraph
                return Paragraph(child, doc)
        raise RuntimeError("插入段落失败")

    def _insert_table_before(doc, before_paragraph, header_row, data_rows,
                             table_no=None, caption=None):
        """在 before_paragraph 之前插入一个三线表 + 可选表号/表注。"""
        # 先插表号（如果有）
        # 再插表
        # 再插表注（如果有）
        # 表号
        if table_no:
            tp = _insert_paragraph_before(doc, before_paragraph)
            _clear_paragraph_format(tp)
            _make_paragraph_format(tp, first_line_indent_chars=0,
                                   line_spacing_pt=20,
                                   align=WD_ALIGN_PARAGRAPH.CENTER)
            run = tp.add_run(table_no)
            _set_run_font(run, size_pt=9, bold=False)

        # 建表：add_table 默认 append 到末尾，所以我们：
        # 1) 先 add_table（临时在末尾）
        # 2) 把它的 XML 节点 move 到 before_paragraph 之前
        n_cols = len(header_row)
        n_rows = 1 + len(data_rows)
        tmp_table = doc.add_table(rows=n_rows, cols=n_cols)
        tbl_xml = tmp_table._tbl
        before_paragraph._p.addprevious(tbl_xml)
        # 现在 tmp_table 就是我们要的表，但位置正确
        table = tmp_table
        table.style = "Table Grid"
        table.alignment = WD_TABLE_ALIGNMENT.CENTER

        # 填充表头
        for ci, cell_text in enumerate(header_row):
            cell = table.rows[0].cells[ci]
            cell.text = ""
            p = cell.paragraphs[0]
            _clear_paragraph_format(p)
            _make_paragraph_format(p, first_line_indent_chars=0,
                                   line_spacing_pt=20,
                                   align=WD_ALIGN_PARAGRAPH.CENTER)
            run = p.add_run(cell_text)
            _set_run_font(run, size_pt=10.5, bold=True)

        for ri, row in enumerate(data_rows, start=1):
            for ci, cell_text in enumerate(row):
                cell = table.rows[ri].cells[ci]
                cell.text = ""
                p = cell.paragraphs[0]
                _clear_paragraph_format(p)
                _make_paragraph_format(p, first_line_indent_chars=0,
                                       line_spacing_pt=20,
                                       align=WD_ALIGN_PARAGRAPH.CENTER)
                run = p.add_run(cell_text)
                _set_run_font(run, size_pt=10.5, bold=False)

        tbl_pr = table._tbl.tblPr
        tbl_borders = parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'  <w:top    w:val="single" w:sz="16" w:space="0" w:color="000000"/>'
            f'  <w:left   w:val="none"/>'
            f'  <w:bottom w:val="single" w:sz="16" w:space="0" w:color="000000"/>'
            f'  <w:right  w:val="none"/>'
            f'  <w:insideH w:val="none"/>'
            f'  <w:insideV w:val="none"/>'
            f'</w:tblBorders>'
        )
        tbl_pr.append(tbl_borders)
        first_row = table.rows[0]._tr
        for tc in first_row.findall(qn("w:tc")):
            tc_pr = tc.get_or_add_tcPr()
            tc_borders = parse_xml(
                f'<w:tcBorders {nsdecls("w")}>'
                f'  <w:bottom w:val="single" w:sz="16" w:space="0" w:color="000000"/>'
                f'</w:tcBorders>'
            )
            tc_pr.append(tc_borders)

        # 表注
        if caption:
            cp = _insert_paragraph_before(doc, before_paragraph)
            _clear_paragraph_format(cp)
            _make_paragraph_format(cp, first_line_indent_chars=0,
                                   line_spacing_pt=20,
                                   align=WD_ALIGN_PARAGRAPH.CENTER)
            run = cp.add_run(caption)
            _set_run_font(run, size_pt=9, bold=False)

        return table

    # 6. 依次生成 tokens 并 insert_before(p_ch6)
    # 注意顺序：必须从最后一个 token 开始向前插，否则顺序会反
    # 更简单方式：用一个"游标段落"，每次 insert_before(游标)，然后游标更新为刚插入的那个
    # 但段落和表格都是 XML 节点，可以混排
    # 策略：先把所有段落/表格节点都 append 到 doc 末尾（临时），然后统一 move 到 p_ch6 之前
    # 但 doc.add_table 和 doc.add_paragraph 会改变内部索引……太容易错

    # 重新设计：用"逆序插入"法。把 tokens 从后往前处理，每次都 insert_before(p_ch6)，
    # 这样第一个被插入的（倒序里的最后一个）会在紧邻 p_ch6 的上方，后面倒序插的依次往上叠，
    # 刚好得到正确顺序。

    # 但 p_ch6 在倒序插入过程中始终是那个 Heading1，位置稳定，完美。

    insert_pos = p_ch6  # 锚点：始终是第6章标题前一个位置

    # 收集所有"待插入的 XML 片段"，先统一构造，再逆序插入
    # 因为构造过程中可能要调用 doc.add_paragraph / add_table，会改 doc 内部状态
    # 所以这里我选择：逐个 token 处理，处理每个 token 时直接插入到 insert_pos 之前。
    # 但要注意：insert 顺序是正序，即 heading1 -> heading2 -> body -> heading2 ...
    # 每次 insert_before(insert_pos, new) 都会把 new 放到 insert_pos 之前，
    # 所以第一次插 heading1，它在 insert_pos 前；
    # 第二次插 heading2，heading2 也在 insert_pos 前，且因为 addprevious 是紧邻，
    # 所以 heading2 会在 heading1 和 insert_pos 之间！ -> 顺序反了！

    # 所以必须逆序插入。下面把 tokens 按原顺序的"反向"依次处理，每次插在 insert_pos 之前。
    # 这样正向第一个 token 会被最先（倒序里最后一次）插，位置最远离 insert_pos（最靠上）。

    # 但 heading1（"第5章 推荐引擎核心实现"）必须是章节内的第一个元素，
    # 它在 tokens 里是第 1 个（heading1）。让我检查一下：
    print("[tokens 预览]")
    for idx, t in enumerate(tokens):
        preview = t.get("text") or t.get("header") or (", ".join(t.get("lines", []))[:30])
        print(f"  {idx:02d} [{t['type']}] {str(preview)[:80]}")

    # 检查 heading1 是否在 tokens 里（md 第一行是 "# 第5章 推荐引擎核心实现"）
    # 已在 parse_markdown 里处理，不需要手动 prepend

    # 7. 正序插入所有 tokens，anchor 始终是 p_ch6（第6章 heading1）。
    #    每次 insert_before(anchor, new) → new 成为 anchor 的紧邻前一个兄弟，
    #    正序 h1 → h2 → body 的处理结果就是：h1 在最上方，body 在最靠近 anchor。
    anchor = p_ch6
    print(f"[插入] 开始正序插入 {len(tokens)} 个 token，anchor = '{anchor.text if anchor else 'None'}' ...")

    for tok in tokens:
        ttype = tok["type"]
        if ttype == "heading1":
            p = _insert_paragraph_before(doc, anchor)
            _clear_paragraph_format(p)
            p.style = doc.styles["Heading 1"]
            _make_paragraph_format(p, first_line_indent_chars=0,
                                   line_spacing_pt=25,
                                   align=WD_ALIGN_PARAGRAPH.CENTER)
            run = p.add_run(tok["text"])
            _set_run_font(run, cn="黑体", en="Times New Roman", size_pt=18, bold=True)

        elif ttype == "heading2":
            p = _insert_paragraph_before(doc, anchor)
            _clear_paragraph_format(p)
            p.style = doc.styles["Heading 2"]
            _make_paragraph_format(p, first_line_indent_chars=0,
                                   line_spacing_pt=25,
                                   align=WD_ALIGN_PARAGRAPH.CENTER)
            run = p.add_run(tok["text"])
            _set_run_font(run, cn="黑体", en="Times New Roman", size_pt=15, bold=True)

        elif ttype == "heading3":
            p = _insert_paragraph_before(doc, anchor)
            _clear_paragraph_format(p)
            p.style = doc.styles["Heading 3"]
            _make_paragraph_format(p, first_line_indent_chars=0,
                                   line_spacing_pt=25,
                                   align=WD_ALIGN_PARAGRAPH.LEFT)
            run = p.add_run(tok["text"])
            _set_run_font(run, cn="黑体", en="Times New Roman", size_pt=14, bold=True)

        elif ttype == "body":
            text = tok["text"]
            is_list_item = text.lstrip().startswith("- ") or text.lstrip().startswith("* ") \
                or re.match(r"^\d+\.\s", text.lstrip())
            p = _insert_paragraph_before(doc, anchor)
            _clear_paragraph_format(p)
            p.style = doc.styles["Normal"]
            _make_paragraph_format(
                p,
                first_line_indent_chars=0 if is_list_item else 2,
                line_spacing_pt=25,
                align=WD_ALIGN_PARAGRAPH.JUSTIFY,
            )
            run = p.add_run(text)
            _set_run_font(run, size_pt=12, bold=False)

        elif ttype == "formula":
            p = _insert_paragraph_before(doc, anchor)
            _clear_paragraph_format(p)
            p.style = doc.styles["Normal"]
            fmt = p.paragraph_format
            fmt.alignment = WD_ALIGN_PARAGRAPH.CENTER
            fmt.first_line_indent = Pt(0)
            fmt.line_spacing = Pt(20)
            fmt.line_spacing_rule = 4
            fmt.space_before = Pt(6)
            fmt.space_after = Pt(6)
            run = p.add_run(tok["text"])
            run.font.name = "Cambria Math"
            run.font.size = Pt(10)
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "Cambria Math")
            run._element.rPr.rFonts.set(qn("w:ascii"), "Cambria Math")
            run._element.rPr.rFonts.set(qn("w:hAnsi"), "Cambria Math")

        elif ttype == "code":
            code_text = "\n".join(tok["lines"])
            p = _insert_paragraph_before(doc, anchor)
            p.style = doc.styles["Normal"]
            _clear_paragraph_format(p)
            fmt = p.paragraph_format
            fmt.alignment = WD_ALIGN_PARAGRAPH.LEFT
            fmt.first_line_indent = Pt(0)
            fmt.line_spacing = Pt(11)
            fmt.line_spacing_rule = 4
            fmt.space_before = Pt(6)
            fmt.space_after = Pt(6)
            run = p.add_run(code_text)
            run.font.name = CODE_FONT
            run.font.size = Pt(9)
            run._element.rPr.rFonts.set(qn("w:eastAsia"), CODE_FONT)
            run._element.rPr.rFonts.set(qn("w:ascii"), CODE_FONT)
            run._element.rPr.rFonts.set(qn("w:hAnsi"), CODE_FONT)
            pPr = p._element.get_or_add_pPr()
            pPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F2F2F2" w:val="clear"/>'))
            pPr.append(parse_xml(
                f'<w:pBdr {nsdecls("w")}>'
                f'  <w:top w:val="single" w:sz="4" w:space="4" w:color="BFBFBF"/>'
                f'  <w:left w:val="single" w:sz="4" w:space="4" w:color="BFBFBF"/>'
                f'  <w:bottom w:val="single" w:sz="4" w:space="4" w:color="BFBFBF"/>'
                f'  <w:right w:val="single" w:sz="4" w:space="4" w:color="BFBFBF"/>'
                f'</w:pBdr>'
            ))

        elif ttype == "table":
            header = tok["header"]
            rows = tok["rows"]
            tp = _insert_paragraph_before(doc, anchor)
            tp.style = doc.styles["Normal"]
            _clear_paragraph_format(tp)
            _make_paragraph_format(tp, first_line_indent_chars=0,
                                   line_spacing_pt=20,
                                   align=WD_ALIGN_PARAGRAPH.CENTER)
            r = tp.add_run("表 X-Y 占位（见文末说明）")
            _set_run_font(r, size_pt=9, bold=False)

            n_cols = len(header)
            n_rows = 1 + len(rows)
            tmp_table = doc.add_table(rows=n_rows, cols=n_cols)
            tbl_xml = tmp_table._tbl
            anchor._p.addprevious(tbl_xml)
            table = tmp_table
            table.style = "Table Grid"
            table.alignment = WD_TABLE_ALIGNMENT.CENTER

            for ci, cell_text in enumerate(header):
                cell = table.rows[0].cells[ci]
                cell.text = ""
                pp = cell.paragraphs[0]
                _clear_paragraph_format(pp)
                _make_paragraph_format(pp, first_line_indent_chars=0,
                                       line_spacing_pt=20,
                                       align=WD_ALIGN_PARAGRAPH.CENTER)
                rr = pp.add_run(cell_text)
                _set_run_font(rr, size_pt=10.5, bold=True)
            for ri, row in enumerate(rows, start=1):
                for ci, cell_text in enumerate(row):
                    cell = table.rows[ri].cells[ci]
                    cell.text = ""
                    pp = cell.paragraphs[0]
                    _clear_paragraph_format(pp)
                    _make_paragraph_format(pp, first_line_indent_chars=0,
                                           line_spacing_pt=20,
                                           align=WD_ALIGN_PARAGRAPH.CENTER)
                    rr = pp.add_run(cell_text)
                    _set_run_font(rr, size_pt=10.5, bold=False)

            tbl_pr = table._tbl.tblPr
            tbl_pr.append(parse_xml(
                f'<w:tblBorders {nsdecls("w")}>'
                f'  <w:top    w:val="single" w:sz="16" w:space="0" w:color="000000"/>'
                f'  <w:left   w:val="none"/>'
                f'  <w:bottom w:val="single" w:sz="16" w:space="0" w:color="000000"/>'
                f'  <w:right  w:val="none"/>'
                f'  <w:insideH w:val="none"/>'
                f'  <w:insideV w:val="none"/>'
                f'</w:tblBorders>'
            ))
            first_row = table.rows[0]._tr
            for tc in first_row.findall(qn("w:tc")):
                tc_pr = tc.get_or_add_tcPr()
                tc_pr.append(parse_xml(
                    f'<w:tcBorders {nsdecls("w")}>'
                    f'  <w:bottom w:val="single" w:sz="16" w:space="0" w:color="000000"/>'
                    f'</w:tcBorders>'
                ))

        else:
            print(f"  [WARN] 未识别 token 类型: {ttype}")

    print("[插入] 完成。")


    # 8. 追加参考文献 [14] Node2Vec 和 [15] WRF
    # 重新找最后一条参考文献，在它后面插入
    ref_last_para = None
    in_refs = False
    def _is_thanks(t):
        return t.replace(" ", "") == "致谢"

    for p in doc.paragraphs:
        t = p.text.strip()
        if p.style.name == "Heading 1" and "参考文献" in t:
            in_refs = True
            continue
        if p.style.name == "Heading 1" and _is_thanks(t):
            break
        if in_refs and t:
            ref_last_para = p

    print(f"[参考文献] 最后一条原参考文献：{ref_last_para.text[:80] if ref_last_para else 'None'}")

    new_refs = [
        "[14] Grover A, Leskovec J. node2vec: Scalable Feature Learning for Networks[C]//Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining. ACM, 2016: 855-864.",
        "[15] Cormack G V, Clarke C L A, Butt S. Reciprocal Rank Fusion outperforms condorcet and individual rank learning methods[C]//Proceedings of the 32nd International ACM SIGIR Conference on Research and Development in Information Retrieval. ACM, 2009: 758-759.",
    ]

    # 找到"致谢"段落（也要在正文里），在它前面插入新 refs
    # 用最后一个 Heading 1 "致谢"（目录里也有一个，正文那个是最后一个）
    p_thanks = None
    for p in doc.paragraphs:
        if p.style.name == "Heading 1" and p.text.strip().replace(" ", "") == "致谢":
            p_thanks = p  # 最后一个覆盖前面的，就是正文里的

    # 顺序说明：每次 insert_before(p_thanks, new) → new 在 p_thanks 的紧邻前方。
    # 先插 [14] → [14] 紧邻 p_thanks；再插 [15] → [15] 紧邻 p_thanks，
    #   此时 [15] 在 [14] 之上。结果：[14] 上（远）、[15] 下（近）。顺序反了。
    # 所以需要逆序：先插 [15]（近），再插 [14]（远 → 覆盖到上方）。
    for ref_text in new_refs:  # 直接正序！先 [14] 靠 p_thanks，再 [15] 顶到它上面
        p = _insert_paragraph_before(doc, p_thanks)
        _clear_paragraph_format(p)
        _make_paragraph_format(
            p,
            first_line_indent_chars=0,  # 参考文献悬挂缩进在 Word 里设更方便；这里先不做悬挂
            line_spacing_pt=25,
            align=WD_ALIGN_PARAGRAPH.JUSTIFY,
            space_before=Pt(0),
            space_after=Pt(0),
        )
        run = p.add_run(ref_text)
        _set_run_font(run, size_pt=12, bold=False)

    print("[参考文献] 已插入 [14] Node2Vec + [15] WRF。")

    # 9. 保存
    doc.save(str(OUT_PATH))
    print(f"\n[保存] 已写入 {OUT_PATH}")

    # 10. 重新加载，打印新结构
    doc2 = Document(str(OUT_PATH))
    print("\n===== 新论文结构（Heading 1/2/3 清单）=====")
    for i, p in enumerate(doc2.paragraphs):
        t = p.text.strip()
        style = p.style.name
        if style in ("Heading 1", "Heading 2", "Heading 3"):
            print(f"  [{i:04d}] {style}: {t}")
        elif t.startswith("[") and any(t.startswith(f"[{n}]") for n in (14, 15)):
            print(f"  [{i:04d}] REF : {t[:80]}")

    print("\n===== 正文段落数 =====")
    body_count = sum(1 for p in doc2.paragraphs if p.style.name == "Normal" and p.text.strip())
    print(f"  共 {body_count} 段正文（Normal 样式且非空）")

    # 11. 表号占位提示
    print("\n===== ⚠ 手动修订清单 =====")
    print("  1. 表号：文中已插入 4 张表，表号为 '表 X-Y 占位'，请手动改为：")
    print("     - 第一张表（5.2 特征维度）  → 表 5-1  歌曲特征维度编码")
    print("     - 第二张表（5.4 六路权重）  → 表 5-2  六档自适应权重配置")
    print("     - 第三张表（5.5.2 边类型）  → 表 5-3  音乐异构图边类型定义")
    print("     - 第四张表（5.5.7 互补性） → 表 5-4  Node2Vec 与其他策略互补关系")
    print("  2. 公式：所有 LaTeX 公式已保留为 Consolas 等宽字体的占位块，请在 Word 中：")
    print("     - 选中 $$ 之间的内容（含 $ 符号）")
    print("     - 按 Alt+= 或 '插入 > 公式' 转换")
    print("     - 转换后删除残留的 $ 符号")
    print("  3. 目录：右键目录域 → 更新域 → 更新整个目录")
    print("  4. 参考文献悬挂缩进：选中 [14][15]，段落 → 特殊格式 → 悬挂缩进 2 字符")
    print("  5. md 中 '| 边类型 | 方向 | 语义 | 权重 |' 表格里 'User → Playlist 创建' 条目"
          "方向列可能需要手动把 '有向' 改成与文档其他部分一致")

    return 0


if __name__ == "__main__":
    exit(main())
