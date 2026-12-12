#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Генерация Excel-книги с экономическим расчётом патрульного вертолёта Ка-226Т."""

import json
import os
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils import get_column_letter

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
RESULTS = json.load(open(os.path.join(SCRIPT_DIR, "results_economics_ka226t_bo.json"),
                         encoding="utf-8"))
OUT = "/home/z/my-project/download/Экономика_Ка-226Т_патрульный.xlsx"

P = RESULTS["project"]
T = RESULTS["prototype"]
PLIM = P["patrol_limits"]
TLIM = T["patrol_limits"]

wb = Workbook()

# Стили
thin = Side(border_style="thin", color="000000")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
hdr_fill = PatternFill("solid", fgColor="D9E1F2")
bold = Font(name="Times New Roman", size=11, bold=True)
norm = Font(name="Times New Roman", size=11)
title_font = Font(name="Times New Roman", size=14, bold=True)
center = Alignment(horizontal="center", vertical="center", wrap_text=True)
left = Alignment(horizontal="left", vertical="center", wrap_text=True)


def style_header(ws, row, ncols, start_col=1):
    for c in range(start_col, start_col + ncols):
        cell = ws.cell(row, c)
        cell.font = bold
        cell.fill = hdr_fill
        cell.alignment = center
        cell.border = border


def put_row(ws, row, values, start_col=1, bold_=False, align="center"):
    for i, v in enumerate(values):
        cell = ws.cell(row, start_col + i)
        cell.value = v
        cell.font = bold if bold_ else norm
        cell.alignment = center if align == "center" else left
        cell.border = border


def set_widths(ws, widths, start_col=1):
    for i, w in enumerate(widths):
        ws.column_dimensions[get_column_letter(start_col + i)].width = w


# ============================================================
# Лист 1: Исходные данные
# ============================================================
ws = wb.active
ws.title = "Исходные данные"
ws.cell(1, 1, "Таблица 8.1 – Исходные данные к работе").font = title_font
ws.merge_cells("A1:E1")
ws.cell(1, 1).alignment = center

hdr = ["№ п.п", "Величина", "Обозначение",
       "Проект (ВК-650В)", "Прототип (Arrius 2G1)"]
put_row(ws, 3, hdr)
style_header(ws, 3, 5)

rows = [
    [1, "Взлётная масса вертолёта, кг", "m_взл", P["params"]["m_vzl"], T["params"]["m_vzl"]],
    [2, "Масса пустого вертолёта, кг", "m_пуст", P["params"]["m_pust"], T["params"]["m_pust"]],
    [3, "Крейсерская скорость, км/ч", "V_кр", P["params"]["V_cr"], T["params"]["V_cr"]],
    [4, "Часовой расход топлива, кг/ч", "Q", P["params"]["Q"], T["params"]["Q"]],
    [5, "Масса служебного снаряжения, кг", "m_сл", P["params"]["m_sl"], T["params"]["m_sl"]],
    [6, "Масса целевого оборудования (САИСЦ), кг", "m_ц", 150, 150],
    [7, "Персонал управления (НПУ / экипаж), чел.", "n_перс", 2, 2],
    [8, "Число двигателей, шт.", "n_дв", 2, 2],
    [9, "Размер серийного выпуска, шт.", "N", "1–50", "1–50"],
    [10, "Число купленных вертолётов, шт.", "К_верт", 5, 5],
    [11, "Интенсивность эксплуатации, ч/д", "T_ч/д", "1–5", "1–5"],
    [12, "Число лётных дней в году, дн.", "К_л.д", 247, 247],
    [13, "Период лизинга, лет", "T_лиз", 10, 10],
]
for i, r in enumerate(rows, start=4):
    put_row(ws, i, r, align="left")
    ws.cell(i, 1).alignment = center
    ws.cell(i, 3).alignment = center
set_widths(ws, [6, 40, 12, 20, 22])

# ============================================================
# Лист 2: Сложность конструкции
# ============================================================
ws2 = wb.create_sheet("Kсл.вер")
ws2.cell(1, 1, "Таблица 8.3 – Определение сложности конструкции проекта").font = title_font
ws2.merge_cells("A1:F1")
ws2.cell(1, 1).alignment = center

