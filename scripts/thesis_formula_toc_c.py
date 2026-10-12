# -*- coding: utf-8 -*-
"""
thesis_formula_toc_c.py — Phase C（收尾验证）
1. 清除 Word COM 产生的 w:lastRenderedPageBreak（已知会引发异常分页）
2. 全面验证：公式、TOC 域、目录条目、结构完整性
"""
import re
import sys
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn

sys.stdout.reconfigure(encoding="utf-8")

DOCX = Path(r"d:\代码项目\毕业设计\docs\钟靖120230730毕业论文.docx")
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"

# --- 1. 清除 lastRenderedPageBreak ---
doc = Document(str(DOCX))
body = doc.element.body
n = 0
for el in list(body.iter(qn("w:lastRenderedPageBreak"))):
    el.getparent().remove(el)
    n += 1
if n:
    doc.save(str(DOCX))
print(f"[1] 清除 lastRenderedPageBreak × {n}")

# --- 2. 重新加载验证 ---
doc = Document(str(DOCX))
body = doc.element.body
paras = doc.paragraphs

# 公式
n_math = len(body.findall(f".//{{{M}}}oMath"))
n_para_math = len(body.findall(f".//{{{M}}}oMathPara"))
dollar = sum(p.text.count("$") for p in paras)
dollar += sum(c.text.count("$") for t in doc.tables for r in t.rows for c in r.cells)
print(f"[2] 公式：m:oMath={n_math}, oMathPara={n_para_math}, 剩余$={dollar}")

# TOC 域
instr = [el.text or "" for el in body.iter(qn("w:instrText"))]
toc_fields = [t for t in instr if "TOC" in t]
fld_chars = len(list(body.iter(qn("w:fldChar"))))
print(f"[3] TOC 域: {len(toc_fields)} 个 (instr={toc_fields[:1]!r}), fldChar×{fld_chars}")

# 目录条目内容
toc_ok = {"6.5": False, "6.6": False, "5.5": False, "参考文献": False, "致谢": False,
          "5.4.2": False}
bad = {"摘  要": False, "Abstract": False, "TOCFIELD": False}
toc_zone = []
for i, p in enumerate(paras[:90]):
    t = p.text
    if "TOC" in "".join(el.text or "" for el in p._element.iter(qn("w:instrText"))):
        in_toc = True
    toc_zone.append(t)
for t in toc_zone:
    for k in toc_ok:
        if t.strip().replace(" ", "").startswith(k.replace(" ", "")):
            toc_ok[k] = True
    for k in bad:
        if t.strip().startswith(k):
            bad[k] = True
print(f"[4] 目录条目检查：应含 {toc_ok}")
print(f"    不应含：摘要={bad['摘  要']}, Abstract={bad['Abstract']}, 标记残留={bad['TOCFIELD']}")

# 结构
h1 = [p.text.strip() for p in paras
      if p.style.name == "Heading 1"]
print(f"[5] Heading1 数={len(h1)}: {[t[:12] for t in h1]}")
print(f"[6] 段落数={len(paras)}, 表格数={len(doc.tables)}")

# 表 6-2 单元格验证
t6 = doc.tables[6]
print(f"[7] 表6-2 r1c1 含公式: {len(t6.rows[1].cells[1]._element.findall(f'.//{{{M}}}oMath'))} 个, "
      f"r2c1: {len(t6.rows[2].cells[1]._element.findall(f'.//{{{M}}}oMath'))} 个")

# 锁文件
locks = list(DOCX.parent.glob("~$*"))
print(f"[8] Word 锁文件残留: {[f.name for f in locks]}")
