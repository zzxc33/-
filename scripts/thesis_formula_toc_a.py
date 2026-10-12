# -*- coding: utf-8 -*-
"""
thesis_formula_toc_a.py — Phase A（python-docx）
1. 备份原文档
2. 修复表 6-2 r1c1/r2c1 残缺公式（内容丢失只剩 $\frac{）
3. 全文 LaTeX → Word 原生公式 OMML：
   - 11 个独立显示公式段（无 $，居中段落）→ m:oMathPara
   - 正文 30 段内联 $...$ → m:oMath
   - 表 6-2 / 6-3 共 6 个含 $ 单元格 → m:oMath
4. 删除手打目录条目（"目 录"标题后连续的 Heading 样式段），插入 TOCFIELD 标记段
   （Phase B 用 Word COM 在标记处建真实 TOC 域）
"""
import re
import sys
import shutil
from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.oxml import parse_xml
from docx.oxml.ns import qn, nsdecls

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(r"d:\代码项目\毕业设计")
DOCX = ROOT / "docs" / "钟靖120230730毕业论文.docx"
BACKUP = ROOT / "docs" / "钟靖120230730毕业论文.backup_toc_formula.docx"

M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def wq(t):
    return f"{{{W}}}{t}"


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---------------------------------------------------------------------------
# LaTeX 子集 tokenizer + 递归下降 parser
# ---------------------------------------------------------------------------
GREEK = {"alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "theta": "θ",
         "lambda": "λ", "mu": "μ", "pi": "π", "rho": "ρ", "sigma": "σ",
         "eta": "η", "tau": "τ", "phi": "φ", "psi": "ψ", "omega": "ω",
         "epsilon": "ε"}
SYM = {"cdot": "⋅", "times": "×", "in": "∈", "mid": "∣", "geq": "≥", "leq": "≤",
       "approx": "≈", "rightarrow": "→", "to": "→", "cap": "∩", "cup": "∪",
       "pm": "±", "neq": "≠", "subset": "⊂"}
FUNCS = {"log", "cos", "sin", "max", "min", "exp", "ln", "arg", "det"}
BB = {"R": "ℝ", "N": "ℕ", "Z": "ℤ", "Q": "ℚ", "C": "ℂ", "E": "𝔼", "F": "𝔽"}
CAL = {"A": "𝒜", "B": "ℬ", "C": "𝒞", "D": "𝒟", "E": "ℰ", "F": "ℱ", "G": "𝒢",
       "H": "ℋ", "I": "ℐ", "J": "𝒥", "K": "𝒦", "L": "ℒ", "M": "ℳ", "N": "𝒩",
       "O": "𝒪", "P": "𝒫", "Q": "𝒬", "R": "ℛ", "S": "𝒮", "T": "𝒯", "U": "𝒰",
       "V": "𝒱", "W": "𝒲", "X": "𝒳", "Y": "𝒴", "Z": "𝒵"}
DISPLAY_CAND = re.compile(r"\\(frac|sum|mathcal|mathbf|mathbb|hat|sqrt|begin)")


def tokenize(s):
    toks, i, n = [], 0, len(s)
    while i < n:
        c = s[i]
        if c == "\\":
            if i + 1 >= n:
                toks.append(("txt", "\\"))
                i += 1
                continue
            nxt = s[i + 1]
            if nxt.isalpha():
                m = re.match(r"[a-zA-Z]+", s[i + 1:])
                toks.append(("cmd", m.group(0)))
                i += 1 + m.end()
            else:
                toks.append(("sym", nxt))
                i += 2
        elif c in "_^{}&":
            toks.append((c, c))
            i += 1
        else:
            j = i
            while j < n and s[j] not in "\\_^{}&":
                j += 1
            toks.append(("txt", s[i:j]))
            i = j
    return toks


