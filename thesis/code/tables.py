# -*- coding: utf-8 -*-
"""tables.py —— 三线表与版面工具"""
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


def set_run_font(run, cn='宋体', en='Times New Roman', size=10.5, bold=False, italic=False):
    run.font.name = en
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    rFonts.set(qn('w:ascii'), en)
    rFonts.set(qn('w:hAnsi'), en)
    rFonts.set(qn('w:eastAsia'), cn)
    rFonts.set(qn('w:cs'), en)


def cell_text(cell, text, font=9, bold=False, align='center', cn='宋体'):
    cell.text = ''
    lines = str(text).split('\n')
    for i, ln in enumerate(lines):
        p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        p.alignment = {'center': WD_ALIGN_PARAGRAPH.CENTER,
                       'left': WD_ALIGN_PARAGRAPH.LEFT,
                       'right': WD_ALIGN_PARAGRAPH.RIGHT}[align]
        pf = p.paragraph_format
        pf.space_before = Pt(0); pf.space_after = Pt(0)
        pf.line_spacing = 1.0
        r = p.add_run(ln)
        set_run_font(r, cn=cn, size=font, bold=bold)


def _no_borders(table):
    tblPr = table._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = OxmlElement('w:' + edge)
        el.set(qn('w:val'), 'none')
        el.set(qn('w:sz'), '0')
        el.set(qn('w:space'), '0')
        borders.append(el)
    tblPr.append(borders)


def _edge(el_name, sz):
    el = OxmlElement('w:' + el_name)
    el.set(qn('w:val'), 'single')
    el.set(qn('w:sz'), str(sz))
    el.set(qn('w:space'), '0')
    el.set(qn('w:color'), '000000')
    return el


def _row_bottom(row, sz=6):
    for c in row.cells:
        tcPr = c._tc.get_or_add_tcPr()
        b = OxmlElement('w:tcBorders')
        b.append(_edge('bottom', sz))
        tcPr.append(b)


def _table_edges(table, sz=12):
    tblPr = table._tbl.tblPr
    b = OxmlElement('w:tblBorders')
    b.append(_edge('top', sz))
    b.append(_edge('bottom', sz))
    tblPr.append(b)


def _cell_margins(table, l=0.08, r=0.08, t=0.0, b=0.0):
    tblPr = table._tbl.tblPr
    mar = OxmlElement('w:tblCellMar')
    for nm, v in (('left', l), ('right', r), ('top', t), ('bottom', b)):
        el = OxmlElement('w:' + nm)
        el.set(qn('w:w'), str(int(Cm(v).twips)))
        el.set(qn('w:type'), 'dxa')
        mar.append(el)
    tblPr.append(mar)


def _repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement('w:tblHeader')
    el.set(qn('w:val'), 'true')
    trPr.append(el)


def _cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement('w:cantSplit')
    el.set(qn('w:val'), 'true')
    trPr.append(el)


def add_three_line_table(doc, header, rows, widths, font=9, header_font=9,
                         note=None, caption=None, first_col_left=True, aligns=None):
    """rows: list of list; 支持 {'span': n, 'text': ...} 的分组行"""
    if caption:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(caption)
        set_run_font(r, cn='黑体', size=10.5, bold=False)

    ncol = len(header)
    table = doc.add_table(rows=1, cols=ncol)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    _no_borders(table)
    _table_edges(table, 12)
    _cell_margins(table)
    # 固定列宽
    tblPr = table._tbl.tblPr
    layout = OxmlElement('w:tblLayout')
    layout.set(qn('w:type'), 'fixed')
    tblPr.append(layout)
    tblW = OxmlElement('w:tblW')
    tblW.set(qn('w:w'), str(int(sum(widths) * 567)))
    tblW.set(qn('w:type'), 'dxa')
    tblPr.append(tblW)
    grid = table._tbl.find(qn('w:tblGrid'))
    if grid is not None:
        for i, gc in enumerate(grid.findall(qn('w:gridCol'))):
            gc.set(qn('w:w'), str(int(widths[i] * 567)))

    hdr = table.rows[0]
    for j, h in enumerate(header):
        c = hdr.cells[j]
        c.width = Cm(widths[j])
        al = aligns[j] if aligns is not None else 'center'
        cell_text(c, h, font=header_font, align=al)
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    _row_bottom(hdr, 6)
    _repeat_header(hdr)
    _cant_split(hdr)

    for row in rows:
        tr = table.add_row()
        _cant_split(tr)
        if isinstance(row, dict) and 'span' in row:
            cell = tr.cells[0]
            cell.merge(tr.cells[-1])
            for p in cell.paragraphs[1:]:
                p._element.getparent().remove(p._element)
            cell_text(cell, row['text'], font=font, bold=row.get('bold', False), align='left')
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            continue
        for j, val in enumerate(row):
            c = tr.cells[j]
            c.width = Cm(widths[j])
            if aligns is not None:
                al = aligns[j]
            else:
                al = 'left' if (j == 0 and first_col_left) else 'center'
            cell_text(c, val, font=font, bold=False, align=al)
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    if note:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf = p.paragraph_format
        pf.space_before = Pt(2); pf.space_after = Pt(10)
        pf.line_spacing = 1.0
        r = p.add_run(note)
        set_run_font(r, size=8.5)
    return table


def add_figure(doc, path, width_cm, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Cm(width_cm))
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_after = Pt(10)
    r = p2.add_run(caption)
    set_run_font(r, cn='黑体', size=10.5)


def star(p):
    return '***' if p < 0.01 else ('**' if p < 0.05 else ('*' if p < 0.1 else ''))


def coef_str(c, p, nd=4):
    if abs(c) < 10 ** (-nd) and c != 0:
        s = f'{c:.{nd + 1}f}'
    else:
        s = f'{c:.{nd}f}'
    return s + star(p)


def t_str(t):
    return f'({t:.2f})'