hdr = ["№", "Наименование агрегатов", "Масса, кг",
       "Доля массы", "K_сл агрегата", "Отн. сложность"]
put_row(ws2, 3, hdr)
style_header(ws2, 3, 6)

m_total = sum(d["m"] for d in P["masses"].values())
for i, (name, d) in enumerate(P["masses"].items(), 1):
    m_otn = d["m"] / m_total
    put_row(ws2, 3 + i, [i, name, d["m"], round(m_otn, 4),
                          d["Ksl"], round(m_otn * d["Ksl"], 4)], align="left")
    ws2.cell(3 + i, 1).alignment = center
r = 3 + len(P["masses"]) + 1
put_row(ws2, r, ["", "Пустой вертолёт (итог)", m_total, 1, "—",
                  f"K_сл.вер = {P['Ksl_ver']:.3f}"], align="left", bold_=True)
set_widths(ws2, [5, 35, 12, 12, 14, 16])

# ============================================================
# Лист 3: Создание опытных образцов
# ============================================================
ws3 = wb.create_sheet("Опытные образцы")
ws3.cell(1, 1, "Таблица 8.4 – Затраты на создание опытных образцов").font = title_font
ws3.merge_cells("A1:D1")
ws3.cell(1, 1).alignment = center

hdr = ["№ п.п", "Параметр", "Проект (ВК-650В)", "Прототип (Arrius 2G1)"]
put_row(ws3, 3, hdr)
style_header(ws3, 3, 4)

dp = P["dev"]; dt = T["dev"]
rows_dev = [
    [1, "K_сл.вер", dp["Ksl_ver"], dt["Ksl_ver"]],
    [2, "t_уд.пкр, (чел.-ч)/кг", dp["t_ud_pkr"], dt["t_ud_pkr"]],
    [3, "T_пкр, чел.-ч", dp["T_pkr"], dt["T_pkr"]],
    [4, "t_ф.пкр, чел.-ч (проверка)", dp["t_f_pkr"], dt["t_f_pkr"]],
    [5, "T_пкр проверочный, чел.-ч", dp["T_pkr_check"], dt["T_pkr_check"]],
    [6, "С_пкр, млн руб", dp["C_pkr"]/1e6, dt["C_pkr"]/1e6],
    [7, "t_уд.оп, (чел.-ч)/кг", dp["t_ud_op"], dt["t_ud_op"]],
    [8, "T_оп, чел.-ч", dp["T_op"], dt["T_op"]],
    [9, "С_оп, млн руб", dp["C_op"]/1e6, dt["C_op"]/1e6],
    [10, "t_уд.исп, (чел.-ч)/кг", dp["t_ud_isp"], dt["t_ud_isp"]],
    [11, "T_исп, чел.-ч", dp["T_isp"], dt["T_isp"]],
    [12, "С_исп, млн руб", dp["C_isp"]/1e6, dt["C_isp"]/1e6],
    [13, "T_серт, чел.-ч", dp["T_sert"], dt["T_sert"]],
    [14, "С_серт, млн руб", dp["C_sert"]/1e6, dt["C_sert"]/1e6],
    [15, "T_дов, чел.-ч", dp["T_dov"], dt["T_dov"]],
    [16, "С_дов, млн руб", dp["C_dov"]/1e6, dt["C_dov"]/1e6],
    [17, "T_разр, чел.-ч", dp["T_razr"], dt["T_razr"]],
    [18, "С_разр, млн руб", dp["C_razr"]/1e6, dt["C_razr"]/1e6],
    [19, "T_нир, чел.-ч", dp["T_nir"], dt["T_nir"]],
    [20, "С_нир, млн руб", dp["C_nir"]/1e6, dt["C_nir"]/1e6],
    [21, "T_полн, чел.-ч", dp["T_poln"], dt["T_poln"]],
    [22, "С_полн, млн руб", dp["C_poln"]/1e6, dt["C_poln"]/1e6],
    [23, "Пр, млн руб", dp["Pr"]/1e6, dt["Pr"]/1e6],
    [24, "Ц_разр, млн руб", dp["C_razr_price"]/1e6, dt["C_razr_price"]/1e6],
]
for i, r in enumerate(rows_dev, start=4):
    put_row(ws3, i, r, align="left")
    ws3.cell(i, 1).alignment = center
