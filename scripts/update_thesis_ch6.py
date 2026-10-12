# -*- coding: utf-8 -*-
"""
update_thesis_ch6.py
--------------------
将 Markdown 草稿（第6章 实验结果与分析 Node2Vec 六路真实数据版）写入毕业论文，
替换原第6章内容（从正文"第6章"标题到下一个 Heading 1 之间的全部段落和表格）。

沿用 update_thesis_ch5.py 已验证的写入模式，改进点：
1. 按 body XML 元素删除（可一并删除旧章节中的 w:tbl 表格，ch5 只删段落会残留表格）；
2. 删除时跳过含 w:sectPr 的段落，避免破坏分节/页码结构；
3. 表号（表 6-N）与表注（> 注：…）自动按学校格式写入（小五号宋体）；
4. 清除 Markdown 的 ** 加粗标记，避免字面星号进入正文；
5. 不追加参考文献（[14][15] 已由 ch5 脚本写入）。

python-docx 限制：LaTeX 公式以文本形式保留，需在 Word 中手动 Alt+= 转换。
"""

import re
import shutil
import sys
from pathlib import Path

from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
from docx.text.paragraph import Paragraph

sys.stdout.reconfigure(encoding="utf-8")

# ---------------------------------------------------------------------------
# 路径
# ---------------------------------------------------------------------------
ROOT = Path(r"d:\代码项目\毕业设计")
DOCX_PATH = ROOT / "docs" / "钟靖120230730毕业论文.docx"
MD_PATH = ROOT / "docs" / "第6章_实验结果与分析_Node2Vec版.md"
OUT_PATH = DOCX_PATH  # 原地覆盖
BACKUP_PATH = ROOT / "docs" / "钟靖120230730毕业论文.backup_ch6.docx"

CN_FONT = "宋体"
GB_FONT = "Times New Roman"
CODE_FONT = "Consolas"


# ---------------------------------------------------------------------------
# 格式辅助（与 ch5 相同）
# ---------------------------------------------------------------------------
def _set_run_font(run, cn=CN_FONT, en=GB_FONT, size_pt=12, bold=False):
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    r = run._element
    rPr = r.find(qn("w:rPr"))
    if rPr is None:
        rPr = parse_xml(f'<w:rPr {nsdecls("w")}></w:rPr>')
        r.insert(0, rPr)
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


def _clear_paragraph_format(paragraph):
    pPr = paragraph._element.get_or_add_pPr()
    for child in list(pPr):
        pPr.remove(child)


def _make_paragraph_format(paragraph, first_line_indent_chars=2, line_spacing_pt=25,
                           align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                           space_before=Pt(0), space_after=Pt(0)):
    fmt = paragraph.paragraph_format
    fmt.alignment = align
    fmt.first_line_indent = Pt(first_line_indent_chars * 12)
    fmt.line_spacing = Pt(line_spacing_pt)
    fmt.line_spacing_rule = 4  # EXACTLY
    fmt.space_before = space_before
    fmt.space_after = space_after


def _insert_paragraph_before(doc, before_paragraph):
    new_p_xml = parse_xml(f'<w:p {nsdecls("w")}><w:pPr></w:pPr></w:p>')
    before_paragraph._p.addprevious(new_p_xml)
    body = doc.element.body
    for child in body:
        if child is new_p_xml:
            return Paragraph(child, doc)
    raise RuntimeError("插入段落失败")


def _build_three_line_table(doc, anchor, header, rows):
    """构建三线表并把 XML 移到 anchor 之前，返回 table 对象。"""
    n_cols = len(header)
    n_rows = 1 + len(rows)
    tmp_table = doc.add_table(rows=n_rows, cols=n_cols)
    anchor._p.addprevious(tmp_table._tbl)
    table = tmp_table
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    def _fill(cell, text, bold):
        cell.text = ""
        p = cell.paragraphs[0]
        _clear_paragraph_format(p)
        _make_paragraph_format(p, first_line_indent_chars=0,
                               line_spacing_pt=20, align=WD_ALIGN_PARAGRAPH.CENTER)
        run = p.add_run(text)
        _set_run_font(run, size_pt=10.5, bold=bold)

    for ci, h in enumerate(header):
        _fill(table.rows[0].cells[ci], h, True)
    for ri, row in enumerate(rows, start=1):
        for ci, cell_text in enumerate(row):
            if ci < n_cols:
                _fill(table.rows[ri].cells[ci], cell_text, False)

    table._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top    w:val="single" w:sz="16" w:space="0" w:color="000000"/>'
        f'  <w:left   w:val="none"/>'
        f'  <w:bottom w:val="single" w:sz="16" w:space="0" w:color="000000"/>'
        f'  <w:right  w:val="none"/>'
        f'  <w:insideH w:val="none"/>'
        f'  <w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    ))
    for tc in table.rows[0]._tr.findall(qn("w:tc")):
        tc_pr = tc.get_or_add_tcPr()
        tc_pr.append(parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'  <w:bottom w:val="single" w:sz="16" w:space="0" w:color="000000"/>'
            f'</w:tcBorders>'
        ))
    return table


