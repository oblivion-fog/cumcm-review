"""
将 Markdown 评述文档转换为带中文支持的 PDF。
用法: python md_to_pdf.py <input_md> <output_pdf> [title]
依赖: reportlab（已装在 mathmodel venv）
中文字体: 尝试使用系统宋体/黑体，失败则用 reportlab 自带 CID 字体 STSong-Light。
"""
import sys, os, re
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                PageBreak, Table, TableStyle)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont

def setup_cjk():
    # 优先尝试系统中文字体（Windows 常见路径）
    candidates = [
        "C:/Windows/Fonts/simsun.ttc",   # 宋体
        "C:/Windows/Fonts/simhei.ttf",   # 黑体
        "C:/Windows/Fonts/msyh.ttc",     # 微软雅黑
        "C:/Windows/Fonts/STSONG.TTF",
    ]
    for fp in candidates:
        if os.path.exists(fp):
            try:
                if fp.lower().endswith(".ttc"):
                    pdfmetrics.registerFont(TTFont := __import__("reportlab.pdfbase.ttfonts").pdfbase.ttfonts.TTFont("CJK", fp, subfontIndex=0))
                else:
                    from reportlab.pdfbase.ttfonts import TTFont as _TT
                    pdfmetrics.registerFont(_TT("CJK", fp))
                return "CJK"
            except Exception:
                continue
    # 回退到 CID 字体（无需外部文件）
    try:
        pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))
        return "STSong-Light"
    except Exception:
        return "Helvetica"

def md_to_flowables(md_text, base_dir, cjk):
    styles = getSampleStyleSheet()
    body = ParagraphStyle("Body", parent=styles["Normal"], fontName=cjk,
                          fontSize=10.5, leading=17, alignment=TA_JUSTIFY,
                          spaceAfter=6)
    h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontName=cjk,
                        fontSize=15, leading=22, spaceBefore=10, spaceAfter=8)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontName=cjk,
                        fontSize=12.5, leading=18, spaceBefore=8, spaceAfter=5)
    h3 = ParagraphStyle("H3", parent=styles["Heading3"], fontName=cjk,
                        fontSize=11, leading=16, spaceBefore=6, spaceAfter=4)
    cap = ParagraphStyle("Cap", parent=body, fontSize=9, leading=13,
                         alignment=TA_CENTER, textColor="#555555")

    flow = []
    lines = md_text.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        # 图片 ![alt](path)
        m = re.match(r"^!\[(.*?)\]\((.*?)\)$", line.strip())
        if m:
            img_path = os.path.join(base_dir, m.group(2)) if not os.path.isabs(m.group(2)) else m.group(2)
            if os.path.exists(img_path):
                try:
                    from PIL import Image as PILImage
                    iw, ih = PILImage.open(img_path).size
                    maxw = 160 * mm
                    ratio = min(maxw / iw, 1.0)
                    w = iw * ratio
                    h = ih * ratio
                    flow.append(Image(img_path, width=w, height=h))
                    if m.group(1):
                        flow.append(Paragraph("图：" + m.group(1), cap))
                except Exception:
                    pass
            i += 1
            continue
        # 标题
        if line.startswith("### "):
            flow.append(Paragraph(esc(line[4:]), h3)); i += 1; continue
        if line.startswith("## "):
            flow.append(Paragraph(esc(line[3:]), h2)); i += 1; continue
        if line.startswith("# "):
            flow.append(Paragraph(esc(line[2:]), h1)); i += 1; continue
        # 无序列表
        if re.match(r"^[-*] ", line):
            flow.append(Paragraph("• " + esc(line[2:]), body)); i += 1; continue
        # 有序列表
        m = re.match(r"^\d+\.\s+", line)
        if m:
            flow.append(Paragraph(esc(line), body)); i += 1; continue
        # 表格（简单处理：| 分隔）
        if line.strip().startswith("|") and i + 1 < len(lines) and lines[i+1].strip().startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                rows.append(cells)
                i += 1
            # 去掉分隔行
            rows = [r for r in rows if not all(set(c) <= set("-: ") for c in r)]
            if rows:
                data = [[Paragraph(esc(c), body) for c in r] for r in rows]
                t = Table(data, hAlign="LEFT")
                t.setStyle(TableStyle([
                    ("GRID", (0,0), (-1,-1), 0.5, "#999999"),
                    ("BACKGROUND", (0,0), (-1,0), "#EEEEEE"),
                    ("VALIGN", (0,0), (-1,-1), "TOP"),
                ]))
                flow.append(t)
            continue
        # 普通段落（合并连续行）
        para = line
        i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].strip().startswith(("#","|","!","-","*")) and not re.match(r"^\d+\.\s", lines[i]):
            para += "<br/>" + lines[i].strip()
            i += 1
        flow.append(Paragraph(esc(para), body))
    return flow

def esc(text):
    # 转义 XML 并在 <sub>/<super> 标记处还原（若文本含下标标记）
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = text.replace("&lt;sub&gt;", "<sub>").replace("&lt;/sub&gt;", "</sub>")
    text = text.replace("&lt;super&gt;", "<super>").replace("&lt;/super&gt;", "</super>")
    text = text.replace("\u00b2", "<super>2</super>").replace("\u00b3", "<super>3</super>")
    return text

def build(md_path, pdf_path):
    base_dir = os.path.dirname(md_path)
    with open(md_path, encoding="utf-8") as f:
        md = f.read()
    cjk = setup_cjk()
    flow = md_to_flowables(md, base_dir, cjk)
    doc = SimpleDocTemplate(pdf_path, pagesize=A4,
                            leftMargin=20*mm, rightMargin=20*mm,
                            topMargin=18*mm, bottomMargin=18*mm,
                            title=os.path.basename(md_path))
    doc.build(flow)
    print("PDF 生成:", pdf_path, "字体:", cjk)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("usage: md_to_pdf.py input.md output.pdf")
        sys.exit(1)
    build(sys.argv[1], sys.argv[2])
