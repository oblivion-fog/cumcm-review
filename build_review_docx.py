# -*- coding: utf-8 -*-
"""
把三篇评述 Markdown 草稿转成 Word 文档：第一页封面（参照 模板.docx），
其后为正文。用法：
    python build_review_docx.py <md路径> <输出docx路径> <题目> <时间>
"""
import re
import sys

import docx
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

TEAM = '集训16队'
MEMBERS = [('张天意', '25010730'), ('曹圆圆', '25080206'), ('王意元', '25080931')]


def set_run_font(run, name='微软雅黑', size=None, bold=None, color=None):
    """设置 run 字体（含中文 eastAsia）。"""
    run.font.name = name
    r = run._element.rPr
    if r is not None:
        rFonts = r.find(qn('w:rFonts'))
        if rFonts is None:
            rFonts = r.makeelement(qn('w:rFonts'), {})
            r.insert(0, rFonts)
        rFonts.set(qn('w:eastAsia'), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if color is not None:
        run.font.color.rgb = color


def add_cover(doc, title):
    """第一页封面，参照 评述_2020A炉温曲线_1.docx。"""
    p0 = doc.add_paragraph()
    set_run_font(p0.add_run('\t'), size=16, bold=True)
    p1 = doc.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_before = Pt(24)
    p1.paragraph_format.space_after = Pt(36)
    set_run_font(p1.add_run('赛题评述'), size=24, bold=True)
    # 空行
    for _ in range(2):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Pt(72)
        p.paragraph_format.space_before = Pt(18)

    def info(label, value, indent):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Pt(indent)
        p.paragraph_format.space_before = Pt(18)
        set_run_font(p.add_run(label), bold=True)
        set_run_font(p.add_run(value), bold=False)

    info('评述题目：', title, 72)
    info('集训队号：', TEAM, 60)
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Pt(60)
    p.paragraph_format.space_before = Pt(18)
    set_run_font(p.add_run('集训队员：'), bold=True)
    for name, sid in MEMBERS:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Pt(160)
        p.paragraph_format.space_before = Pt(6)
        set_run_font(p.add_run(f'{name}  {sid}'), bold=False)
    doc.add_page_break()


def add_inline_runs(p, text):
    """解析 **粗体** 与 `代码`，生成 runs。"""
    tokens = re.split(r'(\*\*.+?\*\*|`[^`]+`)', text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith('**') and tok.endswith('**'):
            set_run_font(p.add_run(tok[2:-2]), size=10.5, bold=True)
        elif tok.startswith('`') and tok.endswith('`'):
            set_run_font(p.add_run(tok[1:-1]), name='Consolas', size=9.5)
        else:
            set_run_font(p.add_run(tok), size=10.5)


def set_first_line_chars(p, chars=200, twips=420):
    """设置段落首行缩进（字符单位 200 = 2 字符，twips 为回退值）。"""
    ind = p._p.get_or_add_pPr().get_or_add_ind()
    ind.set(qn('w:firstLineChars'), str(chars))
    ind.set(qn('w:firstLine'), str(twips))


CN_NUM = {'①': '一', '②': '二', '③': '三', '④': '四', '⑤': '五'}


def add_body(doc, md_text, ref_paper):
    """把 Markdown 正文转为 Word 段落/标题/表格。"""
    lines = md_text.split('\n')
    i = 0
    in_code = False
    code_buf = []
    while i < len(lines):
        line = lines[i].rstrip()
        if line.strip().startswith('```'):
            if in_code:
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Cm(0.8)
                set_run_font(p.add_run('\n'.join(code_buf)),
                             name='Consolas', size=9)
                code_buf = []
                in_code = False
            else:
                in_code = True
            i += 1
            continue
        if in_code:
            code_buf.append(line)
            i += 1
            continue
        if not line.strip():
            i += 1
            continue
        # 表格
        if line.strip().startswith('|') and i + 1 < len(lines) and \
                re.match(r'^\s*\|[\s:\-|]+\|\s*$', lines[i + 1]):
            rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                cells = [c.strip() for c in lines[i].strip().strip('|').split('|')]
                rows.append(cells)
                i += 1
            rows = [r for r in rows if not all(set(c) <= set('-: ') for c in r)]
            if rows:
                ncols = max(len(r) for r in rows)
                tbl = doc.add_table(rows=len(rows), cols=ncols)
                tbl.style = 'Table Grid'
                for ri, r in enumerate(rows):
                    for ci in range(ncols):
                        cell = tbl.cell(ri, ci)
                        cell.paragraphs[0].text = ''
                        add_inline_runs(cell.paragraphs[0],
                                        r[ci] if ci < len(r) else '')
            continue
        # 标题
        if line.startswith('#### '):
            p = doc.add_paragraph()
            set_run_font(p.add_run(line[5:]), size=11, bold=True)
            i += 1
            continue
        if line.startswith('### '):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(12)
            set_run_font(p.add_run(line[4:]), size=None, bold=True)
            i += 1
            continue
        if line.startswith('## '):
            text = line[3:].strip()
            m = re.match(r'^([①②③④⑤])\s*(.*)$', text)
            if m:
                num = CN_NUM[m.group(1)]
                rest = m.group(2)
                if m.group(1) == '④':
                    rest = f'{ref_paper}优秀论文优缺点'
                text = f'{num}、{rest}'
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(16)
            set_run_font(p.add_run(text), size=14, bold=True)
            i += 1
            continue
        if line.startswith('# '):
            # 文档一级标题已在封面展示，正文跳过 md 的 # 行
            i += 1
            continue
        # 引用
        if line.startswith('>'):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.8)
            set_run_font(p.add_run(line.lstrip('> ').strip()),
                         size=9, color=RGBColor(0x55, 0x55, 0x55))
            i += 1
            continue
        # 列表
        m = re.match(r'^[-*]\s+(.*)$', line)
        if m:
            p = doc.add_paragraph(style='List Bullet')
            add_inline_runs(p, m.group(1))
            i += 1
            continue
        m = re.match(r'^(\d+)[.、]\s+(.*)$', line)
        if m:
            p = doc.add_paragraph(style='List Number')
            add_inline_runs(p, m.group(2))
            i += 1
            continue
        # 普通段落（合并连续行）
        para_text = line
        i += 1
        while i < len(lines) and lines[i].strip() and \
                not lines[i].strip().startswith(('#', '|', '-', '*', '>')) and \
                not re.match(r'^\d+[.、]', lines[i].strip()):
            para_text += lines[i].strip()
            i += 1
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.25
        add_inline_runs(p, para_text)
        set_first_line_chars(p)
    if code_buf:
        p = doc.add_paragraph()
        set_run_font(p.add_run('\n'.join(code_buf)), name='Consolas', size=9)


def main():
    md_path, out_path, title, ref_paper = sys.argv[1:5]
    with open(md_path, encoding='utf-8') as f:
        md_text = f.read()
    doc = Document()
    # 页面设置：A4，边距参考模板
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(3.17)
    sec.right_margin = Cm(3.17)
    sec.top_margin = Cm(2.54)
    sec.bottom_margin = Cm(2.54)
    # Normal 样式默认字体
    normal = doc.styles['Normal']
    normal.font.name = '微软雅黑'
    normal.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    normal.font.size = Pt(12)
    add_cover(doc, title)
    add_body(doc, md_text, ref_paper)
    doc.save(out_path)
    print('已生成:', out_path)


if __name__ == '__main__':
    main()
