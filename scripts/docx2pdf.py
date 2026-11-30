"""多种方式尝试把 Word 转 PDF"""
import win32com.client, os, time

DOCX = r'd:\代码项目\毕业设计\docs\JavaEE期末大作业_音乐推荐系统分析报告.docx'
PDF  = r'd:\代码项目\毕业设计\docs\JavaEE期末大作业_音乐推荐系统分析报告.pdf'

word = win32com.client.Dispatch("Word.Application")
word.Visible = True  # 可见模式，让 Word 有机会显示修复对话框
word.DisplayAlerts = 0

# 方式1: Open with ReadOnly=False, OpenAndRepair
try:
    print("方式1: OpenAndRepair...")
    # Open 参数: FileName, ConfirmConversions, ReadOnly, AddToRecentFiles, PasswordDocument, PasswordTemplate, Revert, WritePasswordDocument, WritePasswordTemplate, Format, Encoding, Visible, OpenAndRepair, DocumentDirection, NoEncodingDialog, XMLTransform
    doc = word.Documents.Open(
        DOCX,           # FileName
        False,          # ConfirmConversions
        False,          # ReadOnly
        False,          # AddToRecentFiles
        "",             # PasswordDocument
        "",             # PasswordTemplate
        False,          # Revert
        "",             # WritePasswordDocument
        "",             # WritePasswordTemplate
        0,              # Format (0=auto)
        "",             # Encoding
        True,           # Visible
        True            # OpenAndRepair
    )
    time.sleep(2)
    print("  打开成功，尝试 ExportAsFixedFormat...")
    # wdExportFormatPDF = 17
    doc.ExportAsFixedFormat(PDF, 17)
    sz = os.path.getsize(PDF)
    print(f"  ✅ 成功! {sz/1024:.1f}KB")
    doc.Close(False)
except Exception as e:
    print(f"  失败: {e}")

word.Quit()
