#!/usr/bin/env python3
"""按 MDPI 审稿模板生成英文正式版与中文对照版 DOCX（含 Word 原生上下标）。

review.json 结构见 references/mdpi-format.md。
"""
import argparse
import json
import os
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

FONT = "Times New Roman"
FONT_CJK = "SimSun"
TOKEN = re.compile(r"(\*\*.+?\*\*|_\{.+?\}|\^\{.+?\})")


def set_run_font(run, size=None, bold=None, ascii_font=FONT):
    run.font.name = ascii_font
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT_CJK)
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold


def add_marked(par, text, size=12, bold=False):
    """解析 **bold**、_{sub}、^{sup} 标记，写入原生 run。"""
    for piece in TOKEN.split(text):
        if not piece:
            continue
        if piece.startswith("**") and piece.endswith("**"):
            r = par.add_run(piece[2:-2])
            set_run_font(r, size, True)
        elif piece.startswith("_{"):
            r = par.add_run(piece[2:-1])
            set_run_font(r, size, bold)
            r.font.subscript = True
        elif piece.startswith("^{"):
            r = par.add_run(piece[2:-1])
            set_run_font(r, size, bold)
            r.font.superscript = True
        else:
            r = par.add_run(piece)
            set_run_font(r, size, bold)


def new_doc():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    for attr in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
        setattr(sec, attr, Cm(2.54))
    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(12)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT_CJK)

    # Heading 4 在默认模板里是斜体+蓝色，这里压成正文样式（TNR 12 pt 黑色不加粗）
    h4 = doc.styles["Heading 4"]
    h4.font.name = FONT
    h4.font.size = Pt(12)
    h4.font.bold = False
    h4.font.italic = False
    h4.font.color.rgb = RGBColor(0, 0, 0)
    h4.element.rPr.rFonts.set(qn("w:eastAsia"), FONT_CJK)
    return doc


def title(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    add_marked(p, text, size=18)


def heading(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    add_marked(p, text, size=16, bold=True)


def body(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    f = p.paragraph_format
    f.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    f.space_after = Pt(6)
    add_marked(p, text, size=12)


def item(doc, number, en, zh, ref, lang):
    p = doc.add_paragraph(style="Heading 4")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    f = p.paragraph_format
    f.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    f.space_after = Pt(6)
    base = en if lang == "en" else zh
    base = re.sub(r"^\d{1,2}\)\s*", "", base or "")   # 防止 spec 里已带编号导致双重编号
    text = f"{number}) {base}"
    if ref:
        text += (" For reference (optional, not required): " if lang == "en"
                 else " For reference（供参考，非必须）：") + ref
    add_marked(p, text, size=12, bold=False)
    # Heading 4 样式在某些模板里自带加粗/蓝色，这里强制覆盖
    for r in p.runs:
        r.font.bold = False
        r.font.italic = False
        r.font.color.rgb = RGBColor(0, 0, 0)


def build(spec, out, lang):
    doc = new_doc()
    title(doc, spec.get("title", "Reviewer Comments") if lang == "en" else spec.get("title_zh", "审稿意见"))
    for sec in spec["sections"]:
        heading(doc, sec["heading"] if lang == "en" else sec.get("zh", sec["heading"]))
        for para in sec.get("paras", []):
            if isinstance(para, str):
                body(doc, para)
            else:
                body(doc, para.get("en", "") if lang == "en" else para.get("zh", ""))
        for n, it in enumerate(sec.get("items", []), 1):
            item(doc, n, it.get("en", ""), it.get("zh", ""), it.get("ref"), lang)
    doc.save(out)
    print(f"{lang}: {out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out-en", required=True)
    ap.add_argument("--out-cn", required=True)
    args = ap.parse_args()

    with open(args.spec, encoding="utf-8") as f:
        spec = json.load(f)
    os.makedirs(os.path.dirname(os.path.abspath(args.out_en)), exist_ok=True)
    build(spec, args.out_en, "en")
    build(spec, args.out_cn, "cn")


if __name__ == "__main__":
    main()