set_widths(ws3, [6, 28, 22, 22])

# ============================================================
# Лист 4: Серийное производство
# ============================================================
ws4 = wb.create_sheet("Серийное производство")
ws4.cell(1, 1, "Таблицы 8.6, 8.7 – Затраты на серийное производство").font = title_font
ws4.merge_cells("A1:J1")
ws4.cell(1, 1).alignment = center

N_list = [1, 2, 3, 4, 5, 10, 20, 50]
ws4.cell(3, 1, "Проект (ВК-650В)").font = bold
ws4.merge_cells("A3:J3")
hdr = ["№", "Параметр"] + [f"N = {N}" for N in N_list]
put_row(ws4, 4, hdr)
style_header(ws4, 4, 10)
keys = [("T_pl_ud_N", 1), ("T_pl_N", 0), ("C_pl_N_mln", 1),
        ("C_lop_N_mln", 1), ("C_pgi1_N_mln", 1), ("C_pgi2_mln", 1),
        ("C_poln_N_mln", 1), ("Cv_N_mln", 1)]
labels = ["T_пл.уд.N, (чел.-ч)/кг", "T_пл.N, чел.-ч", "С_пл.N, млн руб",
          "С_лоп.N, млн руб", "Ц_пги1.N, млн руб", "Ц_пги2, млн руб",
          "С_полн.N, млн руб", "Ц_в.N, млн руб"]
for i, (k, d) in enumerate(keys, 1):
    row = [i, labels[i-1]] + [round(P["serial"][str(N)][k], d) for N in N_list]
    put_row(ws4, 4 + i, row, align="left")
    ws4.cell(4 + i, 1).alignment = center

ws4.cell(15, 1, "Прототип (Arrius 2G1)").font = bold
ws4.merge_cells("A15:J15")
put_row(ws4, 16, hdr)
style_header(ws4, 16, 10)
for i, (k, d) in enumerate(keys, 1):
    row = [i, labels[i-1]] + [round(T["serial"][str(N)][k], d) for N in N_list]
    put_row(ws4, 16 + i, row, align="left")
    ws4.cell(16 + i, 1).alignment = center
set_widths(ws4, [5, 22, 12, 12, 12, 12, 12, 12, 12, 12])

# ============================================================
# Лист 5: Эксплуатация
# ============================================================
ws5 = wb.create_sheet("Эксплуатация")
ws5.cell(1, 1, "Таблицы 8.9, 8.11 – Затраты на эксплуатацию").font = title_font
ws5.merge_cells("A1:D1")
ws5.cell(1, 1).alignment = center

ws5.cell(3, 1, "Себестоимость летного часа (табл. 8.9)").font = bold
ws5.merge_cells("A3:D3")
hdr = ["№ п.п", "Параметр", "Проект", "Прототип"]
put_row(ws5, 4, hdr)
style_header(ws5, 4, 4)
hp = P["hour"]; ht = T["hour"]
rows_h = [
    [1, "А_ла, руб/ч", hp["A_la"], ht["A_la"]],
    [2, "КР_ла, руб/ч", hp["KR_la"], ht["KR_la"]],
    [3, "ГСМ, руб/ч", hp["GSM"], ht["GSM"]],
    [4, "З_перс (НПУ/экипаж), руб/ч", hp["Z_lps"], ht["Z_lps"]],
    [5, "З_нс, руб/ч", hp["Z_ns"], ht["Z_ns"]],
    [6, "НЗ, руб/ч", hp["NZ"], ht["NZ"]],
    [7, "T_ТО, чел.-ч/ч", hp["T_TO"], ht["T_TO"]],
    [8, "ТО, руб/ч", hp["TO"], ht["TO"]],
    [9, "АЭ, руб/ч", hp["AE"], ht["AE"]],
    [10, "ПР, руб/ч", hp["PR"], ht["PR"]],
    [11, "С_лч, руб/ч", hp["Slch"], ht["Slch"]],
    [12, "Ц_л.ч, руб/ч", hp["Clch"], ht["Clch"]],
]
for i, r in enumerate(rows_h, 5):
    put_row(ws5, i, r, align="left")
    ws5.cell(i, 1).alignment = center

