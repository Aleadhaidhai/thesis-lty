#!/usr/bin/env python3
"""
硕士学位论文 Word (.docx) 自动化排版构建器（严格对标《中国科学技术大学研究生学位论文撰写手册》）。
支持：
1. Pandoc 批量原生 OMML (<m:oMath>) 数学公式转换与三列表格居中编号排版；
2. 分节页边距/页眉/页脚（封面无页码、摘要目录罗马数字、符号说明无页码、正文及后置阿拉伯数字）；
3. 规范三线表、图题图注、Java/算法代码块、GB/T 7714-2015 文献上标与悬挂缩进；
4. 两遍编译（Two-Pass）精确回填目录实际页码，并自动生成 PDF 校验。
"""
import copy
import glob
import os
import re
import shutil
import subprocess
import sys
import pymupdf
from lxml import etree
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHAPTERS_DIR = os.path.join(BASE_DIR, "chapters")
BUILD_DIR = os.path.join(BASE_DIR, "build")
OUT_DIR = os.path.join(BASE_DIR, "output")
FONTCONFIG_PATH = os.environ.get("THESIS_FONTCONFIG") or os.path.join(
    BUILD_DIR, "fonts_override.conf" if sys.platform == "darwin" else "fonts_override_linux.conf"
)
SOFFICE_BIN = (
    os.environ.get("SOFFICE_BIN")
    or shutil.which("soffice")
    or shutil.which("libreoffice")
    or "/Applications/LibreOffice.app/Contents/MacOS/soffice"
)
PANDOC_BIN = os.environ.get("PANDOC_BIN") or shutil.which("pandoc") or "/opt/homebrew/bin/pandoc"

TITLE_FILE = "面向园区网络设备的智能运维管理系统设计与实现"

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"

# 正文可用宽度：21.0 - 3.17 * 2 = 14.66 cm
BODY_WIDTH_CM = 14.66


def set_run_fonts(run, ascii_font="Times New Roman", east_asia_font="SimSun", size_pt=12, bold=False, color_rgb=None):
    run.font.name = ascii_font
    run.font.size = Pt(size_pt)
    run.bold = bold
    if color_rgb:
        run.font.color.rgb = RGBColor(*color_rgb)
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), ascii_font)
    rFonts.set(qn("w:hAnsi"), ascii_font)
    rFonts.set(qn("w:cs"), ascii_font)
    rFonts.set(qn("w:eastAsia"), east_asia_font)


def set_table_col_widths(table, widths_cm):
    """显式重写 w:tblW, w:tblLayout(fixed), w:tblGrid 与 w:tcW，确保 LibreOffice 与 Word 严格按比例渲染列宽。"""
    table.autofit = False
    tbl = table._tbl
    tblPr = tbl.tblPr
    total_dxa = int(round(sum(widths_cm) * 567))

    tblW = tblPr.find(qn("w:tblW"))
    if tblW is None:
        tblW = OxmlElement("w:tblW")
        tblPr.append(tblW)
    tblW.set(qn("w:w"), str(total_dxa))
    tblW.set(qn("w:type"), "dxa")

    tblLayout = tblPr.find(qn("w:tblLayout"))
    if tblLayout is None:
        tblLayout = OxmlElement("w:tblLayout")
        tblPr.append(tblLayout)
    tblLayout.set(qn("w:type"), "fixed")

    tblGrid = tbl.find(qn("w:tblGrid"))
    if tblGrid is not None:
        tbl.remove(tblGrid)
    new_grid = OxmlElement("w:tblGrid")
    dxa_list = [int(round(w * 567)) for w in widths_cm]
    for dxa in dxa_list:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(dxa))
        new_grid.append(gc)
    tblPr.addnext(new_grid)

    for row in table.rows:
        for idx, dxa in enumerate(dxa_list):
            cell = row.cells[idx]
            tcPr = cell._tc.get_or_add_tcPr()
            tcW = tcPr.find(qn("w:tcW"))
            if tcW is None:
                tcW = OxmlElement("w:tcW")
                tcPr.append(tcW)
            tcW.set(qn("w:w"), str(dxa))
            tcW.set(qn("w:type"), "dxa")


def set_cell_margins(cell, top=60, bottom=60, left=90, right=90):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = tcPr.find(qn("w:tcMar"))
    if tcMar is None:
        tcMar = OxmlElement("w:tcMar")
        tcPr.append(tcMar)
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = tcMar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tcMar.append(node)
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")


def set_table_borders_three_line(table):
    tblPr = table._tbl.tblPr
    borders = tblPr.find(qn("w:tblBorders"))
    if borders is not None:
        tblPr.remove(borders)
    borders_xml = f"""
    <w:tblBorders {nsdecls("w")}>
      <w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>
      <w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>
      <w:left w:val="none"/>
      <w:right w:val="none"/>
      <w:insideH w:val="none"/>
      <w:insideV w:val="none"/>
    </w:tblBorders>"""
    tblPr.append(parse_xml(borders_xml))


def set_table_borders_none(table):
    tblPr = table._tbl.tblPr
    borders = tblPr.find(qn("w:tblBorders"))
    if borders is not None:
        tblPr.remove(borders)
    borders_xml = f"""
    <w:tblBorders {nsdecls("w")}>
      <w:top w:val="none"/><w:bottom w:val="none"/>
      <w:left w:val="none"/><w:right w:val="none"/>
      <w:insideH w:val="none"/><w:insideV w:val="none"/>
    </w:tblBorders>"""
    tblPr.append(parse_xml(borders_xml))