# ---------------------------------------------------------------------------
# Markdown 解析（适配第6章 md：新增 表号/表注 token，清除 **）
# ---------------------------------------------------------------------------
def _clean(text: str) -> str:
    return text.replace("**", "")


def parse_markdown(md_text: str):
    tokens = []
    lines = md_text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]

        if line.strip() == "" or line.strip() == "---":
            i += 1
            continue

        # 表注：> 注：……（其余 > 行跳过）
        if line.strip().startswith(">"):
            stripped = line.strip().lstrip(">").strip()
            if stripped.startswith("注"):
                tokens.append({"type": "table_note", "text": stripped})
            i += 1
            continue

        # 代码块
        if line.strip().startswith("```"):
            i += 1
            code_lines = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            tokens.append({"type": "code", "lines": code_lines})
            continue

        # 参考文献节：吞到下一个 # 标题（文献已在 ch5 写入论文）
        if line.strip().startswith("##") and "参考文献" in line:
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("#"):
                i += 1
            continue

        if line.startswith("# ") and not line.startswith("## "):
            tokens.append({"type": "heading1", "text": _clean(line[2:].strip())})
            i += 1
            continue
        if line.startswith("### "):
            tokens.append({"type": "heading3", "text": _clean(line[4:].strip())})
            i += 1
            continue
        if line.startswith("## "):
            tokens.append({"type": "heading2", "text": _clean(line[3:].strip())})
            i += 1
            continue

        # 表格
        if line.lstrip().startswith("|"):
            header_line = line.strip()
            sep_line = lines[i + 1].strip() if i + 1 < len(lines) else ""
            if re.match(r"^\|.*\|\s*$", header_line) and re.match(r"^\|[\s\-|:]+\|\s*$", sep_line):
                header = [c.strip() for c in header_line.strip("|").split("|")]
                rows = []
                i += 2
                while i < len(lines) and lines[i].strip().startswith("|"):
                    rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                    i += 1
                tokens.append({"type": "table", "header": header, "rows": rows})
                continue

        # 公式块 $$...$$
        if line.strip().startswith("$$"):
            parts = []
            rest = line.strip()[2:]
            if rest and rest != "$$":
                if rest.endswith("$$"):
                    parts.append(rest[:-2])
                    i += 1
                else:
                    parts.append(rest)
                    i += 1
                    while i < len(lines):
                        t = lines[i]
                        if t.strip().endswith("$$"):
                            parts.append(t.strip()[:-2])
                            i += 1
                            break
                        parts.append(t)
                        i += 1
            else:
                i += 1
                while i < len(lines):
                    t = lines[i]
                    if t.strip().startswith("$$"):
                        i += 1
                        break
                    parts.append(t)
                    i += 1
            tokens.append({"type": "formula", "text": "\n".join(parts).strip()})
            continue

        # 正文段：合并到空行/表格/标题前
        para_lines = [line]
        i += 1
        while i < len(lines):
            nxt = lines[i]
            if (nxt.strip() == "" or nxt.strip() == "---" or nxt.strip().startswith(">")
                    or nxt.startswith("#") or nxt.strip().startswith("```")
                    or nxt.strip().startswith("$$") or nxt.strip().startswith("|")):
                break
            para_lines.append(nxt)
            i += 1
        joined = " ".join(p.strip() for p in para_lines).strip()
        if not joined:
            continue
        # 表号行：表 6-N xxx
        if re.match(r"^表\s*\d+-\d+\s", joined):
            tokens.append({"type": "table_caption", "text": _clean(joined)})
            continue
        tokens.append({"type": "body", "text": _clean(joined)})

    return tokens