class Parser:
    def __init__(self, toks):
        self.t, self.i = toks, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def take(self):
        tk = self.t[self.i]
        self.i += 1
        return tk

    def parse_expr(self, stop=frozenset()):
        """stop: 会在这些 token 处停止（不消费）"""
        nodes = []
        while True:
            tk = self.peek()
            if tk is None or (tk[0], tk[1]) in stop:
                break
            base = self.parse_atom(stop)
            if base is None:
                break
            sub = sup = None
            while True:
                tk2 = self.peek()
                if tk2 and tk2[0] == "_":
                    self.take()
                    sub = self.parse_group()
                elif tk2 and tk2[0] == "^":
                    self.take()
                    sup = self.parse_group()
                else:
                    break
            if sub is not None or sup is not None:
                nodes.append(("subsup", base, sub, sup))
            else:
                nodes.extend(base)
        return nodes

    def parse_group(self):
        tk = self.peek()
        if tk and tk[0] == "{":
            self.take()
            inner = self.parse_expr(frozenset({("}", "}")}))
            if self.peek() and self.peek()[0] == "}":
                self.take()
            return inner
        return self.parse_atom() or []

    def parse_group_text(self):
        """取 {xxx} 里的纯文本（环境名）"""
        tk = self.peek()
        if tk and tk[0] == "{":
            self.take()
            out = []
            while self.peek() and self.peek()[0] != "}":
                out.append(self.take()[1])
            if self.peek():
                self.take()
            return "".join(out)
        return ""

    def parse_atom(self, stop=frozenset()):
        tk = self.peek()
        if tk is None:
            return None
        k, v = tk
        if k == "txt":
            self.take()
            return [("run", v, None)]
        if k == "{":
            return self.parse_group()
        if k == "}":
            self.take()
            return []
        if k in ("_", "^"):
            self.take()
            return self.parse_group()
        if k == "&":
            return None
        if k == "sym":
            self.take()
            if v == "\\":
                self.i -= 1
                return None
            if v == "|":  # \vnorm 范数 ‖...‖
                body = []
                while self.peek() is not None:
                    tk2 = self.peek()
                    if tk2[0] == "sym" and tk2[1] == "|":
                        self.take()
                        break
                    body.extend(self.parse_expr(frozenset({("sym", "|")})))
                return [("delim", "‖", "‖", body)]
            if v == "(":
                return [("run", "(", None)]
            if v == ")":
                return [("run", ")", None)]
            if v in SYM:
                return [("run", SYM[v], None)]
            if v in ("{", "}"):
                return [("run", v, None)]
            if v == ",":
                return [("run", ",", None)]
            return [("run", v, None)]
        if k == "cmd":
            self.take()
            if v in GREEK:
                return [("run", GREEK[v], None)]
            if v in SYM:
                return [("run", SYM[v], None)]
            if v in FUNCS:
                return [("run", v, "p")]
            if v == "frac":
                num = self.parse_group()
                den = self.parse_group()
                return [("frac", num, den)]
            if v == "sqrt":
                return [("rad", self.parse_group())]
            if v in ("sum", "prod"):
                sub = sup = None
                while True:
                    tk2 = self.peek()
                    if tk2 and tk2[0] == "_":
                        self.take()
                        sub = self.parse_group()
                    elif tk2 and tk2[0] == "^":
                        self.take()
                        sup = self.parse_group()
                    else:
                        break
                return [("nary", sub, sup)]
            if v == "hat":
                return [("acc", self.parse_group())]
            if v in ("mathbf", "bm"):
                return [("sty", "b", self.parse_group())]
            if v in ("text", "mathrm", "operatorname"):
                return [("sty", "p", self.parse_group())]
            if v == "mathcal":
                txt = "".join(nd[1] for nd in self.parse_group() if nd[0] == "run")
                return [("run", "".join(CAL.get(ch, ch) for ch in txt), None)]
            if v == "mathbb":
                txt = "".join(nd[1] for nd in self.parse_group() if nd[0] == "run")
                return [("run", "".join(BB.get(ch, ch) for ch in txt), None)]
            if v == "begin":
                env = self.parse_group_text()
                if env == "cases":
                    return [("cases", self.parse_cases())]
                raise ValueError(f"不支持的环境: {env}")
            if v in ("left", "right", "big", "Big"):
                return []  # 忽略定界符命令
            raise ValueError(f"不支持的命令: \\{v}")
        return []

    def parse_cases(self):
        rows, cells, cell = [], [], []
        stop = frozenset({("&", "&"), ("sym", "\\"), ("cmd", "end")})
        while True:
            tk = self.peek()
            if tk is None:
                break
            if tk[0] == "cmd" and tk[1] == "end":
                self.take()
                self.parse_group_text()
                break
            if tk == ("sym", "\\"):
                self.take()
                cells.append(cell)
                rows.append(cells)
                cells, cell = [], []
                continue
            if tk == ("&", "&"):
                self.take()
                cells.append(cell)
                cell = []
                continue
            cell.extend(self.parse_expr(stop))
        cells.append(cell)
        rows.append(cells)
        return rows