def set_row_bottom_border(row, sz="6"):
    for cell in row.cells:
        tcPr = cell._tc.get_or_add_tcPr()
        tcBorders = tcPr.find(qn("w:tcBorders"))
        if tcBorders is None:
            tcBorders = OxmlElement("w:tcBorders")
            tcPr.append(tcBorders)
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), sz)
        bottom.set(qn("w:space"), "0")
        bottom.set(qn("w:color"), "000000")
        tcBorders.append(bottom)


def set_row_header_and_cant_split(row, is_header=False):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))
    if is_header:
        trPr.append(OxmlElement("w:tblHeader"))


def add_bottom_border_to_paragraph(paragraph, sz="6"):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), sz)
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), "000000")
    pBdr.append(bottom)
    pPr.append(pBdr)


def add_page_number_field(run):
    fldChar1 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>')
    instrText = parse_xml(f'<w:instrText {nsdecls("w")} xml:space="preserve"> PAGE </w:instrText>')
    fldChar2 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="separate"/>')
    fldChar3 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>')
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def configure_section(section, page_type="body", header_text=None, pg_fmt=None, pg_start=None):
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    if page_type == "cover":
        section.top_margin = Cm(3.8)
        section.bottom_margin = Cm(3.8)
        section.left_margin = Cm(3.2)
        section.right_margin = Cm(3.2)
        section.header_distance = Cm(3.0)
        section.footer_distance = Cm(3.0)
    else:
        section.top_margin = Cm(2.54)
        section.bottom_margin = Cm(2.54)
        section.left_margin = Cm(3.17)
        section.right_margin = Cm(3.17)
        section.header_distance = Cm(1.5)
        section.footer_distance = Cm(1.75)

    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False

    # Clear existing header/footer paragraphs
    for p in list(section.header.paragraphs):
        p._element.getparent().remove(p._element)
    for p in list(section.footer.paragraphs):
        p._element.getparent().remove(p._element)

    if header_text:
        hp = section.header.add_paragraph()
        hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        hp.paragraph_format.space_before = Pt(0)
        hp.paragraph_format.space_after = Pt(0)
        r = hp.add_run(header_text)
        set_run_fonts(r, "Times New Roman", "SimSun", size_pt=10.5, bold=False)
        add_bottom_border_to_paragraph(hp, sz="6")
    else:
        hp = section.header.add_paragraph()
        hp.paragraph_format.space_before = Pt(0)
        hp.paragraph_format.space_after = Pt(0)

    if pg_fmt is not None:
        fp = section.footer.add_paragraph()
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fp.paragraph_format.space_before = Pt(0)
        fp.paragraph_format.space_after = Pt(0)
        r = fp.add_run()
        set_run_fonts(r, "Times New Roman", "SimSun", size_pt=10.5, bold=False)
        add_page_number_field(r)

        sectPr = section._sectPr
        pgNumType = sectPr.find(qn("w:pgNumType"))
        if pgNumType is None:
            pgNumType = OxmlElement("w:pgNumType")
            sectPr.append(pgNumType)
        pgNumType.set(qn("w:fmt"), pg_fmt)
        if pg_start is not None:
            pgNumType.set(qn("w:start"), str(pg_start))
        elif qn("w:start") in pgNumType.attrib:
            del pgNumType.attrib[qn("w:start")]
    else:
        fp = section.footer.add_paragraph()
        fp.paragraph_format.space_before = Pt(0)
        fp.paragraph_format.space_after = Pt(0)


# -------------------- Markdown & Math Parsing --------------------

def parse_front_matter(path):
    txt = open(path, "r", encoding="utf-8").read()
    meta = {}
    abs_cn, abs_en, kw_cn, kw_en = [], [], "", ""
    symbols_lines = []
    mode = None
    for line in txt.splitlines():
        s = line.strip()
        if s == "# META":
            mode = "meta"; continue
        elif s == "# ABSTRACT_CN":
            mode = "abs_cn"; continue
        elif s == "# ABSTRACT_EN":
            mode = "abs_en"; continue
        elif s == "# SYMBOLS":
            mode = "symbols"; continue

        if mode == "meta" and ":" in s:
            k, v = s.split(":", 1)
            meta[k.strip()] = v.strip()
        elif mode == "abs_cn":
            if s.startswith("KEYWORDS_CN:"):
                kw_cn = s.split(":", 1)[1].strip()
            elif s:
                abs_cn.append(s)
        elif mode == "abs_en":
            if s.startswith("KEYWORDS_EN:"):
                kw_en = s.split(":", 1)[1].strip()
            elif s:
                abs_en.append(s)
        elif mode == "symbols" and s:
            symbols_lines.append(line)
    return meta, abs_cn, kw_cn, abs_en, kw_en, symbols_lines