ws5.cell(19, 1, "Эксплуатация в лизинге (табл. 8.11)").font = bold
ws5.merge_cells("A19:D19")
put_row(ws5, 20, hdr)
style_header(ws5, 20, 4)
lp = P["lease"]; lt = T["lease"]
lhp = P["lease_hour"]; lht = T["lease_hour"]
rows_l = [
    [1, "N_кв, кол-во", lp["N_kv"], lt["N_kv"]],
    [2, "ПЛ_ф, млн руб/кв", lp["PL_f"]/1e6, lt["PL_f"]/1e6],
    [3, "Л_ф, руб/ч", lp["Lf"], lt["Lf"]],
    [4, "С_лч.лиз, руб/ч", lhp["Slch_lease"], lht["Slch_lease"]],
    [5, "Ц_л.ч.лиз, руб/ч", lhp["Clch_lease"], lht["Clch_lease"]],
]
for i, r in enumerate(rows_l, 21):
    put_row(ws5, i, r, align="left")
    ws5.cell(i, 1).alignment = center
set_widths(ws5, [6, 24, 18, 18])

# ============================================================
# Лист 6: Патрульная операция
# ============================================================
ws6 = wb.create_sheet("Патрульная операция")
ws6.cell(1, 1, "Таблицы 8.13, 8.14 – Цена типовой патрульной операции").font = title_font
ws6.merge_cells("A1:H1")
ws6.cell(1, 1).alignment = center

# Предельные параметры патрульного вылета
ws6.cell(3, 1, "Предельные параметры патрульного вылета (по формуле 8.54)").font = bold
ws6.merge_cells("A3:E3")
put_row(ws6, 4, ["Параметр", "Проект", "Прототип"])
style_header(ws6, 4, 3)
lim_rows = [
    ["Предельная масса топлива m_т.пред, кг", PLIM["m_t_pred"], TLIM["m_t_pred"]],
    ["Предельная продолжительность t_р.пред, ч", round(PLIM["t_r_pred"], 2), round(TLIM["t_r_pred"], 2)],
    ["Предельная протяжённость маршрута L_пред, км", round(PLIM["L_pred"], 0), round(TLIM["L_pred"], 0)],
    ["Предельная площадь контроля S_пред, км²", round(PLIM["S_pred"], 0), round(TLIM["S_pred"], 0)],
]
for i, r in enumerate(lim_rows, 5):
    put_row(ws6, i, r, align="left")

L_list = [100, 200, 300, 400, 500, 600]
hdr = ["№", "Параметр"] + [f"L = {L}" for L in L_list]
ws6.cell(10, 1, "Проект (ВК-650В)").font = bold
ws6.merge_cells("A10:H10")
put_row(ws6, 11, hdr)
style_header(ws6, 11, 8)
keys_t = [("t_n", 3), ("t_s", 3), ("t_cr", 2), ("t_r", 2),
          ("V_r", 1), ("m_t", 0), ("Ptr", 1), ("S_kontr", 0), ("Ckm2", 0)]
labels_t = ["t_н, ч", "t_с, ч", "t_кр, ч", "t_р, ч",
            "V_р, км/ч", "m_т, кг", "П_патр, км²/ч",
            "S_контр, км²", "Ц_км², руб/км²"]
for i, (k, d) in enumerate(keys_t, 1):
    row = [i, labels_t[i-1]] + [round(P["transport"][str(L)][k], d) for L in L_list]
    put_row(ws6, 11 + i, row, align="left")
    ws6.cell(11 + i, 1).alignment = center