# ---------------------------------------------------------------------------
# OMML 发射
# ---------------------------------------------------------------------------
def emit_run(text, sty, sz):
    mpr = f'<m:rPr><m:sty m:val="{sty}"/></m:rPr>' if sty else ""
    wrpr = f'<w:rPr><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr>' if sz else ""
    return f"<m:r>{mpr}{wrpr}<m:t xml:space=\"preserve\">{esc(text)}</m:t></m:r>"


def emit_nodes(nodes, sz):
    out = []
    for nd in nodes:
        k = nd[0]
        if k == "run":
            out.append(emit_run(nd[1], nd[2], sz))
        elif k == "sty":
            out.append(emit_styled(nd[2], nd[1], sz))
        elif k == "frac":
            out.append(f"<m:f><m:num>{emit_nodes(nd[1], sz)}</m:num>"
                       f"<m:den>{emit_nodes(nd[2], sz)}</m:den></m:f>")
        elif k == "subsup":
            base, sub, sup = nd[1], nd[2], nd[3]
            b = emit_nodes(base, sz)
            if sub and sup:
                out.append(f"<m:sSubSup><m:e>{b}</m:e>"
                           f"<m:sub>{emit_nodes(sub, sz)}</m:sub>"
                           f"<m:sup>{emit_nodes(sup, sz)}</m:sup></m:sSubSup>")
            elif sub:
                out.append(f"<m:sSub><m:e>{b}</m:e>"
                           f"<m:sub>{emit_nodes(sub, sz)}</m:sub></m:sSub>")
            else:
                out.append(f"<m:sSup><m:e>{b}</m:e>"
                           f"<m:sup>{emit_nodes(sup, sz)}</m:sup></m:sSup>")
        elif k == "nary":
            sub, sup = nd[1], nd[2]
            hs = "" if sub else '<m:subHide m:val="1"/>'
            hp = "" if sup else '<m:supHide m:val="1"/>'
            s = (f'<m:nary><m:naryPr><m:chr m:val="∑"/>'
                 f'<m:limLoc m:val="undOvr"/>{hs}{hp}</m:naryPr>')
            if sub:
                s += f"<m:sub>{emit_nodes(sub, sz)}</m:sub>"
            if sup:
                s += f"<m:sup>{emit_nodes(sup, sz)}</m:sup>"
            s += "<m:e/></m:nary>"
            out.append(s)
        elif k == "rad":
            out.append(f'<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr>'
                       f"<m:deg/><m:e>{emit_nodes(nd[1], sz)}</m:e></m:rad>")
        elif k == "acc":
            out.append(f'<m:acc><m:accPr><m:chr m:val="&#770;"/></m:accPr>'
                       f"<m:e>{emit_nodes(nd[1], sz)}</m:e></m:acc>")
        elif k == "delim":
            beg, end, body = nd[1], nd[2], nd[3]
            out.append(f'<m:d><m:dPr><m:begChr m:val="{esc(beg)}"/>'
                       f'<m:endChr m:val="{esc(end)}"/></m:dPr>'
                       f"<m:e>{emit_nodes(body, sz)}</m:e></m:d>")
        elif k == "cases":
            rows_xml = ""
            for cells in nd[1]:
                parts = []
                for ci, cell in enumerate(cells):
                    if ci:
                        parts.append(emit_run("\u2003\u2003", None, sz))
                    parts.append(emit_nodes(cell, sz))
                rows_xml += f"<m:e>{''.join(parts)}</m:e>"
            out.append('<m:d><m:dPr><m:begChr m:val="{"/><m:endChr m:val=""/>'
                       '<m:grow m:val="1"/></m:dPr><m:e><m:eqArr>'
                       f"{rows_xml}</m:eqArr></m:e></m:d>")
    return "".join(out)


def emit_styled(body, sty, sz):
    out = []
    for nd in body:
        if nd[0] == "run":
            out.append(emit_run(nd[1], sty, sz))
        elif nd[0] == "sty":
            out.append(emit_styled(nd[2], sty, sz))
        else:
            out.append(emit_nodes([nd], sz))
    return "".join(out)


