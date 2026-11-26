#!/usr/bin/env python3
"""
学位论文自动化规范校验与 QA 页面渲染脚本
"""
import glob
import os
import re
import pymupdf

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHAPTERS_DIR = os.path.join(BASE_DIR, "chapters")
PDF_PATH = os.path.join(BASE_DIR, "output", "面向园区网络设备的智能运维管理系统设计与实现.pdf")
QA_DIR = os.path.join(BASE_DIR, "qa_pages")


def check_markdown_consistency():
    ch_files = sorted(glob.glob(os.path.join(CHAPTERS_DIR, "ch0[1-7].md")))
    full_body = "\n".join(open(p, encoding="utf-8").read() for p in ch_files)
    back_txt = open(os.path.join(CHAPTERS_DIR, "ch08_back.md"), encoding="utf-8").read()

    cjk_count = len(re.findall(r"[\u4e00-\u9fff]", full_body))
    print(f"[CHECK] Ch1-Ch7 CJK character count: {cjk_count}")

    # Check citations
    cited = set()
    for m in re.finditer(r"\[([1-9]\d*(?:\s*[-,]\s*[1-9]\d*)*)\]", full_body):
        for part in m.group(1).split(","):
            part = part.strip()
            if "-" in part:
                a, b = map(int, part.split("-"))
                cited.update(range(a, b + 1))
            else:
                cited.add(int(part))

    ref_section = back_txt.split("# 参考文献")[1].split("# 附录A")[0]
    defined_refs = set(int(x) for x in re.findall(r"^\[(\d+)\]", ref_section, flags=re.M))
    missing_in_refs = cited - defined_refs
    uncited_refs = defined_refs - cited
    print(f"[CHECK] References defined: {len(defined_refs)}, cited: {len(cited)}")
    print(f"        Missing in refs: {sorted(missing_in_refs)}, Uncited refs: {sorted(uncited_refs)}")

    # Check figures & tables
    figs = re.findall(r"!\[图\s*(\d+\.\d+)\s+", full_body)
    tbls = re.findall(r"\*\*表\s*(\d+\.\d+)\s+", full_body)
    eqs = re.findall(r"\\tag\{(\d+\.\d+)\}", full_body)
    print(f"[CHECK] Figures ({len(figs)}): {figs}")
    print(f"[CHECK] Tables  ({len(tbls)}): {tbls}")
    print(f"[CHECK] Display Equations ({len(eqs)}): {eqs}")

    # Banned expressions per 手册
    bad_times = re.findall(r"(?:降低|减少|缩短|下降)[^。\n]{0,12}?倍", full_body)
    # Remove code blocks before checking bps
    body_no_code = re.sub(r"```[\s\S]*?```", "", full_body)
    body_no_code = re.sub(r"`[^`]+`", "", body_no_code)
    bad_bps = re.findall(r"\b\d+\s*[kMG]?bps\b", body_no_code, flags=re.I)
    print(f"[CHECK] Banned '减少X倍' occurrences: {bad_times}")
    print(f"[CHECK] Banned 'bps' in prose occurrences: {bad_bps}")


def check_pdf_and_render_qa():
    os.makedirs(QA_DIR, exist_ok=True)
    pdf = pymupdf.open(PDF_PATH)
    total = len(pdf)
    print(f"[CHECK] PDF Total Pages: {total}")

    # Verify abstracts each on 1 page
    abs_cn_pages = [i + 1 for i in range(12) if "摘  要" in pdf[i].get_text()]
    abs_en_pages = [i + 1 for i in range(12) if "Abstract" in pdf[i].get_text() or "ABSTRACT" in pdf[i].get_text()]
    print(f"[CHECK] Chinese Abstract pages: {abs_cn_pages}")
    print(f"[CHECK] English Abstract pages: {abs_en_pages}")

    # Check raw LaTeX or Markdown leakage in PDF text
    leaks = []
    md_leaks = []
    for i in range(total):
        t = pdf[i].get_text()
        if "$$" in t or "\\boldsymbol" in t or "\\frac" in t or "\\sum" in t:
            leaks.append(i + 1)
        if "**" in t or "`" in t:
            md_leaks.append(i + 1)
    print(f"[CHECK] Raw LaTeX leakage pages: {leaks}")
    print(f"[CHECK] Unparsed Markdown (** or `) leakage pages: {md_leaks}")

    # Pick 12 representative pages to render as PNGs
    targets = sorted(set([
        0,                  # P1: Chinese Cover
        1,                  # P2: English Cover
        2,                  # P3: Declaration
        3,                  # P4: Chinese Abstract
        4,                  # P5: English Abstract
        5,                  # P6: TOC start
        11,                 # P12: Chapter 1 start (adjust dynamically)
        36,                 # Ch4 formulas/algorithm
        43,                 # Ch5 figure + math
        54,                 # Ch5 table + chart
        64,                 # Ch6 Java code / sequence
        total - 1,          # Last page
    ]))
    # Find actual Ch1 start
    for i in range(total):
        if "1.1" in pdf[i].get_text() and "研究背景与意义" in pdf[i].get_text() and "目" not in pdf[i].get_text()[:30]:
            targets[6] = i
            break

    for p_idx in targets:
        if 0 <= p_idx < total:
            pix = pdf[p_idx].get_pixmap(dpi=140)
            out_png = os.path.join(QA_DIR, f"page_{p_idx+1:02d}.png")
            pix.save(out_png)
    print(f"[QA] Rendered {len(targets)} QA pages to {QA_DIR}")


if __name__ == "__main__":
    check_markdown_consistency()
    check_pdf_and_render_qa()