def collect_and_convert_math(all_texts):
    """收集全文所有独立和行内 LaTeX 公式，通过 Pandoc 一次性批量转为原生 Word OMML XML 字典。"""
    math_map = {}  # ("disp"|"inl", latex_str) -> oMath xml element
    unique_items = []
    seen = set()

    def register(kind, expr):
        expr_clean = re.sub(r"\\tag\{[^}]+\}", "", expr)
        expr_clean = re.sub(r"\s+", " ", expr_clean).strip()
        key = (kind, expr_clean)
        if expr_clean and key not in seen:
            seen.add(key)
            unique_items.append(key)
        return key

    for text in all_texts:
        # Display math $$...$$
        for m in re.finditer(r"\$\$([\s\S]*?)\$\$", text):
            register("disp", m.group(1))
        # Inline math $...$ (exclude $$)
        text_no_disp = re.sub(r"\$\$[\s\S]*?\$\$", "", text)
        for m in re.finditer(r"(?<!\\)\$([^$\n]+?)(?<!\\)\$", text_no_disp):
            register("inl", m.group(1))

    if not unique_items:
        return math_map

    md_path = os.path.join(BUILD_DIR, "all_math.md")
    docx_path = os.path.join(BUILD_DIR, "equations.docx")
    with open(md_path, "w", encoding="utf-8") as f:
        for idx, (kind, expr) in enumerate(unique_items):
            if kind == "disp":
                f.write(f"EQID_{idx:04d}\n\n$${expr}$$\n\n")
            else:
                f.write(f"EQID_{idx:04d} ${expr}$\n\n")

    subprocess.run([PANDOC_BIN, md_path, "-f", "markdown", "-t", "docx", "-o", docx_path], check=True)
    eq_doc = Document(docx_path)
    paras = eq_doc.paragraphs
    for p_idx, p in enumerate(paras):
        txt = "".join(p._element.xpath(".//w:t/text()"))
        m = re.search(r"EQID_(\d{4})", txt)
        if m:
            idx = int(m.group(1))
            omath_list = p._element.xpath(".//m:oMath")
            if not omath_list and p_idx + 1 < len(paras):
                omath_list = paras[p_idx + 1]._element.xpath(".//m:oMath")
            if omath_list:
                math_map[unique_items[idx]] = omath_list[0]
    print(f"Converted {len(math_map)}/{len(unique_items)} LaTeX formulas to native OMML.")
    return math_map


def append_inline_runs(paragraph, text, math_map, base_ascii="Times New Roman", base_ea="SimSun", base_size=12, base_bold=False, color_rgb=None):
    """单遍解析加粗 **、行内公式 $...$、行内代码 `...` 与文献引用 [1]，支持 ** 内嵌套公式或代码。"""
    pattern = r"(\*\*|(?<!\\)\$[^$\n]+?(?<!\\)\$|`[^`]+?`)"
    tokens = re.split(pattern, text)
    in_bold = base_bold
    for tok in tokens:
        if not tok:
            continue
        if tok == "**":
            in_bold = not in_bold
            continue
        if tok.startswith("$") and tok.endswith("$") and len(tok) > 2:
            raw_latex = tok[1:-1].strip()
            clean_latex = re.sub(r"\s+", " ", re.sub(r"\\tag\{[^}]+\}", "", raw_latex)).strip()
            key = ("inl", clean_latex)
            if key in math_map:
                omath_copy = copy.deepcopy(math_map[key])
                paragraph._p.append(omath_copy)
            else:
                r = paragraph.add_run(raw_latex)
                set_run_fonts(r, base_ascii, base_ea, base_size, in_bold, color_rgb)
            continue
        if tok.startswith("`") and tok.endswith("`") and len(tok) >= 2:
            inner = tok[1:-1]
            r = paragraph.add_run(inner)
            set_run_fonts(r, "Courier New", base_ea, max(9.5, base_size - 1.0), in_bold, color_rgb)
            continue
        _emit_text_with_citations(paragraph, tok, base_ascii, base_ea, base_size, in_bold, color_rgb)


def _emit_text_with_citations(paragraph, text, ascii_font, ea_font, size_pt, bold, color_rgb):
    # Match [1], [1,2], [3-5], [1, 2] where first number >= 1, NOT preceded by "文献"
    pattern = r"(\[[1-9]\d*(?:\s*[-,]\s*[1-9]\d*)*\])"
    pos = 0
    for m in re.finditer(pattern, text):
        if m.start() > pos:
            r = paragraph.add_run(text[pos:m.start()])
            set_run_fonts(r, ascii_font, ea_font, size_pt, bold, color_rgb)
        prefix = text[max(0, m.start() - 2):m.start()]
        r_cit = paragraph.add_run(m.group(1))
        set_run_fonts(r_cit, ascii_font, ea_font, size_pt, bold, color_rgb)
        if prefix != "文献":
            r_cit.font.superscript = True
        pos = m.end()
    if pos < len(text):
        r = paragraph.add_run(text[pos:])
        set_run_fonts(r, ascii_font, ea_font, size_pt, bold, color_rgb)