def latex_to_xml(latex, sz, display):
    nodes = Parser(tokenize(latex)).parse_expr()
    inner = emit_nodes(nodes, sz)
    if display:
        return (f'<m:oMathPara {nsdecls("m", "w")}>'
                '<m:oMathParaPr><m:jc m:val="center"/></m:oMathParaPr>'
                f"<m:oMath>{inner}</m:oMath></m:oMathPara>")
    return f'<m:oMath {nsdecls("m", "w")}>{inner}</m:oMath>'


# ---------------------------------------------------------------------------
# 段落级转换
# ---------------------------------------------------------------------------
STATS = {"inline": 0, "display": 0, "skip": []}


def get_run_sz(r_el):
    rPr = r_el.find(wq("rPr"))
    if rPr is not None:
        szel = rPr.find(wq("sz"))
        if szel is not None:
            return szel.get(wq("val"))
    return None


def convert_paragraph(p_el, loc):
    """转换一个 w:p：内联 $...$ 或整段显示公式。返回是否处理。"""
    runs = p_el.findall(wq("r"))
    if not runs:
        return False
    texts = ["".join(t.text or "" for t in r.findall(wq("t"))) for r in runs]
    full = "".join(texts)

    display_whole = "$" not in full and DISPLAY_CAND.search(full)
    if not display_whole and "$" not in full:
        return False

    if display_whole:
        spans = [(0, len(full), full.strip(), True)]
        pos_pairs = [(0, len(full))]
    else:
        spans = []
        pos = 0
        ok = True
        for m in re.finditer(r"\$\$(.+?)\$\$|\$([^$]+?)\$", full):
            if "$" in full[pos:m.start()]:
                ok = False
                break
            content = m.group(1) if m.group(1) is not None else m.group(2)
            spans.append((m.start(), m.end(), content, m.group(1) is not None))
            pos = m.end()
        if ok and "$" in full[pos:]:
            ok = False
        if not ok or not spans:
            STATS["skip"].append((loc, full[:60]))
            return False
        pos_pairs = [(s, e) for s, e, _, _ in spans]

    # 每个字符所属 run
    char_run = []
    for ri, t in enumerate(texts):
        char_run += [ri] * len(t)

    # 组装新子元素序列
    items = []  # ("text", str, rPr_el) / ("math", latex, sz, display)
    cur = 0
    for (s, e), (_, _, content, is_disp) in zip(pos_pairs, spans):
        pre = full[cur:s]
        if pre:
            src = runs[char_run[cur]]
            items.append(("text", pre, src.find(wq("rPr"))))
        sz = get_run_sz(runs[char_run[s]])
        items.append(("math", content, sz, is_disp))
        cur = e
    tail = full[cur:]
    if tail:
        src = runs[char_run[cur]]
        items.append(("text", tail, src.find(wq("rPr"))))

    # 重建段落
    for r in runs:
        p_el.remove(r)
    for tag in ("oMath", "oMathPara"):
        for old in p_el.findall(f"{{{M}}}{tag}"):
            p_el.remove(old)

    only_display = (len(items) == 1 and items[0][0] == "math"
                    and items[0][3] and display_whole)
    for it in items:
        if it[0] == "text":
            r = parse_xml(f'<w:r {nsdecls("w")}/>')
            if it[2] is not None:
                r.append(deepcopy(it[2]))
            t = parse_xml(f'<w:t {nsdecls("w")} xml:space="preserve">{esc(it[1])}</w:t>')
            r.append(t)
            p_el.append(r)
        else:
            _, latex, sz, is_disp = it
            xml = latex_to_xml(latex, sz, display=only_display)
            p_el.append(parse_xml(xml))

    if only_display:
        STATS["display"] += 1
    else:
        STATS["inline"] += sum(1 for it in items if it[0] == "math")
    return True


