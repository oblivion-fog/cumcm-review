import os, glob, sys
from pdfplumber import open as pdf_open
from docx import Document

SRC = r"C:\Users\miwus\Desktop\0学习资料\un study\2Math Model\lesson resource\评述"
OUT = r"C:\Users\miwus\Desktop\0学习资料\un study\2Math Model\lesson resource\评述\outputs"

mapping = {
    "20A": [
        (os.path.join(SRC, "20A", "2020年国赛A题- 炉温曲线", "2020A-炉温曲线.docx"), "problem_20A.md"),
    ],
    "22C": [
        (os.path.join(SRC, "22C", "C题 古代玻璃制品的成分析与鉴别", "C题.pdf"), "problem_22C.md"),
    ],
    "23A": [
        (os.path.join(SRC, "23A", "2023 国赛A题（本科生题）", "A题.pdf"), "problem_23A.md"),
    ],
}

def extract_pdf(path):
    txt = []
    with pdf_open(path) as pdf:
        for i, page in enumerate(pdf.pages):
            t = page.extract_text() or ""
            txt.append(f"\n--- Page {i+1} ---\n" + t)
    return "\n".join(txt)

def extract_docx(path):
    doc = Document(path)
    lines = []
    for p in doc.paragraphs:
        if p.text.strip():
            lines.append(p.text)
    # tables
    for ti, tbl in enumerate(doc.tables):
        lines.append(f"\n--- Table {ti+1} ---")
        for row in tbl.rows:
            cells = [c.text.strip() for c in row.cells]
            lines.append(" | ".join(cells))
    return "\n".join(lines)

for folder, items in mapping.items():
    raw_dir = os.path.join(OUT, folder, "raw_texts")
    os.makedirs(raw_dir, exist_ok=True)
    for path, name in items:
        if not os.path.exists(path):
            print("MISSING", path)
            continue
        print("Extracting", path)
        try:
            if path.lower().endswith(".pdf"):
                content = extract_pdf(path)
            elif path.lower().endswith(".docx"):
                content = extract_docx(path)
            else:
                continue
            outpath = os.path.join(raw_dir, name)
            with open(outpath, "w", encoding="utf-8") as f:
                f.write(content)
            print("  ->", outpath, len(content), "chars")
        except Exception as e:
            print("ERROR", path, e)

# Extract all excellent papers as well (just text dump limited)
papers = {
    "20A": glob.glob(os.path.join(SRC, "20A", "*.pdf")),
    "22C": glob.glob(os.path.join(SRC, "22C", "*.pdf")),
    "23A": glob.glob(os.path.join(SRC, "23A", "*.pdf")),
}
for folder, plist in papers.items():
    raw_dir = os.path.join(OUT, folder, "raw_texts")
    os.makedirs(raw_dir, exist_ok=True)
    for path in plist:
        base = os.path.splitext(os.path.basename(path))[0]
        outname = base + ".md"
        if os.path.exists(os.path.join(raw_dir, outname)):
            continue
        print("Extracting paper", path)
        try:
            content = extract_pdf(path)
            # limit very large files
            with open(os.path.join(raw_dir, outname), "w", encoding="utf-8") as f:
                f.write(content)
            print("  ->", outname, len(content), "chars")
        except Exception as e:
            print("ERROR", path, e)
print("DONE")
