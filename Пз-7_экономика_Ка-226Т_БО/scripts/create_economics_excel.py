#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Расчётная книга Excel экономики патрульного вертолёта Ка-226Т с САИСЦ.

Листы повторяют расчётные таблицы главы 8 (8.1–8.27). Все зависимые величины —
живые формулы: достаточно изменить исходные данные (выделены синим) на листе
«Исходные данные». Лист «Проверка» сверяет результаты формул с расчётным
скриптом calc_economics_ka226t_bo.py (results_economics_ka226t_bo.json).

Оформление — по шаблону навыка xlsx (templates/base.py); если шаблон не найден,
используется встроенный набор тех же стилевых констант.
"""

import glob
import json
import os
import sys

from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.marker import Marker
from openpyxl.drawing.line import LineProperties
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import column_index_from_string, get_column_letter

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.normpath(os.path.join(SCRIPT_DIR, os.pardir))
OUT = os.path.join(BASE_DIR, "Экономика_Ка-226Т_патрульный.xlsx")

with open(os.path.join(SCRIPT_DIR, "results_economics_ka226t_bo.json"),
          encoding="utf-8") as f:
    R = json.load(f)
NZ, P, T = R["norms"], R["project"], R["prototype"]
N_LIST = NZ["N_list"] + [20, 50]            # серийность: таблица + анализ
LB_LIST = NZ["Lb_list"]
TCH_LIST = NZ["Tch_d_list"]
T_HOR = NZ["T_hor"]
SIDES = (("p", P), ("t", T))                 # проект / прототип
PRO, PROTO = "Проект (ВК-650В, САИСЦ)", "Прототип (Arrius 2G1)"


# ============================================================
# стили навыка xlsx
# ============================================================
def _find_base():
    pattern = os.path.join(os.path.expanduser("~"), ".zcode", "cli", "plugins",
                           "cache", "zcode-plugins-official", "spreadsheets", "*",
                           "skills", "xlsx", "templates", "base.py")
    found = sorted(glob.glob(pattern))
    if found:
        sys.path.insert(0, os.path.dirname(found[-1]))
        import base
        return base
    return None


base = _find_base()
if base is not None:
    # шрифт — из числа установленных в системе (как в пояснительной записке)
    base.FONT_NAME = "Times New Roman"
    base.HEADER_BOLD = True
else:                                        # резервный набор тех же констант
    class base:
        FONT_NAME, HEADER_BOLD = "Times New Roman", True
        PRIMARY, PRIMARY_LIGHT = "1B2A4A", "D6E4F0"
        SECONDARY = PRIMARY_LIGHT
        ACCENT_POSITIVE, ACCENT_NEGATIVE = "1B7D46", "C0392B"
        NEUTRAL_900, NEUTRAL_600, NEUTRAL_200 = "37352F", "8C8A84", "E9E9E8"
        NEUTRAL_100, NEUTRAL_0, HEADER_TEXT = "F7F7F5", "FFFFFF", "FFFFFF"
        CHART_COLORS = [PRIMARY, ACCENT_POSITIVE, ACCENT_NEGATIVE, NEUTRAL_600]
        FORMATS = {"integer": "#,##0", "decimal_1": "#,##0.0",
                   "decimal_2": "#,##0.00", "percentage": "0.0%"}

        @staticmethod
        def _font(size, bold=False, color=None):
            return Font(name=base.FONT_NAME, size=size, bold=bold,
                        color=color or base.NEUTRAL_900)

        @staticmethod
        def _fill(ws, r, c1, c2, color, font, border=None):
            for col in range(c1, c2 + 1):
                cell = ws.cell(row=r, column=col)
                cell.fill = PatternFill("solid", fgColor=color)
                cell.font = font
                if border is not None:
                    cell.border = border
            ws.row_dimensions[r].height = 22

        font_title = staticmethod(lambda: base._font(16, True, base.PRIMARY))
        font_header = staticmethod(lambda: base._font(11, True, base.HEADER_TEXT))
        font_subheader = staticmethod(lambda: base._font(11, True, base.PRIMARY))
        font_body = staticmethod(lambda: base._font(11))
        font_caption = staticmethod(lambda: base._font(9, False, base.NEUTRAL_600))

        @staticmethod
        def setup_sheet(ws, title=None, last_col=None):
            ws.sheet_view.showGridLines = False
            ws.column_dimensions["A"].width = 3
            ws.row_dimensions[1].height = 15
            ws.row_dimensions[2].height = 32
            ws.row_dimensions[3].height = 8
            if title and last_col:
                ws.merge_cells(start_row=2, start_column=2, end_row=2,
                               end_column=last_col)
                c = ws.cell(row=2, column=2, value=title)
                c.font = base.font_title()
                c.alignment = Alignment(horizontal="left", vertical="center")

        @staticmethod
        def style_header_row(ws, row_num, col_start, col_end):
            for col in range(col_start, col_end + 1):
                c = ws.cell(row=row_num, column=col)
                c.fill = PatternFill("solid", fgColor=base.PRIMARY)
                c.font = base.font_header()
                c.alignment = Alignment(horizontal="center", vertical="center",
                                        wrap_text=True)
                c.border = Border(bottom=Side(style="thin", color=base.NEUTRAL_200))
            ws.row_dimensions[row_num].height = 28

        @classmethod
        def style_data_row(cls, ws, r, c1, c2, i):
            cls._fill(ws, r, c1, c2, base.NEUTRAL_0 if i % 2 == 0 else base.NEUTRAL_100,
                      base.font_body())

        @classmethod
        def style_total_row(cls, ws, r, c1, c2):
            border = Border(top=Side(style="medium", color=base.NEUTRAL_200))
            cls._fill(ws, r, c1, c2, base.SECONDARY, base.font_subheader(), border)

        @staticmethod
        def align_text():
            return Alignment(horizontal="left", vertical="center", wrap_text=True)

        @staticmethod
        def setup_chart_titles(chart, title=None, y_title=None, x_title=None, **kw):
            chart.title, chart.y_axis.title, chart.x_axis.title = title, y_title, x_title


BLUE = "0000FF"                  # исходные данные (конвенция финансовой модели)
FMT = {"i": base.FORMATS["integer"], "d1": base.FORMATS["decimal_1"],
       "d2": base.FORMATS["decimal_2"], "d3": "#,##0.000", "d4": "#,##0.0000",
       "pct": base.FORMATS["percentage"]}
NO_NUM = "№\nп/п"
REF = {}                         # ключ -> абсолютный адрес ячейки


def A(key):
    return REF[key]


def L(col):
    return get_column_letter(col)


def reg(key, ws, col, row):
    REF[key] = "'%s'!$%s$%d" % (ws.title, L(col), row)


class Sheet:
    """Лист с таблицей: заголовок в строке 4, данные с 5-й."""

    def __init__(self, wb, name, title, headers, first=False, ncols=None):
        self.ws = wb.active if first else wb.create_sheet()
        self.ws.title = name
        self.n = ncols or len(headers)
        self.last = 1 + self.n
        base.setup_sheet(self.ws, title=title, last_col=self.last)
        self.r, self.idx, self.no, self.hdrs = 5, 0, 0, []
        self.mrows = {}                # объединенные строки текста: row -> (c1, c2, h)
        self.header(headers, 4)
        self.ws.freeze_panes = "D5"

    def header(self, headers, row):
        for i, h in enumerate(headers):
            self.ws.cell(row=row, column=2 + i, value=h)
        base.style_header_row(self.ws, row, 2, 1 + len(headers))
        self.hdrs.append(row)
        self.r = row + 1

    def section(self, text):
        for col in range(2, self.last + 1):
            c = self.ws.cell(row=self.r, column=col)
            c.fill, c.font = PatternFill("solid", fgColor=base.SECONDARY), \
                base.font_subheader()
            c.alignment = Alignment(horizontal="left", vertical="center")
        self.ws.merge_cells(start_row=self.r, start_column=2, end_row=self.r,
                            end_column=self.last)
        self.ws.cell(row=self.r, column=2).value = text
        self.mrows[self.r] = (2, self.last, 24)
        self.r += 1

    def put(self, values, kinds, fmts=None, total=False, merge=None):
        """Записать строку. kinds: i — исходное данное, n — число/формула,
        t — текст, c — по центру, "" — пусто."""
        r = self.r
        kinds = list(kinds)                     # список допускает пустые ячейки
        assert len(values) == len(kinds) <= self.n, (values, kinds)
        for i, (v, k) in enumerate(zip(values, kinds)):
            if k == "":
                continue
            cell = self.ws.cell(row=r, column=2 + i, value=v)
            if k in "in" and fmts and fmts[i]:
                cell.number_format = fmts[i]
        if total:
            base.style_total_row(self.ws, r, 2, self.last)
        else:
            base.style_data_row(self.ws, r, 2, self.last, self.idx)
        center = Alignment(horizontal="center", vertical="center", wrap_text=True)
        right = Alignment(horizontal="right", vertical="center")
        for i, k in enumerate(kinds):
            if k == "":
                continue
            cell = self.ws.cell(row=r, column=2 + i)
            if k == "t":
                cell.alignment = base.align_text()
            elif k == "c" and not (isinstance(values[i], str)
                                   and values[i].startswith("=")):
                cell.alignment = center       # текст формулы переносить не нужно
            else:
                cell.alignment = right
            if not total:
                cell.font = (Font(name=base.FONT_NAME, size=11, color=BLUE)
                             if k == "i" else base.font_body())
        if merge:
            self.ws.merge_cells(start_row=r, start_column=merge[0],
                                end_row=r, end_column=merge[1])
            if kinds[merge[0] - 2] == "t":
                self.mrows[r] = (merge[0], merge[1], 22)
        self.r += 1
        self.idx += 1
        return r

    def note(self, text):
        c = self.ws.cell(row=self.r, column=2, value=text)
        c.font = base.font_caption()
        c.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
        self.ws.merge_cells(start_row=self.r, start_column=2, end_row=self.r,
                            end_column=self.last)
        self.mrows[self.r] = (2, self.last, 30)
        self.r += 1

    def finish(self, widths):
        """Ширины колонок и высота строк (против обрезания текста)."""
        if hasattr(base, "auto_fit_columns"):
            try:
                base.auto_fit_columns(self.ws, min_width=6, max_width=46,
                                      header_row=4, data_start_row=5)
            except AttributeError:
                pass                           # объединенные ячейки в строках данных
        for col, w in widths.items():
            self.ws.column_dimensions[L(col)].width = w
        if hasattr(base, "auto_fit_row_heights"):
            base.auto_fit_row_heights(self.ws, header_row=4, data_start_row=5)
        # запас 15 % к высоте строк с переносимым текстом (шрифт шире оценки)
        for row in range(5, self.ws.max_row + 1):
            lines = 1
            for col in range(2, self.last + 1):
                cell = self.ws.cell(row=row, column=col)
                v = cell.value
                if not isinstance(v, str) or v.startswith("=") or row in self.mrows:
                    continue
                if cell.alignment is not None and cell.alignment.wrap_text:
                    w = self.ws.column_dimensions[L(col)].width or 11
                    lines = max(lines, -(-len(v) // max(1, int(w * 0.82))))
            need = 22 + (lines - 1) * 16
            cur = self.ws.row_dimensions[row].height or 22
            if need > cur:
                self.ws.row_dimensions[row].height = need
        for row, (c1, c2, minh) in self.mrows.items():
            # высота объединенной строки — по суммарной ширине ее столбцов
            v = self.ws.cell(row=row, column=c1).value
            if isinstance(v, str):
                width = sum(self.ws.column_dimensions[L(c)].width or 11
                            for c in range(c1, c2 + 1))
                lines = max(1, -(-len(v) // max(1, int(width * 0.95))))
                self.ws.row_dimensions[row].height = max(minh, 22 + (lines - 1) * 16)
        for row in self.hdrs:                  # строки-заголовки блоков
            lines = 1
            for col in range(2, self.last + 1):
                v = self.ws.cell(row=row, column=col).value
                if isinstance(v, str):
                    w = self.ws.column_dimensions[L(col)].width or 11
                    lines = max(lines, sum(
                        -(-len(part) // max(1, int(w))) for part in v.split("\n")))
            self.ws.row_dimensions[row].height = max(28, 15 * lines + 12)
        # печать: альбомная ориентация, лист по ширине страницы
        self.ws.page_setup.orientation = "landscape"
        self.ws.page_setup.paperSize = self.ws.PAPERSIZE_A4
        self.ws.sheet_properties.pageSetUpPr.fitToPage = True
        self.ws.page_setup.fitToWidth = 1
        self.ws.page_setup.fitToHeight = 0
        self.ws.print_options.horizontalCentered = True
        self.ws.page_margins.left = self.ws.page_margins.right = 0.4
        self.ws.page_margins.top = self.ws.page_margins.bottom = 0.5


def payback(col, c0, c1):
    """Срок окупаемости по накопленному ЧДД (интерполяция между годами)."""
    rng = "%s%d:%s%d" % (col, c0, col, c1)
    k = "SUMPRODUCT(--(%s<0))" % rng
    return ('=IF({c}{c1}<0,"не окупается",{k}-1-INDEX({rng},{k})/'
            '(INDEX({rng},{k}+1)-INDEX({rng},{k})))').format(c=col, c1=c1, k=k, rng=rng)


def _style_lines(chart):
    base.apply_chart_colors(chart)
    many = len(chart.series) > len(base.CHART_COLORS)
    for i, s in enumerate(chart.series):
        j = i % len(base.CHART_COLORS)
        color = base.CHART_COLORS[j]
        # свыше пяти серий цвета повторяются, но линия становится штриховой
        dash = "dash" if many and i >= len(base.CHART_COLORS) else "solid"
        s.graphicalProperties.line = LineProperties(solidFill=color, w=22000,
                                                    prstDash=dash)
        s.graphicalProperties.solidFill = color
        s.marker = Marker(symbol="circle", size=5)
        s.smooth = False


def line_chart_cols(ws, title, y_title, x_title, first_col, last_col, hdr, last,
                    cats_col, anchor):
    """Линейная диаграмма: серии — в столбцах, категории — в одном столбце."""
    ch = LineChart()
    base.setup_chart_titles(ch, title=title, y_title=y_title, x_title=x_title)
    ch.add_data(Reference(ws, min_col=first_col, max_col=last_col, min_row=hdr,
                          max_row=last), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=cats_col, min_row=hdr + 1, max_row=last))
    _style_lines(ch)
    ch.x_axis.delete = ch.y_axis.delete = False
    ch.width, ch.height = 18, 9
    ws.add_chart(ch, anchor)


def line_chart_rows(ws, title, y_title, x_title, first_col, last_col, hdr, last,
                    anchor):
    """Линейная диаграмма: серии — в строках (первый столбец — названия),
    категории — в строке заголовка."""
    ch = LineChart()
    base.setup_chart_titles(ch, title=title, y_title=y_title, x_title=x_title)
    ch.add_data(Reference(ws, min_col=first_col, max_col=last_col, min_row=hdr + 1,
                          max_row=last), titles_from_data=True, from_rows=True)
    ch.set_categories(Reference(ws, min_col=first_col + 1, max_col=last_col,
                                min_row=hdr))
    _style_lines(ch)
    ch.x_axis.delete = ch.y_axis.delete = False
    ch.width, ch.height = 18, 9
    ws.add_chart(ch, anchor)


wb = Workbook()

# ============================================================
# 1. ИСХОДНЫЕ ДАННЫЕ
# ============================================================
SD = Sheet(wb, "Исходные данные",
           "Исходные данные (таблицы 8.2, 8.3, 8.6, 8.9, 8.11, 8.13, 8.16 главы 8)",
           [NO_NUM, "Показатель", "Обозначение", "Ед. изм.", PRO, PROTO,
            "Источник, примечание"], first=True)


def sd(key, name, sym, unit, p, t=None, fmt=FMT["i"], note="", common=False):
    """Строка исходных данных: p — проект (столбец F), t — прототип (G).
    Для общих величин значение объединяет столбцы F:G."""
    SD.no += 1
    if common:
        r = SD.put([SD.no, name, sym, unit, p, None, note],
                   ["c", "t", "c", "c", "i" if not isinstance(p, str) else "n", "", "t"],
                   [None] * 4 + [fmt, None, None], merge=(6, 7))
        if key:
            reg(key, SD.ws, 6, r)
        return r
    kp = "" if p is None else ("i" if not isinstance(p, str) else "n")
    kt = "i" if not isinstance(t, str) else "n"
    r = SD.put([SD.no, name, sym, unit, p, t, note],
               ["c", "t", "c", "c", kp, kt, "t"],
               [None] * 4 + [fmt or None, fmt or None, None])
    if key and p is not None:
        reg(key + "_p", SD.ws, 6, r)
    if key:
        reg(key + "_t", SD.ws, 7, r)
    return r


pp, tp = P["params"], T["params"]
SD.section("Вертолет")
sd("m_vzl", "Взлетная масса вертолета", "m_взл", "кг", pp["m_vzl"], tp["m_vzl"],
   FMT["d1"], "Пз-6 (II приближение) / максимальная взлетная масса")
sd("m_vzl_max", "Максимальная взлетная масса", "m_взл.max", "кг", pp["m_vzl_max"],
   tp["m_vzl_max"])
sd("m_pust", "Масса пустого вертолета", "m_пуст", "кг", pp["m_pust"], tp["m_pust"],
   FMT["d1"], "Весовая сводка Пз-6 / серийного Ка-226Т")
sd("V_cr", "Крейсерская скорость", "V_кр", "км/ч", pp["V_cr"], tp["V_cr"], FMT["d1"])
sd("Q", "Часовой расход топлива", "Q", "кг/ч", pp["Q"], tp["Q"], FMT["d1"])
sd("m_sl", "Масса служебного снаряжения", "m_сл", "кг", pp["m_sl"], tp["m_sl"])
sd("n_pers", "Число операторов НПУ (членов экипажа)", "n_эк", "чел.", pp["n_pers"],
   tp["n_pers"])
r_usd = sd("C_dv_usd", "Цена двигателя", "Ц_дв", "долл.", pp["C_dv_usd"],
           tp["C_dv_usd"], FMT["i"], "ВК-650В — цена на 2027 г.")
r_rate = sd("USD", "Курс доллара", "—", "руб./долл.", NZ["USD"], fmt=FMT["d1"],
            common=True)
sd("C_dv_mln", "Цена двигателя", "Ц_дв", "млн руб",
   f"=F{r_usd}*F{r_rate}/1000000", f"=G{r_usd}*F{r_rate}/1000000", FMT["d2"])
sd("n_dv", "Число двигателей", "n_дв", "шт.", NZ["n_dv"], common=True)
sd("m_cel", "Масса целевого оборудования (САИСЦ)", "m_ц", "кг", NZ["m_cel"],
   common=True, note="Вариант 4 таблицы 8.1")
for key, name, m in (("m_excl_nv", "Масса несущих винтов с автоматом перекоса", 418.76),
                     ("m_excl_tr", "Масса трансмиссии", 319.716),
                     ("m_excl_su", "Масса силовой установки", 262.5)):
    sd(key, name + " серийного Ка-226Т", "—", "кг", None, m, FMT["d3"],
       "Лист «Весовой расчет»: не входит в массу планера с системами")

SD.section("Создание опытных образцов (нормативы)")
sd("r_pkr", "Стоимость 1 чел.-ч при проектно-конструкторских работах", "r_пкр",
   "руб./ч", NZ["r_pkr"], common=True)
sd("S_pkr", "Удельный вес оплаты труда в затратах на ПКР", "S_пкр", "%",
   NZ["S_pkr"], common=True)
sd("r_op", "Стоимость 1 чел.-ч при изготовлении опытных образцов", "r_оп",
   "руб./ч", NZ["r_op"], common=True)
sd("S_op", "Удельный вес оплаты труда в опытном производстве", "S_оп", "%",
   NZ["S_op"], common=True)
sd("r_isp", "Стоимость 1 чел.-ч при проведении испытаний", "r_исп", "руб./ч",
   NZ["r_isp"], common=True)
sd("S_isp", "Удельный вес оплаты труда в затратах на испытания", "S_исп", "%",
   NZ["S_isp"], common=True)
sd("t_dov", "Коэффициент доводки конструкции", "t_дов", "—", NZ["t_dov"],
   fmt=FMT["d2"], common=True)
sd("K_pr", "Доля прибыли от полной себестоимости разработки", "K_пр", "—",
   NZ["K_pr"], fmt=FMT["d2"], common=True)
sd("gamma_f", "Доля трудоемкости фюзеляжа в трудоемкости ПКР", "γ_ф.пкр", "%", 20.0,
   common=True, note="Для проверочного расчета трудоемкости ПКР")

SD.section("Серийное производство (нормативы)")
sd("r_pl", "Стоимость 1 чел.-ч при серийном производстве", "r_пл", "руб./ч",
   NZ["r_pl"], common=True)
sd("S_pl", "Удельный вес оплаты труда", "S_пл", "%", NZ["S_pl"], common=True)
sd("k_lop", "Доля трудоемкости и стоимости лопастей", "k_лоп", "—", NZ["k_lop"],
   fmt=FMT["d2"], common=True)
sd("k_pgi1", "Доля стоимости ПКИ первой группы от стоимости планера", "k_ПГИ1",
   "—", NZ["k_pgi1"], fmt=FMT["d2"], common=True)
sd("k_pgi2", "Множитель для ПКИ второй группы", "k_ПГИ2", "—", NZ["k_pgi2"],
   fmt=FMT["d2"], common=True)
sd("N_pgi2", "Серийность, к которой отнесена цена ПКИ второй группы", "—", "шт.",
   NZ["N_pgi2"], common=True)
sd("R_ren", "Коэффициент рентабельности", "R", "—", NZ["R_ren"], fmt=FMT["d2"],
   common=True)
sd("N_base", "Серийность для расчетов эксплуатации", "N", "шт.", NZ["N_base"],
   common=True, note="Должна присутствовать в ряду серийности листа «Серия»")

SD.section("Эксплуатация (нормативы)")
sd("T_am", "Амортизационный срок службы", "T_ам", "ч", NZ["T_am"], common=True)
sd("C_gsm", "Удельная стоимость ГСМ", "Ц_гсм", "руб./кг", NZ["C_gsm"], common=True)
sd("C_pers", "Часовая заработная плата одного оператора (члена экипажа)", "С_эк",
   "руб./ч", NZ["C_pers"], common=True)
sd("K_sn", "Коэффициент начислений на оплату труда", "K_сн", "—", NZ["K_sn"],
   fmt=FMT["d2"], common=True)
sd("r_to", "Стоимость 1 чел.-ч при техническом обслуживании", "r_то",
   "руб./чел.-ч", NZ["r_to"], common=True)
sd("k_AE", "Доля аэропортовых расходов", "k_АЭ", "—", NZ["k_AE"], fmt=FMT["d2"],
   common=True)
sd("k_PR", "Доля прочих расходов", "k_ПР", "—", NZ["k_PR"], fmt=FMT["d2"],
   common=True)
sd("P_profit", "Норма прибыли авиаотряда", "П", "—", NZ["P_profit"], fmt=FMT["d2"],
   common=True)
sd("kr_factor", "Затраты на капитальные ремонты к амортизации", "—", "—", 2.0,
   fmt=FMT["d2"], common=True,
   note="КР = 2 × А; 1,5 — снижение затрат на КР на 25 %")

SD.section("Лизинг")
sd("i_lease", "Годовая процентная ставка по кредитам и комиссионному вознаграждению",
   "i", "—", NZ["i_lease"], fmt=FMT["d2"], common=True)
r_mkv = sd("m_kv", "Количество платежей за год (по числу кварталов)", "m_кв", "шт.",
           NZ["m_kv"], common=True)
r_tliz = sd("T_liz", "Период лизинга", "T_лиз", "лет", NZ["T_liz"], common=True)
r_tnal = sd("T_nal", "Планируемый налет часов вертолета", "T_нал", "ч/год",
            NZ["T_nal"], common=True)
sd("N_kv", "Число платежей за период лизинга", "N_кв", "шт.",
   f"=F{r_mkv}*F{r_tliz}", fmt=FMT["i"], common=True, note="T_лиз × m_кв — (8.44)")
sd("T_kv", "Налет часов за квартал", "—", "ч", f"=F{r_tnal}/F{r_mkv}",
   fmt=FMT["i"], common=True, note="T_нал / m_кв")

SD.section("Патрулирование (типовая операция — вариант 4)")
sd("H_pat", "Высота патрулирования", "H", "м", NZ["H_pat"], common=True)
sd("B_pol", "Ширина полосы наблюдения САИСЦ", "h", "км", NZ["B_pol"], fmt=FMT["d3"],
   common=True, note="Широкоугольный режим, угол поля зрения 30,2°")
sd("G_t", "Запас топлива при полной заправке (770 л)", "G_т", "кг", NZ["G_t"],
   fmt=FMT["i"], common=True)
sd("V_fp", "Скорость патрулирования (экономическая)", "V_фп", "км/ч", NZ["V_fp"],
   common=True)
sd("K_er", "Отношение расходов топлива на экономической и крейсерской скоростях",
   "Q_эр/Q_р", "—", NZ["K_er"], fmt=FMT["d2"], common=True,
   note="Лист «Характерные скорости» расчетного файла")
sd("Vy_p", "Скорость подъема", "V_yп", "м/с", NZ["Vy_p"], fmt=FMT["d1"], common=True)
sd("Vy_s", "Скорость снижения", "V_yс", "м/с", NZ["Vy_s"], fmt=FMT["d1"], common=True)
sd("t_z", "Время работы двигателя на земле", "t_з", "ч", NZ["t_z"], fmt=FMT["d2"],
   common=True)
sd("t_v", "Время контрольного висения", "t_в", "ч", NZ["t_v"], fmt=FMT["d2"],
   common=True)

SD.section("Инвестиции")
sd("K_vert", "Число купленных вертолетов", "К_верт", "шт.", NZ["K_vert"], common=True)
sd("K_ld", "Число летных дней в году", "К_дн/г", "дн.", NZ["K_ld"], common=True)
r_th = sd("T_hor", "Горизонт расчета", "T", "лет", T_HOR, common=True)
r_ed = sd("E_disc", "Норма дисконта", "E", "—", NZ["E_disc"], fmt=FMT["d2"],
          common=True)
sd("Tch_base", "Интенсивность эксплуатации (базовая)", "Т_ч/д", "ч/д",
   NZ["Tch_d_base"], common=True)
sd("ANN", "Коэффициент приведения годовой прибыли за T лет (аннуитет)", "—", "—",
   f"=(1-(1+F{r_ed})^(-F{r_th}))/F{r_ed}", fmt=FMT["d4"], common=True,
   note="(1 − (1 + E)^(−T)) / E")
SD.note("Синим цветом выделены исходные данные, черным — расчетные формулы. "
        "Нормативы — расчетный файл «Выбор параметров транспортных операций "
        "вертолета Ка-226Т».")

# ============================================================
# 2. СЛОЖНОСТЬ КОНСТРУКЦИИ
# ============================================================
KS = Sheet(wb, "Сложность",
           "Определение сложности конструкции проекта (таблица 8.4; формула 8.1)",
           [NO_NUM, "Наименование агрегатов", "Масса агрегатов, кг",
            "Доля массы агрегата", "Kсл агрегата",
            "Относительная сложность агрегата"])
ks_fmt = [None, None, FMT["d1"], FMT["d4"], FMT["d2"], FMT["d4"]]
ks_first = KS.r
for i, m in enumerate(P["masses"], 1):
    KS.put([i, m["name"], m["m"], f"=D{KS.r}/{A('m_pust_p')}",
            m["Ksl"], f"=E{KS.r}*F{KS.r}"], "ctniin", ks_fmt)
ks_last = KS.r - 1
ks_tot = KS.put(["", "Пустой вертолет", f"=SUM(D{ks_first}:D{ks_last})",
                 f"=SUM(E{ks_first}:E{ks_last})", "—",
                 f"=SUM(G{ks_first}:G{ks_last})"], ["", "t", "n", "n", "c", "n"],
                ks_fmt, total=True)
reg("Ksl_p", KS.ws, 7, ks_tot)
ks_t = KS.put(["", "Пустой вертолет (прототип)",
               f"={A('m_pust_t')}", f"=D{KS.r}/D{KS.r}", "—", 1.0],
              ["", "t", "n", "n", "c", "i"], ks_fmt)
reg("Ksl_t", KS.ws, 7, ks_t)
KS.note("Доля массы — отношение массы агрегата к массе пустого вертолета; "
        "относительная сложность — доля массы, умноженная на Kсл агрегата. "
        "Рулевой винт у вертолета соосной схемы отсутствует.")

# ============================================================
# 3. СОЗДАНИЕ ОПЫТНЫХ ОБРАЗЦОВ
# ============================================================
DEV = Sheet(wb, "Разработка", "Затраты на создание опытных образцов (таблица 8.5)",
            [NO_NUM, "Параметр", PRO, PROTO, "Расчетная зависимость"])
DROW = {}


def x(key, col="D"):
    return "%s$%d" % (col, DROW[key])


def dv(key, name, unit, fp, ft, fmt, dep, total=False):
    DEV.no += 1
    r = DEV.put([DEV.no, name + (", " + unit if unit else ""), fp, ft, dep],
                "ctnnt", [None, None, fmt, fmt, None], total=total)
    DROW[key] = r
    reg("dev_%s_p" % key, DEV.ws, 4, r)
    reg("dev_%s_t" % key, DEV.ws, 5, r)


def both(f):
    return f("D"), f("E")


m_ = {"D": A("m_pust_p"), "E": A("m_pust_t")}
dv("Ksl_ver", "Коэффициент сложности конструкции", "", f"={A('Ksl_p')}",
   f"={A('Ksl_t')}", FMT["d3"], "Таблица 8.4")
dv("t_ud_pkr", "Удельные затраты труда на ПКР", "(чел.-ч)/кг",
   *both(lambda c: f"=696*{m_[c]}^(-0.277)"), FMT["d1"], "696 × m_пуст^(−0,277) — (8.2)")
dv("T_pkr", "Трудоемкость ПКР", "чел.-ч",
   *both(lambda c: f"={x('t_ud_pkr', c)}*{m_[c]}*{x('Ksl_ver', c)}^0.23"), FMT["i"],
   "t_уд.пкр × m_пуст × Kсл.вер^0,23 — (8.3)")
dv("t_f_pkr", "Трудоемкость проектирования фюзеляжа", "чел.-ч",
   *both(lambda c: f"=41.5*{m_[c]}^0.69*{x('Ksl_ver', c)}^0.23"), FMT["i"],
   "41,5 × m_пуст^0,69 × Kсл.вер^0,23 — (8.4)")
dv("T_pkr_check", "Трудоемкость ПКР (проверочный расчет)", "чел.-ч",
   *both(lambda c: f"={x('t_f_pkr', c)}/{A('gamma_f')}*100"), FMT["i"],
   "t_ф.пкр / γ_ф.пкр × 100 — (8.5)")
dv("C_pkr", "Стоимость проектно-конструкторских работ", "млн руб",
   *both(lambda c: f"={x('T_pkr', c)}*{A('r_pkr')}*100/{A('S_pkr')}/1000000"),
   FMT["d1"], "T_пкр × r_пкр × 100 / S_пкр — (8.6)")
dv("t_ud_op", "Удельные затраты труда на изготовление опытных образцов",
   "(чел.-ч)/кг", *both(lambda c: f"=5350*{m_[c]}^(-0.36)"), FMT["d1"],
   "5350 × m_пуст^(−0,36) — (8.7)")
dv("T_op", "Трудоемкость изготовления опытных образцов", "чел.-ч",
   *both(lambda c: f"={x('t_ud_op', c)}*{m_[c]}*{x('Ksl_ver', c)}^0.23"), FMT["i"],
   "t_уд.оп × m_пуст × Kсл.вер^0,23 — (8.8)")
dv("C_op", "Стоимость изготовления опытных образцов", "млн руб",
   *both(lambda c: f"={x('T_op', c)}*{A('r_op')}*100/{A('S_op')}/1000000"),
   FMT["d1"], "T_оп × r_оп × 100 / S_оп — (8.9)")
dv("t_ud_isp", "Удельные затраты труда на проведение испытаний", "(чел.-ч)/кг",
   *both(lambda c: f"=7475*{m_[c]}^(-0.422)"), FMT["d1"], "7475 × m_пуст^(−0,422) — (8.10)")
dv("T_isp", "Трудоемкость испытаний", "чел.-ч",
   *both(lambda c: f"={x('t_ud_isp', c)}*{m_[c]}*{x('Ksl_ver', c)}^0.23"), FMT["i"],
   "t_уд.исп × m_пуст × Kсл.вер^0,23 — (8.11)")
dv("C_isp", "Стоимость испытаний", "млн руб",
   *both(lambda c: f"={x('T_isp', c)}*{A('r_isp')}*100/{A('S_isp')}/1000000"),
   FMT["d1"], "T_исп × r_исп × 100 / S_исп — (8.12)")
dv("T_sert", "Трудоемкость работ по сертификации", "чел.-ч",
   *both(lambda c: f"=0.3*{x('T_isp', c)}"), FMT["i"], "0,3 × T_исп — (8.13)")
dv("C_sert", "Стоимость работ по сертификации", "млн руб",
   *both(lambda c: f"=0.3*{x('C_isp', c)}"), FMT["d1"], "0,3 × C_исп — (8.14)")
dv("T_dov", "Трудоемкость доводки конструкции", "чел.-ч",
   *both(lambda c: f"={A('t_dov')}*({x('T_pkr', c)}+{x('T_op', c)}+{x('T_isp', c)})"),
   FMT["i"], "t_дов × (T_пкр + T_оп + T_исп) — (8.15)")
dv("C_dov", "Стоимость доводки конструкции", "млн руб",
   *both(lambda c: f"={A('t_dov')}*({x('C_pkr', c)}+{x('C_op', c)}+{x('C_isp', c)})"),
   FMT["d1"], "t_дов × (C_пкр + C_оп + C_исп) — (8.16)")
dv("T_razr", "Трудоемкость разработки", "чел.-ч",
   *both(lambda c: f"={x('T_pkr', c)}+{x('T_op', c)}+{x('T_isp', c)}"
        f"+{x('T_dov', c)}+{x('T_sert', c)}"), FMT["i"],
   "T_пкр + T_оп + T_исп + T_дов + T_серт — (8.17)")
dv("C_razr", "Себестоимость разработки", "млн руб",
   *both(lambda c: f"={x('C_pkr', c)}+{x('C_op', c)}+{x('C_isp', c)}"
        f"+{x('C_dov', c)}+{x('C_sert', c)}"), FMT["d1"],
   "C_пкр + C_оп + C_исп + C_дов + C_серт — (8.18)")
dv("T_nir", "Трудоемкость предпроектных НИОКР", "чел.-ч",
   *both(lambda c: f"=0.16*{x('T_razr', c)}"), FMT["i"], "0,16 × T_разр — (8.19)")
dv("C_nir", "Стоимость предпроектных НИОКР", "млн руб",
   *both(lambda c: f"=0.16*{x('C_razr', c)}"), FMT["d1"], "0,16 × C_разр — (8.20)")
dv("T_poln", "Полная трудоемкость разработки", "чел.-ч",
   *both(lambda c: f"={x('T_razr', c)}+{x('T_nir', c)}"), FMT["i"],
   "T_разр + T_нир — (8.21)")
dv("C_poln", "Полная себестоимость разработки", "млн руб",
   *both(lambda c: f"={x('C_razr', c)}+{x('C_nir', c)}"), FMT["d1"],
   "C_разр + C_нир — (8.22)")
dv("Pr", "Прибыль разрабатывающей организации", "млн руб",
   *both(lambda c: f"={A('K_pr')}*{x('C_poln', c)}"), FMT["d1"], "K_пр × C_полн — (8.23)")
dv("C_razr_price", "Цена разработки", "млн руб",
   *both(lambda c: f"={x('C_poln', c)}+{x('Pr', c)}"), FMT["d1"],
   "C_полн + П_р — (8.24)", total=True)

# ============================================================
# 4. СЕРИЙНОЕ ПРОИЗВОДСТВО
# ============================================================
SER = Sheet(wb, "Серия",
            "Затраты на серийное производство вертолета (таблицы 8.7, 8.8; рисунок 8.1)",
            [NO_NUM, "Параметр", "Ед. изм."] + [""] * len(N_LIST),
            ncols=3 + len(N_LIST))
N0 = 5                                      # столбец первой серийности
NC = [L(N0 + j) for j in range(len(N_LIST))]  # столбцы серийности
N_FM = [FMT["i"]] * len(N_LIST)
ser_rows = {}
for s, O in SIDES:
    SER.section(PRO if s == "p" else PROTO)
    SER.no = 1
    if s == "p":
        # не входят в планер: винты с автоматом перекоса, трансмиссия, силовая
        # установка (строки 1–3 и 5 листа «Сложность»)
        ex = [ks_first, ks_first + 1, ks_first + 2, ks_first + 4]
        f_mpl = "=" + A("m_pust_p") + "".join("-'Сложность'!$D$%d" % e for e in ex)
    else:
        f_mpl = (f"={A('m_pust_t')}-({A('m_excl_nv_t')}+{A('m_excl_tr_t')}"
                 f"+{A('m_excl_su_t')})")
    rm = SER.put([1, "Масса планера вертолета с системами", "кг", f_mpl], "ctnn",
                 [None, None, FMT["d1"], FMT["d1"]])
    reg("m_pl_" + s, SER.ws, N0, rm)
    mpl = "$E$%d" % rm
    if s == "p":
        rn = SER.put([2, "Размер серийного выпуска N", "шт."] + N_LIST,
                     "ctn" + "i" * len(N_LIST), [None, None, FMT["i"]] + N_FM)
        for j, c in enumerate(NC):             # шапка: серийность по столбцам
            SER.ws.cell(row=4, column=N0 + j, value='="N = "&%s$%d' % (c, rn))
    else:
        rn = SER.put([2, "Размер серийного выпуска N", "шт."]
                     + [f"=${c}${ser_rows['p']['N']}" for c in NC],
                     "ctn" + "n" * len(N_LIST), [None, None, FMT["i"]] + N_FM)
    ksl, rw = A("Ksl_" + s), {"N": rn}
    plan = [
        ("T_ud", "Удельная трудоемкость планера", "(чел.-ч)/кг", FMT["d1"],
         "=3327.58*{mpl}^(-0.44)*{c}${N}^(-0.31)"),
        ("T_pl", "Трудоемкость изготовления планера", "чел.-ч", FMT["i"],
         "={c}${T_ud}*{mpl}*{ksl}^0.17"),
        ("T_lop", "Трудоемкость изготовления лопастей", "чел.-ч", FMT["i"],
         "=%s*{c}${T_pl}" % A("k_lop")),
        ("C_pl", "Стоимость изготовления планера", "млн руб", FMT["d1"],
         "={c}${T_pl}*%s*100/%s/1000000" % (A("r_pl"), A("S_pl"))),
        ("C_lop", "Стоимость изготовления лопастей", "млн руб", FMT["d1"],
         "=%s*{c}${C_pl}" % A("k_lop")),
        ("C_pgi1", "Цена ПКИ первой группы", "млн руб", FMT["d1"],
         "=%s*{c}${C_pl}" % A("k_pgi1")),
        ("C_pgi2", "Цена ПКИ второй группы", "млн руб", FMT["d1"],
         "=%s*%s*(3327.58*{mpl}^(-0.44)*%s^(-0.31)*{mpl}*{ksl}^0.17*%s*100/%s)"
         "/1000000" % (A("k_pgi2"), A("k_pgi1"), A("N_pgi2"), A("r_pl"), A("S_pl"))),
        ("C_dv", "Цена двигателей (Ц_дв × n_дв)", "млн руб", FMT["d2"],
         "=%s*%s" % (A("C_dv_mln_" + s), A("n_dv"))),
        ("C_poln", "Полные затраты на производство", "млн руб", FMT["d1"],
         "={c}${C_pl}+{c}${C_lop}+{c}${C_pgi1}+{c}${C_pgi2}+{c}${C_dv}"),
        ("Cv", "Цена вертолета", "млн руб", FMT["d1"],
         "={c}${C_poln}*%s" % A("R_ren")),
    ]
    for i, (key, name, unit, fmt, pat) in enumerate(plan, 3):
        cells = [pat.format(mpl=mpl, ksl=ksl, c=c, **rw) for c in NC]
        r = SER.put([i, name, unit] + cells, "ctn" + "n" * len(N_LIST),
                    [None, None, fmt] + [fmt] * len(N_LIST), total=(key == "Cv"))
        rw[key] = r
        if key in ("Cv", "C_poln"):
            for j, n in enumerate(N_LIST):
                reg("ser_%s_%s_%d" % (key, s, n), SER.ws, N0 + j, r)
                if n == NZ["N_base"]:
                    reg("ser_%s_base_%s" % (key, s), SER.ws, N0 + j, r)
    ser_rows[s] = rw

SER.section("Цена вертолета в зависимости от серийности выпуска (данные рисунка 8.1)")
hdr = SER.r
SER.header(["Вариант"] + [f"=${c}${ser_rows['p']['N']}" for c in NC], hdr)
for s in ("p", "t"):
    SER.put([PRO if s == "p" else PROTO]
            + [f"=${c}${ser_rows[s]['Cv']}" for c in NC], "t" + "n" * len(N_LIST),
            [None] + [FMT["d1"]] * len(N_LIST))
line_chart_rows(SER.ws, "Зависимость цены вертолета от серийности выпуска",
                "Цена вертолета, млн руб", "Серийность выпуска N, шт.", 2, 1 + len(N_LIST),
                hdr, SER.r - 1, "B%d" % (SER.r + 1))
SER.note("Формулы (8.25)–(8.33): удельная трудоемкость планера зависит от массы "
         "планера и размера серии; цена ПКИ второй группы от серийности не зависит.")

# ============================================================
# 5. ЛЕТНЫЙ ЧАС
# ============================================================
HR = Sheet(wb, "Лётный час",
           "Себестоимость и цена летного часа (таблица 8.10; рисунок 8.2)",
           [NO_NUM, "Статья расходов", "Обозначение", PRO, PROTO, "Расчетная зависимость"])
HROW = {}


def both(f):
    """На этом листе проект — столбец E, прототип — столбец F."""
    return f("E"), f("F")


def h(key, col="E"):
    return "%s$%d" % (col, HROW[key])


def hr(key, name, sym, fp, ft, fmt, dep, total=False, out=None):
    HR.no += 1
    r = HR.put([HR.no, name, sym, fp, ft, dep], "ctcnnt",
               [None, None, None, fmt, fmt, None], total=total)
    HROW[key] = r
    reg("hr_%s_p" % (out or key), HR.ws, 5, r)
    reg("hr_%s_t" % (out or key), HR.ws, 6, r)


hr("Cv", "Цена вертолета при серийности N = %d" % NZ["N_base"], "Ц_в",
   f"={A('ser_Cv_base_p')}", f"={A('ser_Cv_base_t')}", FMT["d1"], "Лист «Серия»")
hr("A", "Амортизация вертолета", "А_ла",
   *both(lambda c: f"={h('Cv', c)}*1000000/{A('T_am')}"), FMT["i"],
   "Ц_в / T_ам — (8.34)", out="A_la")
hr("KR", "Расходы на капитальные ремонты", "КР_ла",
   *both(lambda c: f"={A('kr_factor')}*{h('A', c)}"), FMT["i"], "КР = 2 × А_ла — (8.35)",
   out="KR_la")
hr("GSM", "Расходы на горючее и смазочные материалы", "ГСМ",
   f"={A('C_gsm')}*{A('Q_p')}", f"={A('C_gsm')}*{A('Q_t')}", FMT["i"],
   "Ц_гсм × Q — (8.36)")
hr("Z_lps", "Оплата труда персонала управления полетом", "З_лпс",
   f"={A('C_pers')}*{A('n_pers_p')}", f"={A('C_pers')}*{A('n_pers_t')}", FMT["i"],
   "С_эк × n_эк — (8.37)")
hr("Z_ns", "Оплата труда наземного состава", "З_нс",
   *both(lambda c: f"=0.5*{h('Z_lps', c)}"), FMT["i"], "0,5 × З_лпс — (8.38)")
hr("NZ", "Начисления на оплату труда", "НЗ",
   *both(lambda c: f"={A('K_sn')}*({h('Z_lps', c)}+{h('Z_ns', c)})"), FMT["i"],
   "K_сн × (З_лпс + З_нс) — (8.39)")
hr("T_TO", "Трудоемкость технического обслуживания на 1 ч налета", "T_ТО",
   f"=0.85*{A('m_pust_p')}^0.42", f"=0.85*{A('m_pust_t')}^0.42", FMT["d2"],
   "0,85 × m_пуст^0,42 — (8.40)")
hr("TO", "Расходы на техническое обслуживание", "ТО",
   *both(lambda c: f"={h('T_TO', c)}*{A('r_to')}"), FMT["i"], "T_ТО × r_то — (8.41)")
hr("sum", "Итого без аэропортовых и прочих расходов", "—",
   *both(lambda c: "=" + "+".join("%s%d" % (c, HROW[k]) for k in
                                  ("A", "KR", "GSM", "Z_lps", "Z_ns", "NZ", "TO"))),
   FMT["i"], "А + КР + ГСМ + З_лпс + З_нс + НЗ + ТО", total=True)
hr("Slch", "Себестоимость летного часа", "С_лч",
   *both(lambda c: f"={h('sum', c)}/(1-{A('k_AE')}-{A('k_PR')})"), FMT["i"],
   "Сумма статей / (1 − k_АЭ − k_ПР) — (8.42)")
hr("AE", "Аэропортовые расходы", "АЭ", *both(lambda c: f"={A('k_AE')}*{h('Slch', c)}"),
   FMT["i"], "k_АЭ × С_лч")
hr("PR", "Прочие расходы", "ПР", *both(lambda c: f"={A('k_PR')}*{h('Slch', c)}"),
   FMT["i"], "k_ПР × С_лч")
hr("profit", "Прибыль авиаотряда", "П",
   *both(lambda c: f"={A('P_profit')}*{h('Slch', c)}"), FMT["i"], "П × С_лч")
hr("Clch", "Цена летного часа", "Ц_л.ч",
   *both(lambda c: f"={h('Slch', c)}*(1+{A('P_profit')})"), FMT["i"],
   "С_лч × (1 + П) — (8.43)", total=True)
hr("wo_AKR", "Итого без амортизации и капитальных ремонтов", "—",
   *both(lambda c: "=" + "+".join("%s%d" % (c, HROW[k]) for k in
                                  ("GSM", "Z_lps", "Z_ns", "NZ", "TO"))), FMT["i"],
   "Для расчета лизинга и мероприятий (таблица 8.27)")

HR.section("Структура себестоимости летного часа (данные рисунка 8.2)")
hcsr = HR.r
HR.header([NO_NUM, "Статья расходов", "Обозначение", PRO, PROTO, "Доля, %"], hcsr)
HR.no = 0
for key, name, sym in (("A", "Амортизация", "А"), ("KR", "Капитальные ремонты", "КР"),
                       ("GSM", "ГСМ", "ГСМ"),
                       ("Z_lps", "Оплата труда персонала", "З_лпс"),
                       ("NZ", "Начисления на оплату труда", "НЗ"),
                       ("TO", "Техническое обслуживание", "ТО"),
                       ("AE", "Аэропортовые расходы", "АЭ"),
                       ("PR", "Прочие расходы", "ПР")):
    HR.no += 1
    HR.put([HR.no, name, sym, f"=E{HROW[key]}", f"=F{HROW[key]}",
            f"=E{HR.r}/E${HROW['Slch']}"], "ctcnnn",
           [None, None, None, FMT["i"], FMT["i"], FMT["d1"]])
bar = BarChart()
bar.type = "bar"
base.setup_chart_titles(bar, title="Структура себестоимости летного часа, руб/ч",
                        x_title="Затраты, руб/ч")
bar.add_data(Reference(HR.ws, min_col=5, max_col=6, min_row=hcsr, max_row=HR.r - 1),
             titles_from_data=True)
bar.set_categories(Reference(HR.ws, min_col=3, min_row=hcsr + 1, max_row=HR.r - 1))
base.apply_chart_colors(bar)
bar.x_axis.delete = bar.y_axis.delete = False
bar.width, bar.height = 18, 10
HR.ws.add_chart(bar, "B%d" % (HR.r + 1))

# ============================================================
# 6. ЛИЗИНГ
# ============================================================
N_KV = NZ["T_liz"] * NZ["m_kv"]
LS = Sheet(wb, "Лизинг", "Затраты, связанные с лизингом вертолета (таблица 8.12)",
           ["№\nплатежа", "Долг на начало\nквартала\n(проект), руб",
            "Платеж ПЛ_ф\n(проект), руб", "Платеж Л_ф\n(проект), руб/ч",
            "С_лч.лиз\n(проект), руб/ч", "Долг на начало\nквартала\n(прототип), руб",
            "Платеж ПЛ_ф\n(прототип), руб", "Платеж Л_ф\n(прототип), руб/ч",
            "С_лч.лиз\n(прототип), руб/ч"])
ls_first = LS.r


def ls_row(name, col_p, f_p, col_t, f_t, fmt):
    """Итоговая строка: название объединяет столбцы B:C, значение проекта —
    в столбце col_p, прототипа — в col_t."""
    vals, kinds, fmts = [name, None], ["t", ""], [None, None]
    for col in range(4, 11):
        hit = col in (col_p, col_t)
        vals.append(f_p if col == col_p else f_t if col == col_t else None)
        kinds.append("n" if hit else "")
        fmts.append(fmt if hit else None)
    return LS.put(vals, kinds, fmts, merge=(2, 3))


for k in range(1, N_KV + 1):
    vals = [k]
    for c0 in ("C", "G"):
        s = "p" if c0 == "C" else "t"
        cv = A("ser_Cv_base_" + s)
        c1, c2, c3 = L(column_index_from_string(c0) + 1), \
            L(column_index_from_string(c0) + 2), L(column_index_from_string(c0) + 3)
        # лизинговый платеж заменяет в себестоимости амортизацию (8.48)
        vals += [
            f"={cv}*1000000*(1-($B{LS.r}-1)/{A('N_kv')})",
            f"={cv}*1000000/{A('N_kv')}+{c0}{LS.r}*{A('i_lease')}/{A('m_kv')}",
            f"={c1}{LS.r}/{A('T_kv')}",
            f"=({c2}{LS.r}+{A('hr_KR_la_' + s)}+{A('hr_wo_AKR_' + s)})"
            f"/(1-{A('k_AE')}-{A('k_PR')})",
        ]
    LS.put(vals, "c" + "n" * 8, [FMT["i"]] * 9)
ls_last = LS.r - 1
r_sum = ls_row("Итого платежей за период лизинга, руб", 4,
               f"=SUM(D{ls_first}:D{ls_last})", 8, f"=SUM(H{ls_first}:H{ls_last})",
               FMT["i"])
reg("ls_PL_sum_p", LS.ws, 4, r_sum)
reg("ls_PL_sum_t", LS.ws, 8, r_sum)
r_mean = ls_row("Средняя себестоимость летного часа в лизинге, руб/ч", 6,
                f"=AVERAGE(F{ls_first}:F{ls_last})", 10,
                f"=AVERAGE(J{ls_first}:J{ls_last})", FMT["i"])
reg("ls_Slch_mean_p", LS.ws, 6, r_mean)
reg("ls_Slch_mean_t", LS.ws, 10, r_mean)
r = ls_row("Платеж за первый квартал, руб", 4, f"=D{ls_first}", 8, f"=H{ls_first}",
           FMT["i"])
reg("ls_PL_first_p", LS.ws, 4, r)
reg("ls_PL_first_t", LS.ws, 8, r)
r = ls_row("Платеж за последний квартал, руб", 4, f"=D{ls_last}", 8, f"=H{ls_last}",
           FMT["i"])
reg("ls_PL_last_p", LS.ws, 4, r)
reg("ls_PL_last_t", LS.ws, 8, r)
ls_row("С_лч.лиз к себестоимости летного часа собственного вертолета, раз", 6,
       f"=F{r_mean}/{A('hr_Slch_p')}", 10, f"=J{r_mean}/{A('hr_Slch_t')}", FMT["d2"])
LS.note("Формулы (8.44)–(8.48): ПЛ_ф.k = Ц_в / N_кв + [Ц_в − (k − 1) × Ц_в / N_кв] × "
        "i / m_кв; лизинговый платеж заменяет амортизацию в себестоимости летного "
        "часа. Число строк таблицы соответствует N_кв = %d." % N_KV)

# ============================================================
# 7. ПАТРУЛИРОВАНИЕ
# ============================================================
PT_HDRS = [NO_NUM, "Удаление района\nпатрулирования L_б, км", "Время перелета\nt_тр, ч",
           "Время патрулирования\nt_фр, ч", "Продолжительность\nполета t_пол, ч",
           "Дальность\nпатрулирования L_фр, км",
           "Площадь патрулирования\nза вылет S_фр, км²",
           "Часовая производительность\nП_фр, км²/ч", "Цена операции\nЦ_то, руб",
           "Цена единицы работ\nЦ_фр, руб/км²"]
PT = Sheet(wb, "Патрулирование",
           "Цена типовой операции патрулирования (таблицы 8.14, 8.15; рисунок 8.3)",
           [NO_NUM, "Параметр", "Ед. изм.", PRO, PROTO], ncols=len(PT_HDRS))


def pt(key, name, unit, fp, ft, fmt, dep=""):
    PT.no += 1
    r = PT.put([PT.no, name, unit, fp, ft, dep], "ctcnnt",
               [None, None, None, fmt, fmt, None])
    reg("pt_%s_p" % key, PT.ws, 5, r)
    reg("pt_%s_t" % key, PT.ws, 6, r)
    return r


pt("Q_er", "Часовой расход топлива при патрулировании", "кг/ч",
   f"={A('Q_p')}*{A('K_er')}", f"={A('Q_t')}*{A('K_er')}", FMT["d1"], "Q × K_эр")
pt("G_otz", "Остаточный запас топлива (30 мин)", "кг",
   f"=0.5*{A('Q_p')}", f"=0.5*{A('Q_t')}", FMT["d1"], "0,5 × Q — (8.50)")
r_tn = pt("t_n", "Время набора высоты", "ч",
   *both(lambda c: f"={A('H_pat')}/({A('Vy_p')}*3600)"), FMT["d3"],
   "H / (V_yп × 3600) — (8.49)")
pt("t_s", "Время снижения", "ч",
   *both(lambda c: f"={A('H_pat')}/({A('Vy_s')}*3600)"), FMT["d3"],
   "H / (V_yс × 3600) — (8.49)")
pt("t_z", "Время работы двигателя на земле", "ч", f"={A('t_z')}", f"={A('t_z')}",
   FMT["d3"])
r_tv = pt("t_v", "Время контрольного висения", "ч", f"={A('t_v')}", f"={A('t_v')}",
          FMT["d3"])
pt("t_aux", "Вспомогательное время (t_з + t_в + t_н + t_с)", "ч",
   f"=SUM(E{r_tn}:E{r_tv})", f"=SUM(F{r_tn}:F{r_tv})", FMT["d3"],
   "t_з + t_в + t_н + t_с")
pt("m_vzl", "Взлетная масса вертолета в патрульном вылете", "кг",
   f"={A('m_pust_p')}+{A('m_sl_p')}+{A('m_cel')}+{A('G_t')}",
   f"={A('m_pust_t')}+{A('m_sl_t')}+{A('m_cel')}+{A('G_t')}", FMT["d1"],
   "m_пуст + m_сл + m_ц + G_т")
pt("Lb_max", "Максимальное удаление района патрулирования", "км",
   f"=({A('G_t')}-{A('pt_G_otz_p')})*{A('V_cr_p')}/{A('Q_p')}/2",
   f"=({A('G_t')}-{A('pt_G_otz_t')})*{A('V_cr_t')}/{A('Q_t')}/2", FMT["d1"],
   "(G_т − G_отз) × V_фр / Q_р / 2")

pt_rows = {}
for s, O in SIDES:
    PT.section("Результаты расчета патрульной операции: " + (PRO if s == "p" else PROTO))
    PT.header(PT_HDRS, PT.r)
    rows = {}
    for i, lb in enumerate(LB_LIST, 1):
        f_lb = lb if s == "p" else f"=$C${pt_rows['p'][lb]}"
        r = PT.put([i, f_lb,
                    f"=2*C{PT.r}/{A('V_cr_' + s)}",
                    f"=({A('G_t')}-D{PT.r}*{A('Q_' + s)}-{A('pt_G_otz_' + s)})"
                    f"/{A('pt_Q_er_' + s)}",
                    f"={A('pt_t_aux_' + s)}+D{PT.r}+E{PT.r}",
                    f"={A('V_fp')}*E{PT.r}",
                    f"=G{PT.r}*{A('B_pol')}",
                    f"=H{PT.r}/F{PT.r}",
                    f"={A('hr_Clch_' + s)}*F{PT.r}",
                    f"=J{PT.r}/H{PT.r}"],
                   "c" + ("i" if s == "p" else "n") + "n" * 8,
                   [FMT["i"], FMT["i"], FMT["d2"], FMT["d2"], FMT["d2"], FMT["d1"],
                    FMT["d1"], FMT["d1"], FMT["i"], FMT["i"]])
        rows[lb] = r
        for key, col in (("t_fr", 5), ("t_pol", 6), ("S_fr", 8), ("Ptr", 9),
                         ("C_km2", 11)):
            reg("pt_%s_%s_%d" % (key, s, lb), PT.ws, col, r)
    pt_rows[s] = rows

PT.section("Цена единицы патрульных работ (данные рисунка 8.3)")
ptc = PT.r
PT.header([NO_NUM, "Удаление района патрулирования L_б, км", PRO, PROTO], ptc)
PT.no = 0
for lb in LB_LIST:
    PT.no += 1
    PT.put([PT.no, f"=$C${pt_rows['p'][lb]}", f"=$K${pt_rows['p'][lb]}",
            f"=$K${pt_rows['t'][lb]}"], "ccnn", [FMT["i"]] * 4)
line_chart_cols(PT.ws, "Цена единицы патрульных работ от удаления района патрулирования",
                "Цена единицы работ, руб/км²",
                "Удаление района патрулирования L_б, км", 4, 5, ptc, PT.r - 1, 3,
                "B%d" % (PT.r + 1))
PT.note("Формулы (8.49)–(8.56). Ширина полосы наблюдения h определяется оптической "
        "системой САИСЦ; производительность операции — отношением площади "
        "патрулирования к продолжительности полета.")

# ============================================================
# 8. ИНВЕСТИЦИИ
# ============================================================
INV = Sheet(wb, "Инвестиции",
            "Показатели эффективности инвестиций (таблицы 8.17–8.24; рисунки 8.4, 8.5)",
            [NO_NUM, "Показатель", "Ед. изм."] + [""] * len(TCH_LIST),
            ncols=3 + len(TCH_LIST))
TC = [L(N0 + j) for j in range(len(TCH_LIST))]   # столбцы интенсивностей
TC_FM = [FMT["d1"]] * len(TCH_LIST)
inv_rows = {}
ED = A("E_disc")
for s, O in SIDES:
    INV.section(PRO if s == "p" else PROTO)
    IR, INV.no = {}, 1
    if s == "p":
        r = INV.put([1, "Интенсивность эксплуатации Т_ч/д", "ч/д"] + TCH_LIST,
                    "ctn" + "i" * len(TCH_LIST),
                    [None, None, FMT["i"]] + [FMT["i"]] * len(TCH_LIST))
    else:
        r = INV.put([1, "Интенсивность эксплуатации Т_ч/д", "ч/д"]
                    + [f"=${c}${inv_rows['p']['Tch']}" for c in TC],
                    "ctn" + "n" * len(TCH_LIST),
                    [None, None, FMT["i"]] + [FMT["i"]] * len(TCH_LIST))
    IR["Tch"] = r

    def v(key, col):
        return "%s$%d" % (col, IR[key])

    def irow(key, name, unit, fn, fmt):
        INV.no += 1
        IR[key] = INV.put([INV.no, name, unit] + [fn(c) for c in TC],
                          "ctn" + "n" * len(TCH_LIST),
                          [None, None, fmt] + [fmt] * len(TCH_LIST))

    irow("Cv", "Цена вертолета", "млн руб", lambda c: "=" + A("ser_Cv_base_" + s),
         FMT["d1"])
    irow("Slch", "Себестоимость летного часа", "руб/ч",
         lambda c: "=" + A("hr_Slch_" + s), FMT["i"])
    irow("Clch", "Цена летного часа", "руб/ч", lambda c: "=" + A("hr_Clch_" + s),
         FMT["i"])
    irow("Z0", "Первоначальные капитальные вложения З_0", "млн руб",
         lambda c: f"={A('K_vert')}*{v('Cv', c)}", FMT["d1"])
    irow("hours", "Налет парка за год", "ч",
         lambda c: f"={A('K_ld')}*{v('Tch', c)}*{A('K_vert')}", FMT["i"])
    irow("R", "Доходы R_t", "млн руб",
         lambda c: f"={v('Clch', c)}*{v('hours', c)}/1000000", FMT["d1"])
    irow("Z", "Расходы З_t", "млн руб",
         lambda c: f"={v('Slch', c)}*{v('hours', c)}/1000000", FMT["d1"])
    irow("Pt", "Прибыль П_t", "млн руб", lambda c: f"={v('R', c)}-{v('Z', c)}",
         FMT["d1"])
    for t in range(T_HOR + 1):                # денежный поток по годам
        INV.no += 1
        fn = (lambda c: f"=-{v('Z0', c)}") if t == 0 else (lambda c: f"={v('Pt', c)}")
        IR["f%d" % t] = INV.put(
            [INV.no, "Денежный поток, год t = %d%s" % (t, " (покупка)" if t == 0 else ""),
             "млн руб"] + [fn(c) for c in TC], "ctn" + "n" * len(TCH_LIST),
            [None, None, FMT["d1"]] + TC_FM)
    for t in range(T_HOR + 1):                # накопленный ЧДД по годам
        INV.no += 1
        if t == 0:
            fn = lambda c: f"={v('f0', c)}"
        else:
            fn = lambda c, t=t: f"={v('c%d' % (t - 1), c)}+{v('f%d' % t, c)}/(1+{ED})^{t}"
        IR["c%d" % t] = INV.put(
            [INV.no, "Накопленный ЧДД, год t = %d" % t, "млн руб"] + [fn(c) for c in TC],
            "ctn" + "n" * len(TCH_LIST), [None, None, FMT["d1"]] + TC_FM)
    irow("NPV", f"ЧДД за {T_HOR} лет", "млн руб", lambda c: "=" + v("c%d" % T_HOR, c),
         FMT["d1"])
    irow("DVP", "Дисконтированная чистая прибыль ДЧП", "млн руб",
         lambda c: f"={v('NPV', c)}+{v('Z0', c)}", FMT["d1"])
    irow("ID", "Индекс доходности ИД", "—",
         lambda c: f"={v('DVP', c)}/{v('Z0', c)}", FMT["d3"])
    def irr(c):                               # запасные начальные приближения
        rng = "%s:%s" % (v("f0", c), v("f%d" % T_HOR, c))
        f = "IRR(%s,-0.9)" % rng
        for guess in (-0.7, -0.5, -0.3, -0.1):
            f = "IFERROR(IRR(%s,%s),%s)" % (rng, guess, f)
        return "=" + f
    irow("IRR", "Внутренняя норма доходности ВНД", "—", irr, FMT["pct"])
    irow("Tok", "Срок окупаемости Т_ок", "лет",
         lambda c: payback(c, IR["c0"], IR["c%d" % T_HOR]), FMT["d2"])
    for key in ("Z0", "hours", "Pt", "NPV", "DVP", "ID", "IRR", "Tok"):
        for j, t in enumerate(TCH_LIST):
            reg("inv_%s_%s_%d" % (key, s, t), INV.ws, N0 + j, IR[key])
    inv_rows[s] = IR

for s, O in SIDES:                          # рисунки 8.4 и 8.5: по 8 кривых
    INV.section("Накопленный ЧДД по годам при Т_ч/д от %d до %d ч/д: %s (данные "
                "рисунка 8.%d)" % (TCH_LIST[0], TCH_LIST[-1], PRO if s == "p" else PROTO,
                                   4 if s == "p" else 5))
    invc = INV.r
    INV.header([NO_NUM, "Год эксплуатации t"]
               + ["Т_ч/д = %d ч/д" % t for t in TCH_LIST], invc)
    for t in range(T_HOR + 1):
        INV.put([t, t] + [f"=${c}${inv_rows[s]['c%d' % t]}" for c in TC],
                "cc" + "n" * len(TCH_LIST),
                [FMT["i"], FMT["i"]] + [FMT["d1"]] * len(TCH_LIST))
    line_chart_cols(INV.ws, "Изменение ЧДД по годам в зависимости от интенсивности "
                    "эксплуатации (%s)" % ("проект" if s == "p" else "прототип"),
                    "Накопленный ЧДД, млн руб", "Срок эксплуатации t, лет",
                    4, 3 + len(TCH_LIST), invc, INV.r - 1, 3, "B%d" % (INV.r + 1))
INV.note("Формулы (8.57)–(8.62). Срок окупаемости — интерполяция накопленного ЧДД "
         "между годами; если ЧДД за расчетный период отрицателен, проект не окупается.")

# ============================================================
# 9. СРАВНЕНИЕ
# ============================================================
CMP = Sheet(wb, "Сравнение",
            "Сопоставление проекта и прототипа (таблица 8.26) и мероприятия "
            "по повышению ЧДД (таблица 8.27)",
            [NO_NUM, "Показатель", "Ед. изм.", PRO, PROTO, "Отклонение"], ncols=10)
tb5, tb8 = TCH_LIST.index(NZ["Tch_d_base"]), len(TCH_LIST) - 1
lb0 = LB_LIST[0]
# ключ ячейки: с «@» — вместо него подставляется сторона (p/t), без —
# сторона добавляется через подчеркивание
cmp_rows = [
    ("Коэффициент сложности конструкции Kсл.вер", "", "dev_Ksl_ver", FMT["d3"], False),
    ("Цена разработки", "млн руб", "dev_C_razr_price", FMT["d1"], True),
    ("Цена вертолета при серийности N = %d" % NZ["N_base"], "млн руб", "ser_Cv_base",
     FMT["d1"], True),
    ("Себестоимость летного часа", "руб/ч", "hr_Slch", FMT["i"], True),
    ("Цена летного часа", "руб/ч", "hr_Clch", FMT["i"], True),
    ("Себестоимость летного часа в лизинге (средняя)", "руб/ч", "ls_Slch_mean",
     FMT["i"], True),
    ("Площадь патрулирования за вылет при L_б = %d, км²" % lb0, "",
     f"pt_S_fr_@_{lb0}", FMT["d1"], True),
    ("Цена единицы патрульных работ при L_б = %d" % lb0, "руб/км²",
     f"pt_C_km2_@_{lb0}", FMT["i"], True),
    ("Первоначальные вложения в парк", "млн руб",
     f"inv_Z0_@_{TCH_LIST[tb5]}", FMT["d1"], True),
    ("ЧДД за %d лет при Т_ч/д = %d ч/д" % (T_HOR, TCH_LIST[tb5]), "млн руб",
     f"inv_NPV_@_{TCH_LIST[tb5]}", FMT["d1"], True),
    ("ЧДД за %d лет при Т_ч/д = %d ч/д" % (T_HOR, TCH_LIST[tb8]), "млн руб",
     f"inv_NPV_@_{TCH_LIST[tb8]}", FMT["d1"], True),
]


def side_ref(key, side):
    return A(key.replace("@", side) if "@" in key else key + "_" + side)


for name, unit, key, fmt, rel in cmp_rows:
    CMP.no += 1
    vals = [CMP.no, name + (", " + unit if unit else ""), "=" + side_ref(key, "p"),
            "=" + side_ref(key, "t"), f"=D{CMP.r}/E{CMP.r}-1" if rel else "—"]
    CMP.put(vals, "ctnn" + ("n" if rel else "c"),
            [None, None, fmt, fmt, FMT["pct"] if rel else None])

SCEN = ["Базовый вариант", "Серия 20 шт.", "Серия 50 шт.", "Затраты на КР −25 %",
        "Норма прибыли 25 %", "Налет %d ч/д" % TCH_LIST[tb8], "Совместно"]
SC = ["E", "F", "G", "H", "I", "J", "K"]      # столбцы сценариев
for s, O in SIDES:
    CMP.section("Влияние мероприятий на ЧДД парка: " + (PRO if s == "p" else PROTO))
    CMP.header([NO_NUM, "Показатель", "Ед. изм."] + SC, CMP.r)
    CMP.no = 0
    b = CMP.r                                  # первая строка блока
    (rN, rkr, rP, rTch, rCv, rSlch, rClch, rZ0, rPt, rNPV) = [b + i for i in range(10)]
    c0 = rNPV + 1                              # накопленный ЧДД: годы 0…T
    ms = {}

    def mrow(key, name, unit, cells, kinds, fmt, reg_cols=()):
        CMP.no += 1
        r = CMP.put([CMP.no, name, unit] + cells, ["c", "t", "n"] + list(kinds),
                    [None, None, fmt] + [fmt] * len(cells))
        ms[key] = r
        for col in reg_cols:
            reg("ms_%s_%s_%s" % (key, s, col), CMP.ws,
                column_index_from_string(col), r)

    cv20, cv50 = A("ser_Cv_%s_20" % s), A("ser_Cv_%s_50" % s)
    mrow("N", "Серийность выпуска N", "шт.",
         [NZ["N_base"], 20, 50, f"=$E${rN}", f"=$E${rN}", f"=$E${rN}", 50],
         "iiinnni", FMT["i"])
    mrow("kr", "Затраты на капитальные ремонты к амортизации", "—",
         [f"={A('kr_factor')}", f"=$E${rkr}", f"=$E${rkr}", f"=$E${rkr}*0.75",
          f"=$E${rkr}", f"=$E${rkr}", f"=$E${rkr}*0.75"], "n" * 7, FMT["d2"])
    mrow("P", "Норма прибыли авиаотряда П", "—",
         [f"={A('P_profit')}", f"=$E${rP}", f"=$E${rP}", f"=$E${rP}", 0.25,
          f"=$E${rP}", f"=$I${rP}"], "nnnnnin", FMT["d2"])
    mrow("Tch", "Интенсивность эксплуатации Т_ч/д", "ч/д",
         [f"={A('Tch_base')}", f"=$E${rTch}", f"=$E${rTch}", f"=$E${rTch}",
          f"=$E${rTch}", TCH_LIST[tb8], f"=$E${rTch}"], "nnnnnin", FMT["i"])
    mrow("Cv", "Цена вертолета Ц_в", "млн руб",
         [f"={A('ser_Cv_base_' + s)}", f"={cv20}", f"={cv50}", f"=$E${rCv}",
          f"=$E${rCv}", f"=$E${rCv}", f"={cv50}"], "n" * 7, FMT["d1"])
    mrow("Slch", "Себестоимость летного часа С_лч", "руб/ч",
         [f"=({A('hr_wo_AKR_' + s)}+{c}${rCv}*1000000/{A('T_am')}*(1+{c}${rkr}))"
          f"/(1-{A('k_AE')}-{A('k_PR')})" for c in SC], "n" * 7, FMT["i"], reg_cols=SC)
    mrow("Clch", "Цена летного часа Ц_л.ч", "руб/ч",
         [f"={A('hr_Clch_' + s)}", f"=$E${rClch}", f"=$E${rClch}", f"=$E${rClch}",
          f"=$E${rSlch}*(1+I${rP})", f"=$E${rClch}", f"=$E${rClch}*(1+K${rP})"],
         "n" * 7, FMT["i"], reg_cols=SC)
    mrow("Z0", "Первоначальные вложения З_0", "млн руб",
         [f"={A('K_vert')}*{c}${rCv}" for c in SC], "n" * 7, FMT["d1"])
    mrow("Pt", "Годовая прибыль П_t", "млн руб",
         [f"=({c}${rClch}-{c}${rSlch})*{A('K_ld')}*{c}${rTch}*{A('K_vert')}/1000000"
          for c in SC], "n" * 7, FMT["d1"])
    mrow("NPV", f"ЧДД за {T_HOR} лет", "млн руб",
         [f"=-{c}${rZ0}+{c}${rPt}*{A('ANN')}" for c in SC], "n" * 7, FMT["d1"],
         reg_cols=SC)
    for t in range(T_HOR + 1):
        CMP.no += 1
        CMP.put([CMP.no, "Накопленный ЧДД, год t = %d" % t, "млн руб"]
                + [f"=-{c}${rZ0}+{c}${rPt}*(1-(1+{A('E_disc')})^(-{t}))/{A('E_disc')}"
                   for c in SC], "ctn" + "n" * 7, [None, None, FMT["d1"]] + [FMT["d1"]] * 7)
    assert CMP.r == c0 + T_HOR + 1
    mrow("Tok", "Срок окупаемости Т_ок", "лет",
         [payback(c, c0, c0 + T_HOR) for c in SC], "n" * 7, FMT["d2"], reg_cols=SC)
    hours = f"{A('K_ld')}*{A('K_vert')}"
    mrow("P_be", "Норма прибыли, обеспечивающая окупаемость (базовый вариант)", "—",
         [f"=E${rZ0}*1000000/({A('ANN')}*{hours}*{A('Tch_base')}*{A('hr_Slch_' + s)})"]
         + [""] * 6, ["n"] + [""] * 6, FMT["pct"], reg_cols=("E",))
    mrow("Tch_be", "Налет, обеспечивающий окупаемость: базовый вариант / "
         "совместные мероприятия", "ч/д",
         [f"=E${rZ0}*1000000/({A('ANN')}*{hours}*({A('hr_Clch_' + s)}-{A('hr_Slch_' + s)}))"]
         + [""] * 5
         + [f"=K${rZ0}*1000000/({A('ANN')}*{hours}*(K${rClch}-K${rSlch}))"],
         ["n"] + [""] * 5 + ["n"], FMT["d2"], reg_cols=("E", "K"))
    reg("ms_Tch_be_base_" + s, CMP.ws, 5, ms["Tch_be"])
    reg("ms_Tch_be_combo_" + s, CMP.ws, 11, ms["Tch_be"])
CMP.note("Цена летного часа принята неизменной и равной базовой (определяется рынком "
         "патрульных услуг), кроме мероприятий «Норма прибыли» и «Совместно», где "
         "цена растет пропорционально себестоимости.")

# ============================================================
# 10. ПРОВЕРКА (сверка формул Excel с расчетным скриптом)
# ============================================================
CHK = Sheet(wb, "Проверка",
            "Сверка результатов формул Excel с расчетным скриптом "
            "calc_economics_ka226t_bo.py",
            ["№", "Показатель", "Excel", "Python", "Расхождение", "Статус"])
checks = []


def ck(label, ref, expected, fmt=FMT["d2"]):
    checks.append((label, ref, expected, fmt))


SIDE = {"p": "Проект", "t": "Прототип"}
DEV_NM = (("Ksl_ver", "коэффициент сложности конструкции", 1, FMT["d3"]),
          ("t_ud_pkr", "удельные затраты труда на ПКР, чел.-ч/кг", 1, FMT["d1"]),
          ("T_pkr", "трудоемкость ПКР, чел.-ч", 1, FMT["i"]),
          ("t_f_pkr", "трудоемкость проектирования фюзеляжа, чел.-ч", 1, FMT["i"]),
          ("T_pkr_check", "трудоемкость ПКР (проверочный расчет), чел.-ч", 1, FMT["i"]),
          ("C_pkr", "стоимость ПКР, млн руб", 1e6, FMT["d1"]),
          ("t_ud_op", "удельные затраты труда на опытные образцы, чел.-ч/кг", 1, FMT["d1"]),
          ("T_op", "трудоемкость изготовления опытных образцов, чел.-ч", 1, FMT["i"]),
          ("C_op", "стоимость изготовления опытных образцов, млн руб", 1e6, FMT["d1"]),
          ("t_ud_isp", "удельные затраты труда на испытания, чел.-ч/кг", 1, FMT["d1"]),
          ("T_isp", "трудоемкость испытаний, чел.-ч", 1, FMT["i"]),
          ("C_isp", "стоимость испытаний, млн руб", 1e6, FMT["d1"]),
          ("T_sert", "трудоемкость работ по сертификации, чел.-ч", 1, FMT["i"]),
          ("C_sert", "стоимость работ по сертификации, млн руб", 1e6, FMT["d1"]),
          ("T_dov", "трудоемкость доводки конструкции, чел.-ч", 1, FMT["i"]),
          ("C_dov", "стоимость доводки конструкции, млн руб", 1e6, FMT["d1"]),
          ("T_razr", "трудоемкость разработки, чел.-ч", 1, FMT["i"]),
          ("C_razr", "себестоимость разработки, млн руб", 1e6, FMT["d1"]),
          ("T_nir", "трудоемкость предпроектных НИОКР, чел.-ч", 1, FMT["i"]),
          ("C_nir", "стоимость предпроектных НИОКР, млн руб", 1e6, FMT["d1"]),
          ("T_poln", "полная трудоемкость разработки, чел.-ч", 1, FMT["i"]),
          ("C_poln", "полная себестоимость разработки, млн руб", 1e6, FMT["d1"]),
          ("Pr", "прибыль разрабатывающей организации, млн руб", 1e6, FMT["d1"]),
          ("C_razr_price", "цена разработки, млн руб", 1e6, FMT["d1"]))
HOUR_NM = (("A_la", "амортизация вертолета, руб/ч"), ("KR_la", "капитальные ремонты, руб/ч"),
           ("GSM", "расходы на ГСМ, руб/ч"), ("TO", "расходы на ТО, руб/ч"),
           ("T_TO", "трудоемкость ТО на 1 ч налета, чел.-ч"),
           ("Slch", "себестоимость летного часа, руб/ч"), ("Clch", "цена летного часа, руб/ч"))
PATROL_NM = (("t_fr", "время патрулирования, ч"), ("t_pol", "продолжительность полета, ч"),
             ("S_fr", "площадь патрулирования за вылет, км²"),
             ("Ptr", "часовая производительность, км²/ч"),
             ("C_km2", "цена единицы работ, руб/км²"))

for s_, O in SIDES:
    pre = SIDE[s_] + ": "
    d = O["dev"]
    for key, name, div, fmt in DEV_NM:
        ck(pre + name, A("dev_%s_%s" % (key, s_)), d[key] / div, fmt)
    for n in N_LIST:
        ck(pre + "цена вертолета при N = %d, млн руб" % n,
           A("ser_Cv_%s_%d" % (s_, n)), O["serial"][str(n)]["Cv_N_mln"], FMT["d1"])
    ck(pre + "полные затраты на производство при N = %d, млн руб" % NZ["N_base"],
       A("ser_C_poln_base_" + s_), O["serial"][str(NZ["N_base"])]["C_poln_N_mln"],
       FMT["d1"])
    for key, name in HOUR_NM:
        ck(pre + name, A("hr_%s_%s" % (key, s_)), O["hour"][key])
    for key, jkey, name in (("PL_first", "PL_f_first", "платеж за первый квартал, руб"),
                            ("PL_last", "PL_f_last", "платеж за последний квартал, руб"),
                            ("PL_sum", "PL_sum", "сумма платежей за период лизинга, руб")):
        ck(pre + "лизинг: " + name, A("ls_%s_%s" % (key, s_)), O["lease"][jkey],
           FMT["i"])
    ck(pre + "лизинг: средняя себестоимость летного часа, руб/ч",
       A("ls_Slch_mean_" + s_), O["lease"]["Slch_lease_mean"])
    lim = O["patrol_limits"]
    ck(pre + "расход топлива при патрулировании Q_эр, кг/ч", A("pt_Q_er_" + s_),
       lim["Q_er"])
    ck(pre + "остаточный запас топлива G_отз, кг", A("pt_G_otz_" + s_), lim["G_otz"])
    ck(pre + "взлетная масса в патрульном вылете, кг", A("pt_m_vzl_" + s_),
       lim["m_vzl_to"], FMT["d1"])
    for lb in LB_LIST:
        for key, name in PATROL_NM:
            ck(pre + "патрулирование при L_б = %d км: %s" % (lb, name),
               A("pt_%s_%s_%d" % (key, s_, lb)), O["patrol"][str(lb)][key])
    for t in TCH_LIST:
        I = O["invest"][str(t)]
        ck(pre + "вложения в парк при %d ч/д, млн руб" % t, A("inv_Z0_%s_%d" % (s_, t)),
           I["Z0"] / 1e6, FMT["d1"])
        ck(pre + "годовая прибыль при %d ч/д, млн руб" % t, A("inv_Pt_%s_%d" % (s_, t)),
           I["Pt"] / 1e6, FMT["d1"])
        ck(pre + "ЧДД за %d лет при %d ч/д, млн руб" % (T_HOR, t),
           A("inv_NPV_%s_%d" % (s_, t)), I["NPV"] / 1e6, FMT["d1"])
        ck(pre + "индекс доходности при %d ч/д" % t, A("inv_ID_%s_%d" % (s_, t)),
           I["ID"], FMT["d3"])
        ck(pre + "ВНД при %d ч/д" % t, A("inv_IRR_%s_%d" % (s_, t)), I["IRR"], FMT["d4"])
    S = O["sens"]
    for label, col, val in (("при серии 20 шт.", "F", S["series"][0]["NPV"]),
                            ("при серии 50 шт.", "G", S["series"][1]["NPV"]),
                            ("при снижении затрат на КР на 25 %", "H", S["kr"]["NPV"]),
                            ("при норме прибыли 25 %", "I", S["profit"][2]["NPV"]),
                            ("при совместных мероприятиях", "K", S["combo"]["NPV"])):
        ck(pre + "ЧДД " + label + ", млн руб", A("ms_NPV_%s_%s" % (s_, col)), val / 1e6,
           FMT["d1"])
    ck(pre + "срок окупаемости при совместных мероприятиях, лет",
       A("ms_Tok_%s_K" % s_), S["combo"]["Tok"])
    ck(pre + "себестоимость летного часа при совместных мероприятиях, руб/ч",
       A("ms_Slch_%s_K" % s_), S["combo"]["Slch"])
    ck(pre + "цена летного часа при норме прибыли 25 %, руб/ч",
       A("ms_Clch_%s_I" % s_), S["profit"][2]["Clch"])
    ck(pre + "норма прибыли, обеспечивающая окупаемость", A("ms_P_be_%s_E" % s_),
       S["P_be"], FMT["d4"])
    ck(pre + "налет, обеспечивающий окупаемость (базовый вариант), ч/д",
       A("ms_Tch_be_base_" + s_), S["Tchd_be_base"])
    ck(pre + "налет, обеспечивающий окупаемость (совместные мероприятия), ч/д",
       A("ms_Tch_be_combo_" + s_), S["Tchd_be"])

for i, (label, ref, expected, fmt) in enumerate(checks, 1):
    r = CHK.r
    CHK.put([i, label, "=" + ref, expected, f"=D{r}-E{r}",
             f'=IF(ABS(F{r})<=ABS(E{r})*0.00001+0.000001,"OK","ОШИБКА")'],
            "ctnnnc", [None, None, fmt, fmt, "0.00E+00", None])
chk_last = CHK.r - 1
CHK.note("Статус OK — расхождение формулы Excel с расчетным скриптом не более "
         "0,001 %.")
rng = "G5:G%d" % chk_last
for text, color in (("OK", base.ACCENT_POSITIVE), ("ОШИБКА", base.ACCENT_NEGATIVE)):
    CHK.ws.conditional_formatting.add(
        rng, FormulaRule(formula=['G5="%s"' % text],
                         font=Font(color=color, name=base.FONT_NAME, bold=True)))
r = CHK.r + 1
c = CHK.ws.cell(row=r, column=2,
                value='=COUNTIF(G5:G%d,"OK")&" из %d проверок сошлось"' % (chk_last,
                                                                           len(checks)))
c.font = base.font_subheader()
CHK.ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=7)

# ============================================================
# ширины колонок, высоты строк, сохранение
# ============================================================
W_NAME = 50
SD.finish({2: 6, 3: W_NAME, 4: 11, 5: 11, 6: 15, 7: 15, 8: 42})
KS.finish({2: 6, 3: 42, 4: 13, 5: 13, 6: 11, 7: 17})
DEV.finish({2: 6, 3: W_NAME, 4: 15, 5: 15, 6: 40})
SER.finish({2: 6, 3: 38, 4: 11, **{N0 + j: 12 for j in range(len(N_LIST))}})
HR.finish({2: 6, 3: 46, 4: 12, 5: 15, 6: 15, 7: 38})
LS.finish({2: 9, **{3 + j: 17 for j in range(8)}})
PT.finish({2: 6, 3: 44, 4: 12, 5: 14, 6: 14, **{7 + j: 13 for j in range(5)}})
INV.finish({2: 6, 3: 42, 4: 10, **{N0 + j: 12 for j in range(len(TCH_LIST))}})
CMP.finish({2: 6, 3: W_NAME, 4: 10, **{5 + j: 14 for j in range(6)}})
CHK.finish({2: 6, 3: 62, 4: 16, 5: 16, 6: 12, 7: 11})

wb.properties.creator = "Z.ai"
wb.save(OUT)
print("Excel сохранён:", OUT)
print("Листов:", len(wb.sheetnames), "| проверок:", len(checks))
