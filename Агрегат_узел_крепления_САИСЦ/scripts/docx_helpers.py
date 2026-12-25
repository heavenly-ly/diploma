#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Вспомогательные функции оформления документов (ГОСТ 7.32-2017):
Times New Roman 14 pt, интервал 1,5, поля 2/2/3/1,5 см, таблицы 12 pt.

Разметка в тексте:
  $x$        — курсив (переменная);
  _{...}     — нижний индекс;
  ^{...}     — верхний индекс;
Одиночная латинская буква перед индексом автоматически набирается курсивом
(T_{пкр}, m_{пуст}, K_{сл.вер}^{0,23}).
"""

import os
import re

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

FONT = 'Times New Roman'
TEXT_WIDTH_CM = 16.5          # 21 − 3 − 1,5
INDENT_CM = 1.25

TOKEN = re.compile(r"(\$[^$]+\$)|(_\{[^}]*\})|(\^\{[^}]*\})")
NBSP = '\u00a0'
MINUS = '\u2212'


# ------------------------------------------------------------
# числа в русской записи
# ------------------------------------------------------------
def num(x, nd=0):
    """1234567.5 -> '1 234 567,5' (неразрывный пробел, запятая, типографский минус)."""
    s = f"{x:,.{nd}f}".replace(",", NBSP).replace(".", ",")
    return s.replace("-", MINUS)


def pct(a, b, nd=1):
    """Относительное отклонение a от b: '+12,6 %'."""
    v = (a / b - 1.0) * 100.0
    sign = '+' if v >= 0 else MINUS
    return f"{sign}{abs(v):.{nd}f}".replace('.', ',') + " %"


def pc(x, nd=1):
    """Доля (0,331) -> '33,1 %'."""
    return f"{x * 100:.{nd}f}".replace('.', ',') + " %"


def F(text, **kw):
    """Подстановка значений в текст: '… [[name]] …'."""
    for k, v in kw.items():
        text = text.replace("[[" + k + "]]", str(v))
    assert "[[" not in text, f"не подставлено: {text[:80]}"
    return text


# ------------------------------------------------------------
# низкоуровневые средства
# ------------------------------------------------------------
def _run_font(run, size=14, bold=False, italic=False, sub=False, sup=False):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if sub:
        run.font.subscript = True
    if sup:
        run.font.superscript = True
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.insert(0, rFonts)
    for attr in ('w:asciiTheme', 'w:hAnsiTheme', 'w:eastAsiaTheme', 'w:cstheme'):
        if rFonts.get(qn(attr)) is not None:
            del rFonts.attrib[qn(attr)]
    for attr in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'):
        rFonts.set(qn(attr), FONT)


def _style_fonts(style):
    rPr = style.element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.insert(0, rFonts)
    for attr in ('w:asciiTheme', 'w:hAnsiTheme', 'w:eastAsiaTheme', 'w:cstheme'):
        if rFonts.get(qn(attr)) is not None:
            del rFonts.attrib[qn(attr)]
    for attr in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'):
        rFonts.set(qn(attr), FONT)
    color = rPr.find(qn('w:color'))
    if color is not None:
        for attr in ('w:themeColor', 'w:themeShade', 'w:themeTint'):
            if color.get(qn(attr)) is not None:
                del color.attrib[qn(attr)]
        color.set(qn('w:val'), '000000')


def _row_flags(row, header=False):
    """Повторение шапки на новой странице и неразрывность строки таблицы."""
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement('w:cantSplit'))
    if header:
        el = OxmlElement('w:tblHeader')
        el.set(qn('w:val'), 'true')
        trPr.append(el)


def _add_page_number(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fld = OxmlElement('w:fldSimple')
    fld.set(qn('w:instr'), ' PAGE ')
    r = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')
    rf = OxmlElement('w:rFonts')
    for attr in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'):
        rf.set(qn(attr), FONT)
    sz = OxmlElement('w:sz')
    sz.set(qn('w:val'), '28')
    rPr.append(rf)
    rPr.append(sz)
    t = OxmlElement('w:t')
    t.text = '1'
    r.append(rPr)
    r.append(t)
    fld.append(r)
    p._p.append(fld)


# ------------------------------------------------------------
# документ
# ------------------------------------------------------------
def new_document():
    doc = Document()
    st = doc.styles['Normal']
    st.font.name = FONT
    st.font.size = Pt(14)
    _style_fonts(st)
    pf = st.paragraph_format
    pf.line_spacing = 1.5
    pf.space_after = Pt(0)
    pf.space_before = Pt(0)

    sec = doc.sections[0]
    sec.page_width = Cm(21)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2)
    sec.bottom_margin = Cm(2)
    sec.left_margin = Cm(3)
    sec.right_margin = Cm(1.5)
    _add_page_number(sec)

    for name, italic in (('Heading 1', False), ('Heading 2', False),
                         ('Heading 3', True)):
        hs = doc.styles[name]
        hs.font.name = FONT
        hs.font.size = Pt(14)
        hs.font.bold = True
        hs.font.italic = italic
        hs.font.color.rgb = RGBColor(0, 0, 0)
        _style_fonts(hs)
        hpf = hs.paragraph_format
        hpf.line_spacing = 1.5
        hpf.space_before = Pt(12)
        hpf.space_after = Pt(12)
        hpf.keep_with_next = True
    return doc


def rich(p, text, size=14, bold=False):
    """Добавить в абзац текст с разметкой (курсив, индексы)."""
    pos = 0
    for m in TOKEN.finditer(text):
        seg = text[pos:m.start()]
        is_idx = bool(m.group(2) or m.group(3))
        if seg:
            last, prev = seg[-1], (seg[-2] if len(seg) > 1 else '')
            single_latin = re.fullmatch(r"[A-Za-z]", last) and (
                len(seg) == 1 or re.fullmatch(r"[^A-Za-zА-Яа-яЁё0-9]", prev))
            if is_idx and single_latin:
                if len(seg) > 1:
                    _run_font(p.add_run(seg[:-1]), size, bold)
                _run_font(p.add_run(last), size, bold, italic=True)
            else:
                _run_font(p.add_run(seg), size, bold)
        if m.group(1):
            _run_font(p.add_run(m.group(1)[1:-1]), size, bold, italic=True)
        elif m.group(2):
            _run_font(p.add_run(m.group(2)[2:-1]), size, bold, sub=True)
        else:
            _run_font(p.add_run(m.group(3)[2:-1]), size, bold, sup=True)
        pos = m.end()
    tail = text[pos:]
    if tail:
        _run_font(p.add_run(tail), size, bold)
    return p


def para(doc, text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=True, size=14,
         bold=False, space_after=0, space_before=0, keep_next=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    p.alignment = align
    pf.first_line_indent = Cm(INDENT_CM) if indent else Cm(0)
    pf.space_after = Pt(space_after)
    pf.space_before = Pt(space_before)
    pf.keep_with_next = keep_next
    rich(p, text, size=size, bold=bold)
    return p


def heading(doc, text, level):
    p = doc.add_paragraph(style='Heading %d' % level)
    pf = p.paragraph_format
    if level == 1:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf.first_line_indent = Cm(0)
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf.first_line_indent = Cm(INDENT_CM)
    rich(p, text)
    return p


def caption(doc, text, before=6, after=6):
    """Наименование таблицы (перед таблицей) или рисунка (после рисунка)."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    rich(p, text)
    return p