# ---------------------------------------------------------------------------
# 定位与删除
# ---------------------------------------------------------------------------
def _find_locations(doc):
    paras = doc.paragraphs
    # 正文起点 = 最后一个 Heading 1 "第1章"（目录里也有一份）
    body_start = None
    for i, p in enumerate(paras):
        if p.style.name == "Heading 1" and "第1章" in p.text:
            body_start = i
    if body_start is None:
        raise RuntimeError("未找到正文第1章")

    ch6_start = None
    anchor = None
    for j in range(body_start + 1, len(paras)):
        t = paras[j].text.strip()
        is_h1 = paras[j].style.name == "Heading 1"
        is_boundary = t.replace(" ", "") in ("结论", "总结", "参考文献", "致谢", "附录")
        if ch6_start is None:
            if is_h1 and "第6章" in t:
                ch6_start = j
            continue
        if is_h1 or is_boundary:
            anchor = j
            break

    if ch6_start is None:
        raise RuntimeError("未找到正文第6章标题")
    if anchor is None:
        raise RuntimeError("未找到第6章之后的边界标题（第7章/结论/参考文献等）")
    return body_start, ch6_start, anchor


def _delete_range(doc, start_para, end_para):
    """按 body XML 元素删除 [start, end) 之间的所有 p/tbl，跳过含 sectPr 的段落。"""
    body_el = doc.element.body
    el = start_para._p
    end_el = end_para._p
    removed_p = removed_tbl = 0
    while el is not None and el is not end_el:
        nxt = el.getnext()
        if el.tag == qn("w:p"):
            pPr = el.find(qn("w:pPr"))
            if pPr is not None and pPr.find(qn("w:sectPr")) is not None:
                print("  [保护] 跳过含分节符(sectPr)的段落")
                el = nxt
                continue
        tag = el.tag.rsplit("}", 1)[-1]
        el.getparent().remove(el)
        if tag == "tbl":
            removed_tbl += 1
        else:
            removed_p += 1
        el = nxt
    print(f"[删除] 段落 {removed_p} 个、表格 {removed_tbl} 个（原第6章内容）")