ws6.cell(22, 1, "Прототип (Arrius 2G1)").font = bold
ws6.merge_cells("A22:H22")
put_row(ws6, 23, hdr)
style_header(ws6, 23, 8)
for i, (k, d) in enumerate(keys_t, 1):
    row = [i, labels_t[i-1]] + [round(T["transport"][str(L)][k], d) for L in L_list]
    put_row(ws6, 23 + i, row, align="left")
    ws6.cell(23 + i, 1).alignment = center
set_widths(ws6, [5, 24, 12, 12, 12, 12, 12, 12])

# ============================================================
# Лист 7: Инвестиции
# ============================================================
ws7 = wb.create_sheet("Инвестиции")
ws7.cell(1, 1, "Таблицы 8.21, 8.22 – Показатели эффективности инвестиций").font = title_font
ws7.merge_cells("A1:E1")
ws7.cell(1, 1).alignment = center

ws7.cell(3, 1, "Проект (ВК-650В)").font = bold
ws7.merge_cells("A3:E3")
hdr = ["T_ч/д, ч/д", "ЧДД за 10 лет, млн руб", "ИД", "ВНД, %", "T_ок, лет"]
put_row(ws7, 4, hdr)
style_header(ws7, 4, 5)
for i, Tch in enumerate([1, 2, 3, 4, 5], 1):
    inv = P["invest"][str(Tch)]
    tok = f"{inv['Tok']:.1f}" if inv['Tok'] != float('inf') else "> 10"
    put_row(ws7, 4 + i, [Tch, round(inv["NPV"]/1e6, 1),
                          round(inv["ID"], 2),
                          round(inv["IRR"]*100, 1), tok])

ws7.cell(11, 1, "Прототип (Arrius 2G1)").font = bold
ws7.merge_cells("A11:E11")
put_row(ws7, 12, hdr)
style_header(ws7, 12, 5)
for i, Tch in enumerate([1, 2, 3, 4, 5], 1):
    inv = T["invest"][str(Tch)]
    tok = f"{inv['Tok']:.1f}" if inv['Tok'] != float('inf') else "> 10"
    put_row(ws7, 12 + i, [Tch, round(inv["NPV"]/1e6, 1),
                          round(inv["ID"], 2),
                          round(inv["IRR"]*100, 1), tok])
set_widths(ws7, [14, 22, 10, 10, 12])

# ============================================================
# Лист 8: ЧДД по годам
# ============================================================
ws8 = wb.create_sheet("ЧДД по годам")
ws8.cell(1, 1, "Таблицы 8.19, 8.20 – Накопленный ЧДД по годам, млн руб").font = title_font
ws8.merge_cells("A1:G1")
ws8.cell(1, 1).alignment = center

Tch_list = [1, 2, 3, 4, 5]
hdr = ["№", "Год t"] + [f"{Tch} ч/д" for Tch in Tch_list]

ws8.cell(3, 1, "Проект (ВК-650В)").font = bold
ws8.merge_cells("A3:G3")
put_row(ws8, 4, hdr)
style_header(ws8, 4, 7)
for i, t in enumerate(range(0, 11), 1):
    row = [i, f"t = {t}" if t > 0 else "0 (покупка)"] + \
          [round(P["invest"][str(Tch)]["cum_npv"][t]/1e6, 1) for Tch in Tch_list]
    put_row(ws8, 4 + i, row, align="left")
    ws8.cell(4 + i, 1).alignment = center

ws8.cell(17, 1, "Прототип (Arrius 2G1)").font = bold
ws8.merge_cells("A17:G17")
put_row(ws8, 18, hdr)
style_header(ws8, 18, 7)
for i, t in enumerate(range(0, 11), 1):
    row = [i, f"t = {t}" if t > 0 else "0 (покупка)"] + \
          [round(T["invest"][str(Tch)]["cum_npv"][t]/1e6, 1) for Tch in Tch_list]
    put_row(ws8, 18 + i, row, align="left")
    ws8.cell(18 + i, 1).alignment = center
set_widths(ws8, [5, 12, 12, 12, 12, 12, 12])

wb.save(OUT)
print(f"Excel сохранён: {OUT}")