def blank(doc, pts=6):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.line_spacing = 1.0
    pf.space_after = Pt(pts)
    _run_font(p.add_run(''), 12)
    return p


def formula(doc, lines, number):
    """Формула по центру, номер — у правого края (8.x)."""
    if isinstance(lines, str):
        lines = [lines]
    n = len(lines)
    for i, line in enumerate(lines):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.first_line_indent = Cm(0)
        pf.space_before = Pt(6) if i == 0 else Pt(0)
        pf.space_after = Pt(6) if i == n - 1 else Pt(0)
        if i < n - 1:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            rich(p, line)
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            pf.tab_stops.add_tab_stop(Cm(TEXT_WIDTH_CM / 2), WD_TAB_ALIGNMENT.CENTER)
            pf.tab_stops.add_tab_stop(Cm(TEXT_WIDTH_CM), WD_TAB_ALIGNMENT.RIGHT)
            rich(p, '\t' + line + '\t(' + str(number) + ')')
    return number


# ------------------------------------------------------------
# контроль ширины колонок по метрикам Times New Roman
# ------------------------------------------------------------
WIDTH_ISSUES = []       # (колонка, слово, нужно см, есть см)
_FONTS = {}

try:
    from PIL import ImageFont
except ImportError:          # Pillow нет — контроль пропускается
    ImageFont = None


def _font(key):
    """Times New Roman из системы (200 пкс = 1 em); None, если файл недоступен."""
    if ImageFont is None:
        return None
    if key not in _FONTS:
        name = {"r": "times.ttf", "b": "timesbd.ttf",
                "i": "timesi.ttf", "bi": "timesbi.ttf"}[key]
        path = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", name)
        if not os.path.exists(path):
            return None
        _FONTS[key] = ImageFont.truetype(path, 200)
    return _FONTS[key]


def _width_pt(text, size=12, bold=False):
    """Ширина текста с разметкой, пт (индексы — 0,65 кегля); None — без контроля."""
    w, pos = 0.0, 0
    for m in TOKEN.finditer(text):
        seg = text[pos:m.start()]
        if seg:
            v = _font("b" if bold else "r")
            if v is None:
                return None
            w += v.getlength(seg) * size / 200.0
        if m.group(1):
            v = _font("bi" if bold else "i")
            if v is None:
                return None
            w += v.getlength(m.group(1)[1:-1]) * size / 200.0
        else:
            v = _font("b" if bold else "r")
            if v is None:
                return None
            w += v.getlength((m.group(2) or m.group(3))[2:-1]) * size * 0.65 / 200.0
        pos = m.end()
    tail = text[pos:]
    if tail:
        v = _font("b" if bold else "r")
        if v is None:
            return None
        w += v.getlength(tail) * size / 200.0
    return w


