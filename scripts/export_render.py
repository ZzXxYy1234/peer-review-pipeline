#!/usr/bin/env python3
"""Word 导出 PDF 并逐页渲染 PNG，供逐页目视验收。

Windows 走 Word COM；其它平台回退 soffice（须自查字体是否被替换）。
"""
import argparse
import os
import shutil
import subprocess
import sys


def to_pdf(docx, pdf):
    if os.path.exists(pdf):
        os.remove(pdf)
    if sys.platform.startswith("win"):
        ps = ("$w=New-Object -ComObject Word.Application; $w.Visible=$false; "
              f"$doc=$w.Documents.Open('{docx}', $false, $true); $doc.SaveAs('{pdf}', 17); "
              "$doc.Close(0); $w.Quit()")
        subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True)
    else:
        soffice = shutil.which("soffice") or shutil.which("libreoffice")
        if not soffice:
            sys.exit("no Word/LibreOffice available to export PDF")
        subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir",
                        os.path.dirname(pdf), docx], capture_output=True)
    if not os.path.exists(pdf):
        sys.exit("PDF export failed")


def render(pdf, png_dir, dpi):
    import pymupdf
    os.makedirs(png_dir, exist_ok=True)
    doc = pymupdf.open(pdf)
    for i, page in enumerate(doc, 1):
        page.get_pixmap(dpi=dpi).save(os.path.join(png_dir, f"p{i}.png"))
    print(f"pages={doc.page_count} png -> {png_dir}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--docx", required=True)
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--png-dir", required=True)
    ap.add_argument("--dpi", type=int, default=130)
    args = ap.parse_args()

    to_pdf(os.path.abspath(args.docx), os.path.abspath(args.pdf))
    print(f"pdf -> {args.pdf} ({os.path.getsize(args.pdf)} bytes)")
    render(args.pdf, args.png_dir, args.dpi)


if __name__ == "__main__":
    main()