# ---------------------------------------------------------------------------
# 写入
# ---------------------------------------------------------------------------
def _write_tokens(doc, tokens, anchor):
    for tok in tokens:
        ttype = tok["type"]
        if ttype == "heading1":
            p = _insert_paragraph_before(doc, anchor)
            _clear_paragraph_format(p)
            p.style = doc.styles["Heading 1"]
            _make_paragraph_format(p, first_line_indent_chars=0, line_spacing_pt=25,
                                   align=WD_ALIGN_PARAGRAPH.CENTER)
            run = p.add_run(tok["text"])
            _set_run_font(run, cn="黑体", en="Times New Roman", size_pt=18, bold=True)

        elif ttype == "heading2":
            p = _insert_paragraph_before(doc, anchor)
            _clear_paragraph_format(p)
            p.style = doc.styles["Heading 2"]
            _make_paragraph_format(p, first_line_indent_chars=0, line_spacing_pt=25,
                                   align=WD_ALIGN_PARAGRAPH.CENTER)
            run = p.add_run(tok["text"])
            _set_run_font(run, cn="黑体", en="Times New Roman", size_pt=15, bold=True)

        elif ttype == "heading3":
            p = _insert_paragraph_before(doc, anchor)
            _clear_paragraph_format(p)
            p.style = doc.styles["Heading 3"]
            _make_paragraph_format(p, first_line_indent_chars=0, line_spacing_pt=25,
                                   align=WD_ALIGN_PARAGRAPH.LEFT)
            run = p.add_run(tok["text"])
            _set_run_font(run, cn="黑体", en="Times New Roman", size_pt=14, bold=True)

        elif ttype == "body":
            text = tok["text"]
            is_list = text.lstrip().startswith("- ") or re.match(r"^\d+\.\s", text.lstrip())
            p = _insert_paragraph_before(doc, anchor)
            _clear_paragraph_format(p)
            p.style = doc.styles["Normal"]
            _make_paragraph_format(p, first_line_indent_chars=0 if is_list else 2,
                                   line_spacing_pt=25, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
            run = p.add_run(text)
            _set_run_font(run, size_pt=12, bold=False)

        elif ttype == "table_caption":
            p = _insert_paragraph_before(doc, anchor)
            _clear_paragraph_format(p)
            p.style = doc.styles["Normal"]
            _make_paragraph_format(p, first_line_indent_chars=0, line_spacing_pt=20,
                                   align=WD_ALIGN_PARAGRAPH.CENTER,
                                   space_before=Pt(6), space_after=Pt(3))
            run = p.add_run(tok["text"])
            _set_run_font(run, size_pt=9, bold=False)

        elif ttype == "table_note":
            p = _insert_paragraph_before(doc, anchor)
            _clear_paragraph_format(p)
            p.style = doc.styles["Normal"]
            _make_paragraph_format(p, first_line_indent_chars=0, line_spacing_pt=18,
                                   align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                                   space_before=Pt(3), space_after=Pt(6))
            run = p.add_run(tok["text"])
            _set_run_font(run, size_pt=9, bold=False)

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
            rPr = run._element.get_or_add_rPr()
            rFonts = rPr.find(qn("w:rFonts"))
            if rFonts is not None:
                rFonts.set(qn("w:eastAsia"), "Cambria Math")
                rFonts.set(qn("w:ascii"), "Cambria Math")
                rFonts.set(qn("w:hAnsi"), "Cambria Math")

        elif ttype == "code":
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
            run = p.add_run("\n".join(tok["lines"]))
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
            _build_three_line_table(doc, anchor, tok["header"], tok["rows"])

        else:
            print(f"  [WARN] 未识别 token 类型: {ttype}")


# ---------------------------------------------------------------------------
# 主流程
# ---------------------------------------------------------------------------
def main():
    shutil.copy2(DOCX_PATH, BACKUP_PATH)
    print(f"[备份] {BACKUP_PATH}")

    doc = Document(str(DOCX_PATH))
    body_start, ch6_start, anchor_idx = _find_locations(doc)
    paras = doc.paragraphs
    print(f"[定位] 正文起点(第1章)={body_start}，第6章={ch6_start}，"
          f"边界={anchor_idx}('{paras[anchor_idx].text.strip()}')")
    if "第7章" not in paras[anchor_idx].text:
        print(f"  [WARN] 第6章后的边界标题不是第7章：'{paras[anchor_idx].text.strip()}'，请确认！")
        return 1

    md_text = MD_PATH.read_text(encoding="utf-8")
    tokens = parse_markdown(md_text)
    n_tbl = sum(1 for t in tokens if t["type"] == "table")
    n_cap = sum(1 for t in tokens if t["type"] == "table_caption")
    n_note = sum(1 for t in tokens if t["type"] == "table_note")
    print(f"[解析] {len(tokens)} 个 token（表格 {n_tbl}、表号 {n_cap}、表注 {n_note}）")
    if n_tbl != n_cap:
        print("  [WARN] 表格数与表号数不一致，请检查 MD！")
        return 1

    _delete_range(doc, paras[ch6_start], paras[anchor_idx])
    _write_tokens(doc, tokens, paras[anchor_idx])
    doc.save(str(OUT_PATH))
    print(f"\n[保存] {OUT_PATH}")

    # ---------------- 验证 ----------------
    doc2 = Document(str(OUT_PATH))
    paras2 = doc2.paragraphs

    ch6_new = ch7_new = None
    for i, p in enumerate(paras2):
        if p.style.name == "Heading 1" and "第6章" in p.text and i > 60:
            ch6_new = i
        elif ch6_new is not None and p.style.name == "Heading 1" and "第7章" in p.text:
            ch7_new = i
            break
    print(f"\n[验证] 新第6章起点={ch6_new}，第7章起点={ch7_new}")
    print("----- 新第6章标题结构 -----")
    for i in range(ch6_new, ch7_new):
        p = paras2[i]
        if p.style.name in ("Heading 1", "Heading 2", "Heading 3") and p.text.strip():
            print(f"  [{i:04d}] {p.style.name}: {p.text.strip()}")

    # 关键数字检查（段落 + 表格单元格全文）
    blob_parts = [p.text for p in paras2]
    for t in doc2.tables:
        for row in t.rows:
            for c in row.cells:
                blob_parts.append(c.text)
    blob = "\n".join(blob_parts)
    checks = ["0.605", "0.612", "0.543", "0.557", "11.4%", "9.9%", "17.9%",
              "0.250", "0.302", "0.559", "0.584", "0.878", "1,099", "表 6-1", "表 6-10"]
    print("----- 关键数字 -----")
    missing = [c for c in checks if c not in blob]
    print("  全部命中" if not missing else f"  缺失: {missing}")
    print(f"  残留 '**' 数量: {blob.count('**')}")
    print(f"  残留 '占位' 数量: {blob.count('占位')}")

    # 旧数据残留扫描（第6章之外的旧推算值引用）
    print("----- 第6章之外提及旧指标的段落（供人工核对第7章/摘要）-----")
    hits = 0
    for i, p in enumerate(paras2):
        if ch6_new <= i < ch7_new:
            continue
        t = p.text
        if any(k in t for k in ("0.543", "0.557", "0.572", "0.605", "0.612", "五路", "六路")):
            print(f"  [{i:04d}] {t.strip()[:90]}")
            hits += 1
    if hits == 0:
        print("  （无）")

    print("\n[完成] 请在 Word 中：1) 更新目录（引用→更新目录）；2) 手动 Alt+= 转换公式；3) 通读第6章。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