def _check_widths(headers, rows, widths, pad_cm):
    """Найти слова, не помещающиеся в колонку (перенос внутри слова)."""
    if _font("r") is None:
        return
    for ci, w in enumerate(widths):
        avail = (w - 2 * pad_cm) / 2.54 * 72.0
        cells = [(headers[ci], True)] + [(r[ci], False) for r in rows]
        worst, worst_w = None, 0.0
        for val, bold in cells:
            # неразрывные части слова: пробелы, переносы строк, мягкие переносы
            # и невидимые точки разрыва (после мягкого переноса идёт дефис)
            parts = re.split(r"[ \n\u00ad\u200b]+", str(val))
            for k, tok in enumerate(parts):
                if not tok:
                    continue
                if k and "\u00ad" in str(val):
                    tok = tok + "-"
                if tok.count("$") % 2:
                    tok = tok.replace("$", "")
                wpt = _width_pt(tok, 12, bold)
                if wpt is not None and wpt > worst_w:
                    worst, worst_w = tok, wpt
        # запас 5 %: фактическая ширина набора в Word / LibreOffice чуть больше метрик
        worst_w *= 1.05
        if worst_w > avail + 0.75:      # допуск на округление ширины колонки
            WIDTH_ISSUES.append((ci + 1, worst, round(worst_w / 72 * 2.54, 2), w))
        if os.environ.get("DOCX_WIDTH_DEBUG") and worst is not None:
            print(f"   кол.{ci + 1}: «{worst}» нужно {worst_w / 72 * 2.54:.2f} см, "
                  f"есть {avail / 72 * 2.54:.2f} см")


def _fill_row(row, values, left_cols):
    for i, val in enumerate(values):
        cell = row.cells[i]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        pf = p.paragraph_format
        pf.first_line_indent = Cm(0)
        pf.line_spacing = 1.0
        pf.space_after = Pt(0)
        pf.space_before = Pt(0)
        p.alignment = (WD_ALIGN_PARAGRAPH.LEFT if i in left_cols
                       else WD_ALIGN_PARAGRAPH.CENTER)
        parts = str(val).split('\n')
        for j, part in enumerate(parts):
            if j:
                p = cell.add_paragraph()
                p.paragraph_format.first_line_indent = Cm(0)
                p.paragraph_format.line_spacing = 1.0
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.space_before = Pt(0)
                p.alignment = (WD_ALIGN_PARAGRAPH.LEFT if i in left_cols
                               else WD_ALIGN_PARAGRAPH.CENTER)
            rich(p, part, size=12, bold=False)


def table(doc, headers, rows, widths, left_cols=(), pad=0.1, keep=None):
    """Таблица 12 pt: шапка — по центру, текстовые столбцы — по левому краю.
    pad — ширина левого и правого полей ячейки, см; keep — не разрывать таблицу
    по страницам (по умолчанию — для таблиц не длиннее 13 строк)."""
    assert abs(sum(widths) - TEXT_WIDTH_CM) < 0.05, f"сумма ширин {sum(widths)}"
    _check_widths(headers, rows, widths, pad)
    keep = len(rows) <= 13 if keep is None else keep
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = doc.styles['Table Grid']
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr = t._tbl.tblPr
    tblW = tblPr.find(qn('w:tblW'))
    if tblW is None:
        tblW = OxmlElement('w:tblW')
        tblPr.append(tblW)
    tblW.set(qn('w:type'), 'dxa')
    tblW.set(qn('w:w'), str(int(sum(widths) / 2.54 * 1440)))
    mar = OxmlElement('w:tblCellMar')
    for side in ('left', 'right'):
        el = OxmlElement('w:' + side)
        el.set(qn('w:w'), str(int(pad / 2.54 * 1440)))
        el.set(qn('w:type'), 'dxa')
        mar.append(el)
    look = tblPr.find(qn('w:tblLook'))
    if look is not None:
        look.addprevious(mar)
    else:
        tblPr.append(mar)
    for gc, w in zip(t._tbl.tblGrid.findall(qn('w:gridCol')), widths):
        gc.set(qn('w:w'), str(int(w / 2.54 * 1440)))

    hdr = t.rows[0]
    _fill_row(hdr, headers, ())
    for c in hdr.cells:
        for p in c.paragraphs:
            for r in p.runs:
                r.bold = True
    _row_flags(hdr, header=True)
    for vals in rows:
        row = t.add_row()
        _fill_row(row, vals, left_cols)
        _row_flags(row)
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
    if keep:
        tied = t.rows[:-1]                 # вся таблица на одной странице
    else:
        # шапка с двумя первыми и две последние строки не разрываются
        tied = list(t.rows[:2]) + list(t.rows[-2:-1])
    for row in tied:
        # «не отрывать от следующего»
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.keep_with_next = True
    return t


def figure(doc, path, width_cm, caption_text):
    doc.add_picture(path, width=Cm(width_cm))
    p = doc.paragraphs[-1]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.line_spacing = 1.0
    pf.space_before = Pt(6)
    pf.space_after = Pt(6)
    pf.keep_with_next = True
    caption(doc, caption_text, before=0, after=6)
