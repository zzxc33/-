# -*- coding: utf-8 -*-
"""
thesis_formula_toc_b.py — Phase B（Word COM）
在 TOCFIELD_MARKER_X7Q 标记段处插入真实 TOC 域（Heading 1-3），
刷新页码，设置目录条目字体（宋体/Times New Roman 小四），保存退出。
"""
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

DOCX = Path(r"d:\代码项目\毕业设计\docs\钟靖120230730毕业论文.docx")
MARKER = "TOCFIELD_MARKER_X7Q"

import win32com.client
import pythoncom

pythoncom.CoInitialize()
word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0

try:
    doc = word.Documents.Open(str(DOCX), ReadOnly=False, AddToRecentFiles=False)

    # 定位标记段
    rng = None
    for para in doc.Paragraphs:
        if para.Range.Text.strip() == MARKER:
            rng = para.Range  # 含段落标记 → Add 时整体替换
            break
    if rng is None:
        raise RuntimeError("未找到 TOC 标记段")

    print("[1] 找到标记段，插入 TOC 域（Heading 1-3）")
    toc = doc.TablesOfContents.Add(
        Range=rng,
        UseHeadingStyles=True,
        UpperHeadingLevel=1,
        LowerHeadingLevel=3,
        UseFields=False,
        RightAlignPageNumbers=True,
        IncludePageNumbers=True,
        UseHyperlinks=True,
    )

    print("[2] Update 刷新页码")
    toc.Update()

    print("[3] 设置目录条目字体：宋体 / Times New Roman 小四")
    for para in toc.Range.Paragraphs:
        f = para.Range.Font
        f.Name = "Times New Roman"
        f.NameFarEast = "宋体"
        f.Size = 12
        f.Bold = False
        f.Italic = False

    print(f"[4] TOC 条目数: {toc.Range.Paragraphs.Count - 1}")
    doc.Save()
    doc.Close(False)
    print("[5] 已保存关闭")
finally:
    word.Quit()
    pythoncom.CoUninitialize()