# ---------------------------------------------------------------------------
# 主流程
# ---------------------------------------------------------------------------
def main():
    shutil.copy2(DOCX, BACKUP)
    print(f"[1] 已备份 → {BACKUP.name}")

    doc = Document(str(DOCX))

    # --- 修复表 6-2 残缺公式 ---
    print("[2] 修复表 6-2 残缺公式单元格")
    fixes = [
        (6, 1, 1, r"$\frac{|\text{推荐列表} \cap \text{ground truth}|}{K}$"),
        (6, 2, 1, r"$\frac{|\text{推荐列表} \cap \text{ground truth}|}{|\text{ground truth}|}$"),
    ]
    for ti, ri, ci, formula in fixes:
        para = doc.tables[ti].rows[ri].cells[ci].paragraphs[0]._element
        rpr_src = para.find(wq("rPr"))
        if rpr_src is None:
            for r0 in para.findall(wq("r")):
                rp = r0.find(wq("rPr"))
                if rp is not None:
                    rpr_src = rp
                    break
        for r in para.findall(wq("r")):
            para.remove(r)
        r = parse_xml(f'<w:r {nsdecls("w")}/>')
        if rpr_src is not None:
            r.append(deepcopy(rpr_src))
        t = parse_xml(f'<w:t {nsdecls("w")} xml:space="preserve">{esc(formula)}</w:t>')
        r.append(t)
        para.append(r)
        print(f"    表#{ti} r{ri}c{ci} ← {formula}")

    # --- 公式转换：表格单元格 ---
    print("[3] 转换表格单元格公式")
    n_cell = 0
    for ti, tb in enumerate(doc.tables):
        for ri, row in enumerate(tb.rows):
            for ci, cell in enumerate(row.cells):
                for p in cell.paragraphs:
                    if "$" in p.text:
                        if convert_paragraph(p._element, f"表#{ti}r{ri}c{ci}"):
                            n_cell += 1
    print(f"    转换单元格段落 {n_cell} 个")

    # --- 公式转换：正文段落 ---
    print("[4] 转换正文公式")
    n_body = 0
    for i, p in enumerate(doc.paragraphs):
        if convert_paragraph(p._element, f"正文[{i}]"):
            n_body += 1
    print(f"    转换正文段落 {n_body} 个（含显示公式 {STATS['display']} 个）")
    if STATS["skip"]:
        print("    [警告] 以下段落 $ 不成对，已跳过：")
        for loc, tx in STATS["skip"]:
            print(f"      {loc}: {tx}")

    # --- 目录处理 ---
    print("[5] 删除手打目录条目，插入 TOC 标记")
    paras = doc.paragraphs
    title_idx = None
    for i, p in enumerate(paras):
        if p.text.strip().replace(" ", "").replace("\u3000", "") == "目录":
            title_idx = i
            break
    assert title_idx is not None, "未找到目录标题"
    title_p = paras[title_idx]

    # 检查目录标题之前是否残留 Heading 样式段（会污染 TOC 域）
    for i, p in enumerate(paras[:title_idx]):
        pPr = p._element.find(wq("pPr"))
        st = pPr.find(wq("pStyle")) if pPr is not None else None
        if st is not None and st.get(wq("val")).startswith("Heading"):
            print(f"    [警告] 目录前存在 Heading 样式段 [{i}]: {p.text[:30]!r}")

    del_list = []
    for p in paras[title_idx + 1:]:
        pPr = p._element.find(wq("pPr"))
        st = pPr.find(wq("pStyle")) if pPr is not None else None
        sty = st.get(wq("val")) if st is not None else None
        if sty in ("Heading1", "Heading2", "Heading3") and p.text.strip():
            del_list.append(p)
        else:
            break
    print(f"    待删条目 {len(del_list)} 条：首={del_list[0].text.strip()[:20]!r} "
          f"末={del_list[-1].text.strip()[:20]!r}")
    for p in del_list:
        p._element.getparent().remove(p._element)

    marker = parse_xml(
        f'<w:p {nsdecls("w")}><w:pPr><w:jc w:val="left"/></w:pPr>'
        '<w:r><w:rPr><w:sz w:val="24"/></w:rPr>'
        '<w:t xml:space="preserve">TOCFIELD_MARKER_X7Q</w:t></w:r></w:p>')
    title_p._p.addnext(marker)
    print(f"    已插入标记段（原第 {title_idx + 1} 段位置）")

    doc.save(str(DOCX))
    print("[6] 已保存")

    # --- 自检 ---
    doc2 = Document(str(DOCX))
    body = doc2.element.body
    n_math = len(body.findall(f".//{{{M}}}oMath"))
    n_para = len(body.findall(f".//{{{M}}}oMathPara"))
    dollar = sum(p.text.count("$") for p in doc2.paragraphs)
    dollar += sum(c.text.count("$")
                  for t in doc2.tables for r in t.rows for c in r.cells)
    print(f"[7] 自检：m:oMath={n_math}, m:oMathPara={n_para}, 剩余$={dollar}, "
          f"段落数={len(doc2.paragraphs)}, 表格数={len(doc2.tables)}")


if __name__ == "__main__":
    main()