def add_body_paragraph(doc, text, math_map, indent_chars=2, size_pt=12, line_pt=20, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    pf.line_spacing = Pt(line_pt)
    if indent_chars > 0:
        pf.first_line_indent = Pt(size_pt * indent_chars)
    append_inline_runs(p, text, math_map, "Times New Roman", "SimSun", size_pt, False)
    return p


def add_display_equation(doc, latex_str, math_map):
    tag_m = re.search(r"\\tag\{([^}]+)\}", latex_str)
    eq_num = f"({tag_m.group(1)})" if tag_m else ""
    clean_latex = re.sub(r"\s+", " ", re.sub(r"\\tag\{[^}]+\}", "", latex_str)).strip()
    key = ("disp", clean_latex)

    tbl = doc.add_table(rows=1, cols=3)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_none(tbl)
    widths_cm = [1.4, 11.86, 1.4]
    set_table_col_widths(tbl, widths_cm)
    row = tbl.rows[0]
    set_row_header_and_cant_split(row, False)
    for idx, w_cm in enumerate(widths_cm):
        cell = row.cells[idx]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_margins(cell, top=40, bottom=40, left=20, right=20)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        if idx == 1:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if key in math_map:
                omath = copy.deepcopy(math_map[key])
                p._p.append(omath)
            else:
                r = p.add_run(clean_latex)
                set_run_fonts(r, "Times New Roman", "SimSun", 12)
        elif idx == 2:
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            r = p.add_run(eq_num)
            set_run_fonts(r, "Times New Roman", "SimSun", 12)


def add_three_line_table(doc, rows_data, alignments, math_map, caption=None, font_size=10.5):
    if caption:
        cp = doc.add_paragraph()
        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cp.paragraph_format.space_before = Pt(6)
        cp.paragraph_format.space_after = Pt(6)
        cp.paragraph_format.keep_with_next = True
        cp.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        # 表号与表题加粗黑体/宋体10.5pt，表号与表题间空一字
        r = cp.add_run(caption)
        set_run_fonts(r, "Times New Roman", "SimHei", font_size, bold=True)

    ncols = len(rows_data[0])
    tbl = doc.add_table(rows=len(rows_data), cols=ncols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_three_line(tbl)

    # Smart column width allocation based on CJK display width
    def disp_w(s):
        clean = re.sub(r"\*\*|\$|`", "", s)
        return sum(2 if ord(ch) > 127 else 1 for ch in clean)

    col_weights = []
    for c in range(ncols):
        hdr_w = disp_w(rows_data[0][c])
        body_w = max((disp_w(r[c]) for r in rows_data[1:]), default=4)
        w = max(min(hdr_w, 18), min(body_w, 46), 9)
        col_weights.append(w)
    total_w = sum(col_weights)
    col_widths_cm = [BODY_WIDTH_CM * w / total_w for w in col_weights]
    set_table_col_widths(tbl, col_widths_cm)

    for r_idx, r_vals in enumerate(rows_data):
        row = tbl.rows[r_idx]
        is_hdr = (r_idx == 0)
        set_row_header_and_cant_split(row, is_header=is_hdr)
        if is_hdr:
            set_row_bottom_border(row, sz="6")
        for c_idx, val in enumerate(r_vals):
            cell = row.cells[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=55, bottom=55, left=70, right=70)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
            p.paragraph_format.line_spacing = Pt(15)
            al = alignments[c_idx] if c_idx < len(alignments) else "left"
            if al == "center":
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            elif al == "right":
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            append_inline_runs(p, val.strip(), math_map, "Times New Roman", "SimSun", font_size, is_hdr)

    # Spacer after table
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(6)
    sp.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    sp.paragraph_format.line_spacing = Pt(6)


def add_figure_block(doc, img_rel_path, caption):
    img_path = os.path.join(BASE_DIR, img_rel_path)
    if not os.path.exists(img_path):
        print(f"WARNING: Missing figure {img_path}")
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(4)
    p_img.paragraph_format.keep_with_next = True
    run_img = p_img.add_run()
    run_img.add_picture(img_path, width=Cm(14.0))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(4)
    p_cap.paragraph_format.space_after = Pt(12)
    p_cap.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    r = p_cap.add_run(caption)
    set_run_fonts(r, "Times New Roman", "SimSun", 10.5, bold=True)


def add_code_or_algorithm_block(doc, lang, code_lines):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = tbl._tbl.tblPr
    borders = tblPr.find(qn("w:tblBorders"))
    if borders is not None:
        tblPr.remove(borders)
    if lang == "algorithm":
        b_xml = f"""
        <w:tblBorders {nsdecls("w")}>
          <w:top w:val="single" w:sz="12" w:space="0" w:color="1B365D"/>
          <w:bottom w:val="single" w:sz="12" w:space="0" w:color="1B365D"/>
          <w:left w:val="none"/><w:right w:val="none"/>
        </w:tblBorders>"""
        shading = "F7F9FC"
    else:
        b_xml = f"""
        <w:tblBorders {nsdecls("w")}>
          <w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E0"/>
          <w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E0"/>
          <w:left w:val="single" w:sz="12" w:space="0" w:color="3B719F"/>
          <w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E0"/>
        </w:tblBorders>"""
        shading = "F8FAFC"
    tblPr.append(parse_xml(b_xml))

    set_table_col_widths(tbl, [BODY_WIDTH_CM])
    cell = tbl.rows[0].cells[0]
    set_cell_margins(cell, top=80, bottom=80, left=120, right=100)
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{shading}"/>'))

    for idx, line in enumerate(code_lines):
        p = cell.paragraphs[0] if idx == 0 else cell.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        p.paragraph_format.line_spacing = Pt(13.5)
        is_alg_hdr = (lang == "algorithm" and idx in (0, 1, 2))
        r = p.add_run(line)
        set_run_fonts(r, "Courier New", "SimSun", 9.0, bold=is_alg_hdr, color_rgb=(20, 30, 48))
    if lang == "algorithm" and len(cell.paragraphs) > 1:
        add_bottom_border_to_paragraph(cell.paragraphs[0], sz="6")

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(6)
    sp.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    sp.paragraph_format.line_spacing = Pt(6)


def parse_md_table(lines):
    rows = []
    alignments = []
    for idx, line in enumerate(lines):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if idx == 1 and all(re.match(r"^:?-{2,}:?$", c) for c in cells):
            for c in cells:
                if c.startswith(":") and c.endswith(":"):
                    alignments.append("center")
                elif c.endswith(":"):
                    alignments.append("right")
                else:
                    alignments.append("left")
            continue
        rows.append(cells)
    return rows, alignments


# -------------------- Cover, Declaration, Abstracts, TOC --------------------

def build_covers_and_declaration(doc, meta):
    # Section 0: Covers
    configure_section(doc.sections[0], page_type="cover", header_text=None, pg_fmt=None)

    def add_cover_p(text, ascii_f, ea_f, size_pt, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=0, line_pt=None, left_indent=0):
        p = doc.add_paragraph()
        p.alignment = align
        pf = p.paragraph_format
        pf.space_before = Pt(before)
        pf.space_after = Pt(after)
        if left_indent:
            pf.left_indent = Cm(left_indent)
        if line_pt:
            pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
            pf.line_spacing = Pt(line_pt)
        else:
            pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
        r = p.add_run(text)
        set_run_fonts(r, ascii_f, ea_f, size_pt, bold=bold)
        return p

    # Chinese Cover
    add_cover_p("中国科学技术大学", "Times New Roman", "SimHei", 28, bold=True, before=24, after=12)
    add_cover_p(meta.get("DEGREE_TYPE", "硕士学位论文"), "Times New Roman", "SimHei", 42, bold=True, before=10, after=60)
    add_cover_p(meta["TITLE_CN"], "Times New Roman", "SimHei", 24, bold=True, before=40, after=72)

    info_cn = [
        ("作者姓名：", meta["AUTHOR_CN"]),
        ("学科专业：", meta["SPECIALITY_CN"]),
        ("导师姓名：", meta["SUPERVISOR_CN"]),
        ("完成时间：", meta["DATE_CN"]),
    ]
    tbl = doc.add_table(rows=len(info_cn), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_none(tbl)
    for idx, (k, v) in enumerate(info_cn):
        row = tbl.rows[idx]
        c0, c1 = row.cells[0], row.cells[1]
        c0.width, c1.width = Cm(6.5), Cm(7.5)
        set_cell_margins(c0, 60, 60, 40, 40)
        set_cell_margins(c1, 60, 60, 80, 40)
        p0 = c0.paragraphs[0]; p0.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r0 = p0.add_run(k); set_run_fonts(r0, "Times New Roman", "SimHei", 16, bold=False)
        p1 = c1.paragraphs[0]; p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r1 = p1.add_run(v); set_run_fonts(r1, "Times New Roman", "SimSun", 16, bold=False)

    doc.add_page_break()

    # English Cover
    add_cover_p("University of Science and Technology of China", "Arial", "SimHei", 20, bold=False, before=24, after=8, line_pt=30)
    add_cover_p("A dissertation for master's degree", "Arial", "SimHei", 24, bold=False, before=0, after=56, line_pt=30)
    add_cover_p(meta["TITLE_EN"], "Arial", "SimHei", 22, bold=True, before=30, after=64, line_pt=30)

    info_en = [
        ("Author: ", meta["AUTHOR_EN"]),
        ("Speciality: ", meta["SPECIALITY_EN"]),
        ("Supervisor: ", meta["SUPERVISOR_EN"]),
        ("Finished time: ", meta["DATE_EN"]),
    ]
    tbl_en = doc.add_table(rows=len(info_en), cols=2)
    tbl_en.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_none(tbl_en)
    for idx, (k, v) in enumerate(info_en):
        row = tbl_en.rows[idx]
        c0, c1 = row.cells[0], row.cells[1]
        c0.width, c1.width = Cm(6.5), Cm(7.5)
        set_cell_margins(c0, 50, 50, 40, 40)
        set_cell_margins(c1, 50, 50, 60, 40)
        p0 = c0.paragraphs[0]; p0.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r0 = p0.add_run(k); set_run_fonts(r0, "Times New Roman", "SimSun", 15, bold=False)
        p1 = c1.paragraphs[0]; p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r1 = p1.add_run(v); set_run_fonts(r1, "Times New Roman", "SimSun", 15, bold=False)

    # Section 1: Declaration (no header, no page number)
    sec_decl = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section(sec_decl, page_type="body", header_text=None, pg_fmt=None)

    def add_decl_title(txt, before=18):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(14)
        r = p.add_run(txt)
        set_run_fonts(r, "Times New Roman", "SimHei", 16, bold=True)

    add_decl_title("中国科学技术大学学位论文原创性声明", before=12)
    decl_1 = (
        "本人声明所呈交的学位论文，是本人在导师指导下进行研究工作所取得的成果。"
        "除已特别加以标注和致谢的地方外，论文中不包含任何他人已经发表或撰写过的研究成果。"
        "与我一同工作的同志对本研究所做的贡献均已在论文中作了明确的说明。"
    )
    add_body_paragraph(doc, decl_1, {}, indent_chars=2, size_pt=12, line_pt=22)
    p_sig1 = doc.add_paragraph()
    p_sig1.paragraph_format.space_before = Pt(24)
    p_sig1.paragraph_format.space_after = Pt(36)
    r_s1 = p_sig1.add_run("作者签名：___________________          签字日期：___________________")
    set_run_fonts(r_s1, "Times New Roman", "SimSun", 12)

    add_decl_title("中国科学技术大学学位论文授权使用声明", before=24)
    decl_2 = (
        "作为申请学位的条件之一，学位论文著作权拥有者授权中国科学技术大学拥有学位论文的部分使用权，"
        "即：学校有权按有关规定向国家有关部门或机构送交论文的复印件和电子版，允许论文被查阅和借阅，"
        "可以将学位论文编入《中国学位论文全文数据库》等有关数据库进行检索，可以采用影印、缩印或扫描等复制手段保存、汇编学位论文。"
        "本人提交的电子文档的内容和纸质论文的内容相一致。保密的学位论文在解密后也遵守此规定。"
    )
    add_body_paragraph(doc, decl_2, {}, indent_chars=2, size_pt=12, line_pt=22)
    p_pub = doc.add_paragraph()
    p_pub.paragraph_format.space_before = Pt(16)
    p_pub.paragraph_format.space_after = Pt(20)
    r_pub = p_pub.add_run("□公开    □保密（____年）")
    set_run_fonts(r_pub, "Times New Roman", "SimSun", 12)

    p_sig2 = doc.add_paragraph()
    p_sig2.paragraph_format.space_before = Pt(12)
    p_sig2.paragraph_format.space_after = Pt(12)
    r_s2 = p_sig2.add_run("作者签名：___________________          导师签名：___________________")
    set_run_fonts(r_s2, "Times New Roman", "SimSun", 12)

    p_sig3 = doc.add_paragraph()
    p_sig3.paragraph_format.space_before = Pt(12)
    r_s3 = p_sig3.add_run("签字日期：___________________          签字日期：___________________")
    set_run_fonts(r_s3, "Times New Roman", "SimSun", 12)


def add_h1_title(doc, text, is_english=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(24)
    p.paragraph_format.space_after = Pt(18)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    if is_english:
        set_run_fonts(r, "Arial", "SimHei", 16, bold=True)
    else:
        set_run_fonts(r, "Times New Roman", "SimHei", 16, bold=True)
    return p


def build_abstracts_and_toc(doc, abs_cn, kw_cn, abs_en, kw_en, toc_entries, toc_page_map):
    # Section 2: Chinese Abstract (Roman start=1)
    sec_acn = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section(sec_acn, page_type="body", header_text="摘  要", pg_fmt="upperRoman", pg_start=1)
    add_h1_title(doc, "摘  要")
    for para in abs_cn:
        add_body_paragraph(doc, para, {}, indent_chars=2, size_pt=12, line_pt=20)
    p_kw = doc.add_paragraph()
    p_kw.paragraph_format.space_before = Pt(12)
    p_kw.paragraph_format.space_after = Pt(0)
    p_kw.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    p_kw.paragraph_format.line_spacing = Pt(20)
    r_k1 = p_kw.add_run("关键词：")
    set_run_fonts(r_k1, "Times New Roman", "SimSun", 12, bold=True)
    r_k2 = p_kw.add_run(kw_cn)
    set_run_fonts(r_k2, "Times New Roman", "SimSun", 12, bold=False)

    # Section 3: English Abstract (Roman continue)
    sec_aen = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section(sec_aen, page_type="body", header_text="Abstract", pg_fmt="upperRoman", pg_start=None)
    add_h1_title(doc, "ABSTRACT", is_english=True)
    for para in abs_en:
        add_body_paragraph(doc, para, {}, indent_chars=2, size_pt=12, line_pt=20)
    p_kw_en = doc.add_paragraph()
    p_kw_en.paragraph_format.space_before = Pt(12)
    p_kw_en.paragraph_format.space_after = Pt(0)
    p_kw_en.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    p_kw_en.paragraph_format.line_spacing = Pt(20)
    r_ke1 = p_kw_en.add_run("Key Words: ")
    set_run_fonts(r_ke1, "Times New Roman", "SimSun", 12, bold=True)
    r_ke2 = p_kw_en.add_run(kw_en)
    set_run_fonts(r_ke2, "Times New Roman", "SimSun", 12, bold=False)

    # Section 4: Table of Contents (Roman continue)
    sec_toc = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section(sec_toc, page_type="body", header_text="目  录", pg_fmt="upperRoman", pg_start=None)
    add_h1_title(doc, "目  录")

    for level, title in toc_entries:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf = p.paragraph_format
        pf.space_before = Pt(1.5 if level > 1 else 3.5)
        pf.space_after = Pt(0)
        pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
        pf.tab_stops.add_tab_stop(Cm(BODY_WIDTH_CM), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)

        if level == 1:
            sz, ea_f, indent_pt = 14, "SimSun", 0
        elif level == 2:
            sz, ea_f, indent_pt = 12, "SimSun", 12
        else:
            sz, ea_f, indent_pt = 10.5, "FangSong", 24
        pf.left_indent = Pt(indent_pt)

        pg_str = str(toc_page_map.get(title, "1"))
        r_t = p.add_run(f"{title}\t{pg_str}")
        set_run_fonts(r_t, "Times New Roman", ea_f, sz, bold=False)


def build_symbols_section(doc, symbols_lines, math_map):
    # Section 5: Symbols (no page number per 手册 1.10(2))
    sec_sym = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section(sec_sym, page_type="body", header_text="符号说明", pg_fmt=None)
    add_h1_title(doc, "符号说明")
    rows, aligns = parse_md_table(symbols_lines)
    add_three_line_table(doc, rows, aligns, math_map, caption=None, font_size=10.5)


# -------------------- Chapter Rendering --------------------

def collect_toc_from_chapters(chapter_files):
    entries = []
    for path in chapter_files:
        for line in open(path, "r", encoding="utf-8"):
            s = line.strip()
            if s.startswith("# ") and not s.startswith("## "):
                entries.append((1, s[2:].strip()))
            elif s.startswith("## ") and not s.startswith("### "):
                entries.append((2, s[3:].strip()))
            elif s.startswith("### "):
                entries.append((3, s[4:].strip()))
    return entries


def render_chapter_file(doc, path, math_map, is_first_body_chapter=False):
    lines = open(path, "r", encoding="utf-8").read().splitlines()
    i = 0
    n = len(lines)
    is_references_section = False

    while i < n:
        line = lines[i]
        s = line.strip()

        if not s:
            i += 1
            continue

        # H1 -> new section with chapter header
        if s.startswith("# ") and not s.startswith("## "):
            h1_title = s[2:].strip()
            is_references_section = (h1_title in ("参考文献", "在读期间发表的学术论文与取得的其他研究成果"))
            sec = doc.add_section(WD_SECTION.NEW_PAGE)
            pg_start = 1 if is_first_body_chapter else None
            configure_section(sec, page_type="body", header_text=h1_title, pg_fmt="decimal", pg_start=pg_start)
            is_first_body_chapter = False
            add_h1_title(doc, h1_title)
            i += 1
            continue

        # H2
        if s.startswith("## ") and not s.startswith("### "):
            h2_title = s[3:].strip()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(20)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            p.paragraph_format.keep_with_next = True
            r = p.add_run(h2_title)
            set_run_fonts(r, "Times New Roman", "SimHei", 14, bold=False)
            i += 1
            continue

        # H3
        if s.startswith("### "):
            h3_title = s[4:].strip()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.left_indent = Pt(24)
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            p.paragraph_format.keep_with_next = True
            r = p.add_run(h3_title)
            set_run_fonts(r, "Times New Roman", "SimHei", 13, bold=False)
            i += 1
            continue

        # Display math $$ ... $$
        if s.startswith("$$"):
            if s.endswith("$$") and len(s) > 4:
                latex_str = s[2:-2].strip()
                i += 1
            else:
                buf = [s[2:]]
                i += 1
                while i < n and not lines[i].strip().endswith("$$"):
                    buf.append(lines[i])
                    i += 1
                if i < n:
                    last = lines[i].strip()
                    if last != "$$":
                        buf.append(last[:-2])
                    i += 1
                latex_str = "\n".join(buf).strip()
            add_display_equation(doc, latex_str, math_map)
            continue

        # Code or Algorithm fence
        if s.startswith("```"):
            lang = s[3:].strip().lower()
            i += 1
            code_buf = []
            while i < n and not lines[i].strip().startswith("```"):
                code_buf.append(lines[i])
                i += 1
            i += 1
            add_code_or_algorithm_block(doc, lang, code_buf)
            continue

        # Figure ![caption](path)
        m_img = re.match(r"^!\[(.*?)\]\((.*?)\)$", s)
        if m_img:
            add_figure_block(doc, m_img.group(2).strip(), m_img.group(1).strip())
            i += 1
            continue

        # Markdown Table (possibly followed by **表X.Y ...** caption)
        if s.startswith("|"):
            tbl_lines = []
            while i < n and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i])
                i += 1
            # Check if next non-empty line is caption **表...**
            caption = None
            j = i
            while j < n and not lines[j].strip():
                j += 1
            if j < n and re.match(r"^\*\*表\s*\d+\.\d+.*\*\*$", lines[j].strip()):
                caption = lines[j].strip()[2:-2]
                i = j + 1
            rows, aligns = parse_md_table(tbl_lines)
            add_three_line_table(doc, rows, aligns, math_map, caption=caption, font_size=10.5)
            continue

        # Table caption BEFORE table
        if re.match(r"^\*\*表\s*\d+\.\d+.*\*\*$", s):
            caption = s[2:-2]
            j = i + 1
            while j < n and not lines[j].strip():
                j += 1
            if j < n and lines[j].strip().startswith("|"):
                tbl_lines = []
                while j < n and lines[j].strip().startswith("|"):
                    tbl_lines.append(lines[j])
                    j += 1
                rows, aligns = parse_md_table(tbl_lines)
                add_three_line_table(doc, rows, aligns, math_map, caption=caption, font_size=10.5)
                i = j
                continue

        # Bullet list (* ...)
        if s.startswith("* "):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            pf = p.paragraph_format
            pf.space_before = Pt(0)
            pf.space_after = Pt(0)
            pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
            pf.line_spacing = Pt(20)
            pf.left_indent = Pt(24)
            pf.first_line_indent = Pt(-12)
            r_b = p.add_run("•  ")
            set_run_fonts(r_b, "Times New Roman", "SimSun", 12)
            append_inline_runs(p, s[2:].strip(), math_map, "Times New Roman", "SimSun", 12, False)
            i += 1
            continue

        # References entries [1] ...
        if is_references_section and re.match(r"^\[\d+\]", s):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            pf = p.paragraph_format
            pf.space_before = Pt(0)
            pf.space_after = Pt(0)
            pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
            pf.line_spacing = Pt(20)
            pf.left_indent = Pt(21)
            pf.first_line_indent = Pt(-21)
            r = p.add_run(s)
            set_run_fonts(r, "Times New Roman", "SimSun", 10.5, False)
            i += 1
            continue

        # Normal paragraph (handles "式中，..." without indent if desired, or standard 2-char indent)
        if s.startswith("式中，") or s.startswith("式中,"):
            add_body_paragraph(doc, s, math_map, indent_chars=0, size_pt=12, line_pt=20)
        else:
            add_body_paragraph(doc, s, math_map, indent_chars=2, size_pt=12, line_pt=20)
        i += 1


def build_docx(toc_page_map):
    meta, abs_cn, kw_cn, abs_en, kw_en, symbols_lines = parse_front_matter(
        os.path.join(CHAPTERS_DIR, "ch00_front.md")
    )
    chapter_files = sorted(glob.glob(os.path.join(CHAPTERS_DIR, "ch0[1-8]*.md")))
    all_texts = ["\n".join(symbols_lines)] + [open(p, "r", encoding="utf-8").read() for p in chapter_files]
    math_map = collect_and_convert_math(all_texts)
    toc_entries = collect_toc_from_chapters(chapter_files)

    doc = Document()
    # Set default Normal font
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(12)
    normal_style._element.rPr.rFonts.set(qn("w:eastAsia"), "SimSun")

    build_covers_and_declaration(doc, meta)
    build_abstracts_and_toc(doc, abs_cn, kw_cn, abs_en, kw_en, toc_entries, toc_page_map)
    build_symbols_section(doc, symbols_lines, math_map)

    for idx, ch_path in enumerate(chapter_files):
        render_chapter_file(doc, ch_path, math_map, is_first_body_chapter=(idx == 0))

    out_docx = os.path.join(OUT_DIR, f"{TITLE_FILE}.docx")
    doc.save(out_docx)
    print(f"Generated DOCX -> {out_docx}")
    return out_docx, toc_entries


def convert_to_pdf(docx_path):
    env = os.environ.copy()
    env["FONTCONFIG_FILE"] = FONTCONFIG_PATH
    subprocess.run(
        [SOFFICE_BIN, "--headless", "--convert-to", "pdf", docx_path, "--outdir", OUT_DIR],
        env=env, check=True
    )
    pdf_path = os.path.splitext(docx_path)[0] + ".pdf"
    return pdf_path


def extract_toc_pages(pdf_path, toc_entries):
    """扫描生成的 PDF，匹配各章节标题首次出现的正文页码（以第1章起始页为阿拉伯第1页）。"""
    pdf = pymupdf.open(pdf_path)
    total_pages = len(pdf)

    def norm(s):
        return re.sub(r"\s+", "", s)

    # Find PDF 0-based page index where "第1章  绪论" appears as chapter title (not inside TOC!)
    ch1_pdf_idx = None
    for idx in range(total_pages):
        txt = pdf[idx].get_text()
        # Chapter 1 page has header "第1章  绪论" or body "1.1  研究背景与意义"
        if "1.1" in txt and "研究背景与意义" in txt and "目" not in txt[:30]:
            ch1_pdf_idx = idx
            break
    if ch1_pdf_idx is None:
        ch1_pdf_idx = 8

    page_map = {}
    search_start = ch1_pdf_idx
    for level, title in toc_entries:
        target_n = norm(title)
        found_page = None
        for idx in range(search_start, total_pages):
            page_txt = norm(pdf[idx].get_text())
            # Strip possible page header match at top by checking body or level > 1
            if target_n in page_txt:
                # For level 1, ensure it's the actual page starting the chapter (header == title or has footer number)
                if level == 1 and idx == search_start:
                    found_page = idx - ch1_pdf_idx + 1
                    break
                elif level == 1:
                    # Wait until previous chapter ends; header contains title
                    found_page = idx - ch1_pdf_idx + 1
                    search_start = idx
                    break
                else:
                    found_page = idx - ch1_pdf_idx + 1
                    search_start = idx
                    break
        if found_page is None:
            found_page = max(1, search_start - ch1_pdf_idx + 1)
        page_map[title] = found_page
    return page_map, total_pages, ch1_pdf_idx


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print("=== Pass 1: Building initial DOCX and converting to PDF ===")
    docx_path, toc_entries = build_docx({})
    pdf_path = convert_to_pdf(docx_path)
    page_map, total_pages, ch1_idx = extract_toc_pages(pdf_path, toc_entries)
    print(f"Pass 1 PDF total pages: {total_pages} (Chapter 1 starts at PDF page {ch1_idx + 1})")

    print("=== Pass 2: Rebuilding DOCX with exact TOC page numbers ===")
    docx_path, _ = build_docx(page_map)
    pdf_path = convert_to_pdf(docx_path)
    page_map_final, total_pages_final, ch1_idx_final = extract_toc_pages(pdf_path, toc_entries)
    print(f"Final PDF total pages: {total_pages_final} (Chapter 1 starts at PDF page {ch1_idx_final + 1})")

    # Verify TOC consistency
    mismatches = [(t, page_map.get(t), page_map_final.get(t)) for _, t in toc_entries if page_map.get(t) != page_map_final.get(t)]
    if mismatches:
        print("Re-running Pass 3 because TOC shifted pages:", mismatches[:5])
        docx_path, _ = build_docx(page_map_final)
        pdf_path = convert_to_pdf(docx_path)
        _, total_pages_final, _ = extract_toc_pages(pdf_path, toc_entries)
        print(f"Pass 3 Final PDF total pages: {total_pages_final}")
    else:
        print("TOC page numbers 100% stabilized and verified!")


if __name__ == "__main__":
    main()
