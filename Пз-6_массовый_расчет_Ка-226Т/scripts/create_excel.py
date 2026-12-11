"""
Создание Excel-файла с расчётом параметров вертолёта Ка-226Т (модифицированный
для береговой охраны) по методике О.А. Завалова и Д.Д. Скулкова.

Структура файла повторяет пример расчёта (для Bell 407) с адаптацией под Ка-226Т.
"""

import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# Загрузка результатов расчёта
with open("/home/z/my-project/scripts/results.json", "r", encoding="utf-8") as f:
    data = json.load(f)

inp = data['input']
r = data['calc']
c = data['centering']
n_iter = data['n_iter']

# Создание книги
wb = Workbook()
wb.properties.creator = "Z.ai"
ws = wb.active
ws.title = "Расчёт Ка-226Т"

# Стили
title_font = Font(name='Times New Roman', size=12, bold=True)
header_font = Font(name='Times New Roman', size=11, bold=True)
normal_font = Font(name='Times New Roman', size=11)
bold_font = Font(name='Times New Roman', size=11, bold=True)
small_font = Font(name='Times New Roman', size=10)

header_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
section_fill = PatternFill(start_color="B4C6E7", end_color="B4C6E7", fill_type="solid")
result_fill = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")

thin_border = Border(
    left=Side(style='thin'),
    right=Side(style='thin'),
    top=Side(style='thin'),
    bottom=Side(style='thin')
)

center_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
left_align = Alignment(horizontal='left', vertical='center', wrap_text=True)
right_align = Alignment(horizontal='right', vertical='center')


def set_cell(coord, value, font=None, fill=None, alignment=None, border=False, number_format=None):
    cell = ws[coord]
    cell.value = value
    if font:
        cell.font = font
    if fill:
        cell.fill = fill
    if alignment:
        cell.alignment = alignment
    if border:
        cell.border = thin_border
    if number_format:
        cell.number_format = number_format
    return cell


# Ширина столбцов
ws.column_dimensions['A'].width = 50
ws.column_dimensions['B'].width = 18
ws.column_dimensions['C'].width = 18
ws.column_dimensions['D'].width = 16
ws.column_dimensions['E'].width = 16
ws.column_dimensions['F'].width = 16
ws.column_dimensions['G'].width = 16
ws.column_dimensions['H'].width = 16
ws.column_dimensions['I'].width = 14
ws.column_dimensions['J'].width = 14
ws.column_dimensions['K'].width = 14
ws.column_dimensions['L'].width = 14
ws.column_dimensions['M'].width = 14

row = 1

# Заголовок
set_cell(f'A{row}', 'РАСЧЁТ ПАРАМЕТРОВ ВЕРТОЛЁТА Ка-226Т (береговая охрана)', title_font, section_fill, center_align, True)
ws.merge_cells(f'A{row}:F{row}')
ws.row_dimensions[row].height = 30
row += 1
set_cell(f'A{row}', 'по методике О.А. Завалова и Д.Д. Скулкова', normal_font, None, center_align, True)
ws.merge_cells(f'A{row}:F{row}')
row += 1
set_cell(f'A{row}', 'Модификации: модернизированная САИСЦ, цельный (немодульный) фюзеляж', small_font, None, center_align, True)
ws.merge_cells(f'A{row}:F{row}')
row += 2

# ============================================================================
# ИСХОДНЫЕ ДАННЫЕ
# ============================================================================
set_cell(f'A{row}', 'ИСХОДНЫЕ ДАННЫЕ', header_font, header_fill, center_align, True)
ws.merge_cells(f'A{row}:F{row}')
row += 1
set_cell(f'A{row}', 'Параметр', header_font, header_fill, center_align, True)
set_cell(f'B{row}', 'Обозначение', header_font, header_fill, center_align, True)
set_cell(f'C{row}', 'Значение', header_font, header_fill, center_align, True)
set_cell(f'D{row}', 'Размерность', header_font, header_fill, center_align, True)
row += 1

input_data = [
    ("Масса платного груза (спасат. оборудов., сенсоры САИСЦ, лебёдка)", "m_гр", inp['m_gr'], "кг"),
    ("Число пассажиров", "n_пасс", inp['n_pass'], "чел"),
    ("Число членов экипажа", "n_эк", inp['n_ek'], "чел"),
    ("Масса одного члена экипажа", "m_эк1", inp['m_ek_1'], "кг"),
    ("Дальность полёта", "L", inp['L'], "км"),
    ("Удельная нагрузка на ометаемую НВ площадь", "p", inp['p'], "Па"),
    ("Эквивалентная вредная пластинка", "CxS", inp['CxS'], "м²"),
    ("Статический потолок", "H_ст", inp['H_stat'], "м"),
    ("Динамический потолок", "H_дин", inp['H_din'], "м"),
    ("Максимальная скорость полёта", "V_max", inp['V_max'], "км/ч"),
    ("Крейсерская скорость (старт. приближение)", "V_кр¹", inp['V_cr_1'], "км/ч"),
    ("Окружная скорость концов лопастей НВ", "ωR", inp['omega_R'], "м/с"),
    ("Относительный КПД несущего винта", "η0", inp['eta0'], "—"),
    ("Площадь горизонтальной проекции фюзеляжа", "S_ф", inp['S_f'], "м²"),
    ("Площадь горизонтального оперения", "S_го", inp['S_go'], "м²"),
    ("Площадь омываемой поверхности фюзеляжа", "S_ф.ом", inp['S_f_om'], "м²"),
    ("Число лопастей НВ", "z_л", inp['z_l'], "—"),
    ("Число лопастей РВ", "z_л.рв", inp['z_l_rv'], "—"),
    ("Число двигателей", "n", inp['n_dv'], "—"),
    ("Заполняемость НВ (статистическая)", "σ", inp['sigma_init'], "—"),
    ("Коэффициент массы фюзеляжа (цельный)", "w_ф", inp['w_f'], "—"),
]

for name, symb, val, dim in input_data:
    set_cell(f'A{row}', name, normal_font, None, left_align, True)
    set_cell(f'B{row}', symb, normal_font, None, center_align, True)
    set_cell(f'C{row}', val, normal_font, None, center_align, True)
    set_cell(f'D{row}', dim, normal_font, None, center_align, True)
    row += 1

row += 1

# ============================================================================
# РЕЗУЛЬТАТЫ РАСЧЁТА
# ============================================================================
set_cell(f'A{row}', 'РЕЗУЛЬТАТЫ РАСЧЁТА', header_font, header_fill, center_align, True)
ws.merge_cells(f'A{row}:F{row}')
row += 1

def write_section(title):
    global row
    set_cell(f'A{row}', title, header_font, section_fill, left_align, True)
    ws.merge_cells(f'A{row}:F{row}')
    row += 1

def write_result(label, formula_text, value, unit, num_fmt='0.0000'):
    global row
    set_cell(f'A{row}', label, normal_font, None, left_align, True)
    set_cell(f'B{row}', formula_text, small_font, None, left_align, True)
    set_cell(f'C{row}', value, bold_font, result_fill, center_align, True, num_fmt)
    set_cell(f'D{row}', unit, normal_font, None, center_align, True)
    row += 1

# 1. Взлётная масса первого приближения
write_section("1. Взлётная масса первого приближения")
write_result("Относительная масса пустого вертолёта (статистика)",
             "m_пуст/m0 = 0.48...0.6 → 0.5", 0.5, "—", '0.000')
write_result("Масса экипажа", f"m_эк = n_эк·m_эк1 = {inp['n_ek']}·{inp['m_ek_1']}",
             r['m_ek'], "кг", '0.00')
write_result("Взлётная масса I приближения",
             f"m0_I = (2·m_гр + m_эк)/(m_пуст/m0) = (2·{inp['m_gr']} + {r['m_ek']})/0.5",
             r['m0_I'], "кг", '0.00')

# 2. Относительные плотности
write_section("2. Относительные плотности воздуха на потолках")
write_result("Относительная плотность на ст. потолке",
             f"Δ_ст = (1 - H_ст/44.3)^4.256 = (1 - {inp['H_stat']/1000}/44.3)^4.256",
             r['Delta_stat'], "—", '0.000000')
write_result("Относительная плотность на дин. потолке",
             f"Δ_дин = (1 - H_дин/44.3)^4.256 = (1 - {inp['H_din']/1000}/44.3)^4.256",
             r['Delta_din'], "—", '0.000000')

# 3. Радиус НВ
write_section("3. Радиус несущего винта")
write_result("Радиус НВ",
             f"R = √(m0_I·g / (π·p)) = √({r['m0_I']:.2f}·9.81 / (π·{inp['p']}))",
             r['R'], "м", '0.0000')
write_result("Эквивалентная вредная пластинка (отн.)",
             f"S_э = CxS / (m0_I·g) = {inp['CxS']} / ({r['m0_I']:.2f}·9.81)",
             r['S_e'], "м²/Н", '0.000000E+00')

# 4. Экономические скорости
write_section("4. Экономические скорости у земли и на динамическом потолке")
write_result("Экономическая скорость у земли",
             "V_0эк = 164·[(1.09·p)/(ωR + 11.6·10⁶·S_э)]^(1/4)",
             r['V_0_ek'], "км/ч", '0.00')
write_result("Экономическая скорость на дин. потолке",
             "V_дин эк = 164·[(1.09·p)/((ωR + 11.6·10⁶·S_э·Δ_дин)·Δ_дин)]^(1/4)",
             r['V_din_ek'], "км/ч", '0.00')

# 5. Допускаемые C_T/σ
write_section("5. Допускаемые отношения C_T/σ")
write_result("Относительная макс. скорость",
             f"V_max отн = V_max / (3.6·ωR) = {inp['V_max']} / (3.6·{inp['omega_R']})",
             r['V_max_otn'], "—", '0.000000')
write_result("Относительная скорость на дин. потолке",
             f"V_дин отн = V_дин эк / (3.6·ωR)",
             r['V_din_otn'], "—", '0.000000')
write_result("Допускаемое C_T/σ для V_max",
             "(C_T/σ)_доп Vmax = 0.297 - 0.36·V_max отн",
             r['CT_sigma_V_max'], "—", '0.000000')
write_result("Допускаемое C_T/σ для дин. потолка",
             "(C_T/σ)_доп дин = 0.297 - 0.36·V_дин отн",
             r['CT_sigma_din'], "—", '0.000000')

# 6. Коэффициенты тяги
write_section("6. Коэффициенты тяги НВ")
write_result("Коэффициент тяги у земли",
             f"C_T0 = 1.63·p / ωR² = 1.63·{inp['p']} / {inp['omega_R']}²",
             r['CT_0'], "—", '0.000000')
write_result("Коэффициент тяги на дин. потолке",
             "C_T дин = 1.63·p / (ωR²·Δ_дин)",
             r['CT_din'], "—", '0.000000')

# 7. Заполнение НВ
write_section("7. Заполнение несущего винта")
write_result("Требуемое σ на V_max",
             "σ_Vmax = C_T0 / (C_T/σ)_доп Vmax",
             r['sigma_V_max'], "—", '0.000000')
write_result("Требуемое σ на дин. потолке",
             "σ_дин = C_T дин / (C_T/σ)_доп дин",
             r['sigma_din'], "—", '0.000000')
write_result("Требуемое σ (max)",
             "σ_треб = max(σ_Vmax, σ_дин)",
             r['sigma_required'], "—", '0.000000')
write_result("Принятое σ (статистическое)",
             "σ (для расчёта масс)",
             r['sigma'], "—", '0.000000')

# 8. Относительное увеличение тяги
write_section("8. Относительное увеличение тяги НВ")
write_result("Относительное увеличение тяги",
             f"T = 1 + (0.238·S_ф + 1.32·S_го) / (π·R²)",
             r['T_otn'], "—", '0.000000')

# 9. Удельные мощности
write_section("9. Удельные мощности для привода НВ")
write_result("Удельная мощность на ст. потолке",
             "N_H ст = (T^(3/2)·√p) / (1.566·η0·√Δ_ст)",
             r['N_H_st'], "кВт/Н", '0.0000')
write_result("Коэффициент индукции (V_max)",
             f"Iэ = 1.02 + 0.0004·V_max = 1.02 + 0.0004·{inp['V_max']}",
             r['I_e_Vmax'], "—", '0.0000')
write_result("Удельная мощность на V_max",
             "N_Vmax = 16.4·10⁻³·ωR·(1+7.08·10⁻⁸·V_max³) + 1.67·p·Iэ/V_max + 13.2·10⁻³·S_э·V_max³",
             r['N_Vmax'], "кВт/Н", '0.0000')
write_result("Удельная мощность на дин. потолке",
             "N_H дин = 16.4·10⁻³·ωR·(1+7.08·10⁻⁸·V_дин³) + 1.82·p/(V_дин·Δ_дин) + 13.2·10⁻³·S_э·V_дин³·Δ_дин",
             r['N_H_din'], "кВт/Н", '0.0000')
write_result("Удельная мощность для продолж. взлёта",
             "N_пр.взл = 16.4·10⁻³·ωR·(1+7.08·10⁻⁸·V_0эк³) + 1.82·p/V_0эк + 13.2·10⁻³·S_э·V_0эк³",
             r['N_pr_vzl'], "кВт/Н", '0.0000')

# 10. Приведённая мощность
write_section("10. Приведённая мощность двигательной установки")
write_result("Относительная мощность на ст. потолке",
             "N_H ст отн = 1 - 0.0695·H_ст/1000",
             r['N_H_st_otn'], "—", '0.000000')
write_result("Относительная мощность на дин. потолке",
             "N_H дин отн = 1 - 0.0965·H_дин/1000",
             r['N_H_din_otn'], "—", '0.000000')
write_result("Относительная мощность на V_max",
             "N_V max отн = 1 + 5.5·10⁻⁷·V_max²",
             r['N_V_max_otn'], "—", '0.000000')
write_result("Относительная мощность на V_дин",
             "N_V эк дин отн = 1 + 5.5·10⁻⁷·V_дин²",
             r['N_V_ek_din_otn'], "—", '0.000000')
write_result("Относительная мощность на V_0эк",
             "N_V 0эк отн = 1 + 5.5·10⁻⁷·V_0эк²",
             r['N_V_0_ek_otn'], "—", '0.000000')
write_result("Механический КПД (до 10 т)",
             "ξ0 = 0.85",
             r['xi_0'], "—", '0.000')
write_result("Коэффициент n/(n-1)",
             f"n/(n-1) = {inp['n_dv']}/({inp['n_dv']}-1)",
             r['n_factor'], "—", '0.000')
write_result("N/m0g ст прив",
             "N_H ст / (N_H ст отн · ξ0)",
             r['N_m0g_st'], "кВт/Н", '0.0000')
write_result("N/m0g V_max прив",
             "N_Vmax / (N_V max отн · 0.875)",
             r['N_m0g_Vmax'], "кВт/Н", '0.0000')
write_result("N/m0g дин прив",
             "N_H дин / (0.7785 · N_H дин отн · N_V эк дин отн)",
             r['N_m0g_din'], "кВт/Н", '0.0000')
write_result("N/m0g пр.взл прив",
             "(N_пр.взл / (0.865·N_V 0эк отн))·n/(n-1)",
             r['N_m0g_pr_vzl'], "кВт/Н", '0.0000')
write_result("N/m0g прив max",
             "max(N/m0g ст, V_max, дин, пр.взл)",
             r['N_m0g_pr_max'], "кВт/Н", '0.0000')
write_result("Приведённая мощность ДУ",
             f"N_прив = (N/m0g прив max)·m0_I·g",
             r['N_priv'], "Вт", '0.00')
write_result("Приведённая мощность ДУ",
             "N_прив / 1000",
             r['N_priv']/1000, "кВт", '0.00')
write_result("Приведённая мощность ДУ",
             "N_прив / 735.5",
             r['N_priv']/735.5, "л.с.", '0.00')
write_result("Мощность на 1 двигатель",
             f"N_прив / n = N_прив / {inp['n_dv']}",
             r['N_priv']/inp['n_dv']/1000, "кВт", '0.00')

# 11. Крейсерская скорость
write_section("11. Крейсерская скорость полёта")
write_result("V_кр I (стартовое приближение)", "—",
             r['V_cr_I'], "км/ч", '0.00')
write_result("Iэ(V_кр)",
             f"Iэ = 1.02 + 0.0004·V_кр I = 1.02 + 0.0004·{r['V_cr_I']}",
             r['I_e_cr'], "—", '0.0000')
write_result("N_V кр отн",
             "N_V кр отн = 1 + 5.5·10⁻⁷·V_кр²",
             r['N_V_cr_otn'], "—", '0.000000')
write_result("Удельная мощность на крейсерской",
             "N_кр = 0.72·N_V кр отн·(N/m0g V_max прив)",
             r['N_cr'], "кВт/Н", '0.0000')
write_result("V_кр II (второе приближение)",
             "V_кр II = [(N_кр - 16.4·10⁻³·ωR - 1.67·p·Iэ/V_кр I) / (11.51·10⁻¹⁰·ωR + 13.2·10⁻³·S_э)]^(1/3)",
             r['V_cr_II'], "км/ч", '0.00')
write_result("Расхождение V_кр",
             "ΔV = (V_кр II - V_кр I)/V_кр I · 100",
             r['diff_cr'], "%", '0.00')
write_result("Принятая V_кр", "V_кр = V_кр II",
             r['V_cr'], "км/ч", '0.00')

# 12. Удельный расход топлива
write_section("12. Удельный расход топлива")
write_result("C_N", "C_N = 1.075",
             r['C_N'], "—", '0.000')
write_result("C_V", "C_V = 1 - 3·10⁻⁷·V_кр²",
             r['C_V'], "—", '0.000000')
write_result("C_взл", "C_взл = 3.38·10⁻³ / N_прив^0.167",
             r['C_vzl'], "кг/(Вт·ч)", '0.000000E+00')
write_result("Удельный расход топлива",
             "C_e = C_N · C_V · C_взл",
             r['C_e'], "кг/(Вт·ч)", '0.000000E+00')

# 13. Масса топлива
write_section("13. Масса топлива")
write_result("Масса полного запаса топлива",
             "m_т = C_e·N_кр·(L/V_кр + 0.33)·m0_I·g",
             r['m_t'], "кг", '0.00')

# 14. Массы агрегатов
write_section("14. Массы агрегатов")
write_result("λ НВ", f"λ = z_л / (π·σ) = {inp['z_l']} / (π·{r['sigma']:.4f})",
             r['lam'], "—", '0.0000')
write_result("Масса лопастей НВ",
             "m_л = 90.76·(σ·R^2.7) / λ^0.7",
             r['m_l_nv'], "кг", '0.00')
write_result("Центробежная сила на втулке",
             "N_цб = (m_л·ωR²) / (2000·z_л·R)",
             r['N_cb'], "кН", '0.0000')
write_result("Масса втулки НВ",
             "m_вт = 0.0527·(1+0.05·(z_л-4))·z_л·N_цб^1.35",
             r['m_vt_nv'], "кг", '0.00')
write_result("Масса системы бустерного управления",
             "m_б.упр = 13.2·z_л·R³/λ²",
             r['m_b_upr'], "кг", '0.00')
write_result("Масса системы ручного управления",
             "m_р.у. = 25·R",
             r['m_r_u'], "кг", '0.00')
write_result("Угловая скорость НВ",
             "ω_нв = ωR/R",
             r['omega_nv'], "1/с", '0.0000')
write_result("Крутящий момент на валу НВ",
             "M_кр нв = N_прив·ξ0 / ω_нв",
             r['M_kr_nv'], "Н·м", '0.00')
write_result("Масса главного редуктора",
             "m_гл.р. = 0.0748·M_кр нв^0.8",
             r['m_gl_r'], "кг", '0.00')
write_result("Радиус РВ", "R_рв = R·0.16",
             r['R_rv'], "м", '0.0000')
write_result("Расстояние между осями НВ и РВ",
             "L_рв = R + R_рв + 0.2",
             r['L_rv'], "м", '0.0000')
write_result("Тяга РВ", "T_рв = (M_кр нв / L_рв)·1.25",
             r['T_rv'], "Н", '0.00')
write_result("Мощность РВ", "N_рв = T_рв^(3/2) / (2.78·η0·R_рв)",
             r['N_rv'], "Вт", '0.00')
write_result("Угловая скорость РВ", "ω_рв = ωR/R_рв",
             r['omega_rv'], "1/с", '0.0000')
write_result("Крутящий момент на валу РВ", "M_кр рв = N_рв/ω_рв",
             r['M_kr_rv'], "Н·м", '0.00')
write_result("Крутящий момент трансмиссионного вала", "M_в = N_рв/ω_в, ω_в=314 1/с",
             r['M_v'], "Н·м", '0.00')
write_result("Масса трансмиссионного вала",
             "m_пр.р. = 0.0318·L_рв·M_в^(2/3)",
             r['m_pr_r'], "кг", '0.00')
write_result("Масса хвостового редуктора",
             "m_хв.р. = 0.105·M_кр рв^0.8",
             r['m_hv_r'], "кг", '0.00')
write_result("Коэффициент тяги РВ",
             "C_T рв = 0.563·T_рв / (ω_рв²·R_рв²)",
             r['CT_rv'], "—", '0.000000')
write_result("Заполнение РВ",
             "σ_рв = C_T рв / (C_T/σ)_доп Vmax",
             r['sigma_rv'], "—", '0.000000')
write_result("λ РВ", f"λ_рв = z_л.рв / (π·σ_рв) = {inp['z_l_rv']} / (π·{r['sigma_rv']:.4f})",
             r['lam_rv'], "—", '0.0000')
write_result("Масса лопастей РВ",
             "m_л рв = 90.76·(σ_рв·R_рв^2.7) / λ_рв^0.7",
             r['m_l_rv'], "кг", '0.00')
write_result("Масса втулки РВ",
             "m_вт рв = 0.0527·(1+0.05·(z_л.рв-4))·z_л.рв·N_цб^1.35",
             r['m_vt_rv'], "кг", '0.00')
write_result("Удельная масса двигателя",
             "γ_дв = 5.4·10⁻⁵ + 0.01/N_прив^0.3",
             r['gamma_dv'], "—", '0.000000E+00')
write_result("Масса двигательной установки",
             "m_дв.уст. = γ_дв·N_прив",
             r['m_dv_ust'], "кг", '0.00')
write_result("Масса топливной системы",
             "m_т.с. = 0.09·m_т",
             r['m_t_s'], "кг", '0.00')
write_result("Масса фюзеляжа (по Тищенко, цельный)",
             f"m_ф = 0.0981·w_ф·m0_I + 0.075·m_гр = 0.0981·{inp['w_f']}·{r['m0_I']:.2f} + 0.075·{inp['m_gr']}",
             r['m_f'], "кг", '0.00')
write_result("Масса шасси",
             "m_ш = 0.02·m0_I",
             r['m_sh'], "кг", '0.00')
write_result("Масса электрооборудования",
             "m_эл.об. = 37·L_рв + 13·R²·σ",
             r['m_el_ob'], "кг", '0.00')
write_result("Масса прочего оборудования",
             "m_пр.об. = 2·m0_I^0.6",
             r['m_pr_ob'], "кг", '0.00')

# 15. Масса пустого и взлётная масса II
write_section("15. Масса пустого вертолёта и взлётная масса II приближения")
write_result("Масса пустого вертолёта",
             "m_пуст = Σ m_i (по всем агрегатам)",
             r['m_pust'], "кг", '0.00')
write_result("Взлётная масса II приближения",
             f"m0_II = m_пуст + m_т + m_гр + m_эк = {r['m_pust']:.2f} + {r['m_t']:.2f} + {inp['m_gr']} + {r['m_ek']}",
             r['m0_II'], "кг", '0.00')
write_result("Расхождение m0",
             "Δm0 = (m0_II - m0_I)/m0_I · 100",
             r['diff_m0'], "%", '0.00')
write_result("Число итераций", "—",
             n_iter, "—", '0')

row += 1

# ============================================================================
# ЦЕНТРОВКА
# ============================================================================
set_cell(f'A{row}', 'ЦЕНТРОВКА ВЕРТОЛЁТА', header_font, header_fill, center_align, True)
ws.merge_cells(f'A{row}:F{row}')
row += 1
set_cell(f'A{row}', f'кэф = 15.5502·(R/R_Bell407) = {c["kef"]:.4f}', normal_font, None, left_align, True)
ws.merge_cells(f'A{row}:F{row}')
row += 2

# Таблица 3: Стоянка пустого вертолёта
set_cell(f'A{row}', 'Таблица 3 - Центровочная ведомость для случая стоянки пустого вертолёта', header_font, section_fill, left_align, True)
ws.merge_cells(f'A{row}:F{row}')
row += 1

headers = ['Наименование агрегата', 'Масса, кг', 'X, м', 'M_x, кг·м', 'Y, м', 'M_y, кг·м']
for i, h in enumerate(headers):
    set_cell(f'{get_column_letter(i+1)}{row}', h, header_font, header_fill, center_align, True)
row += 1

for entry in c['empty_table']:
    name, m_i, x_i, Mx_i, y_i, My_i = entry
    set_cell(f'A{row}', name, normal_font, None, left_align, True)
    set_cell(f'B{row}', m_i, normal_font, None, center_align, True, '0.00')
    set_cell(f'C{row}', x_i, normal_font, None, center_align, True, '0.0000')
    set_cell(f'D{row}', Mx_i, normal_font, None, center_align, True, '0.0000')
    set_cell(f'E{row}', y_i, normal_font, None, center_align, True, '0.0000')
    set_cell(f'F{row}', My_i, normal_font, None, center_align, True, '0.0000')
    row += 1

# Сумма
set_cell(f'A{row}', 'Сумма', bold_font, result_fill, left_align, True)
set_cell(f'B{row}', c['total_m_empty'], bold_font, result_fill, center_align, True, '0.00')
set_cell(f'C{row}', '', bold_font, result_fill, center_align, True)
set_cell(f'D{row}', c['total_Mx_empty'], bold_font, result_fill, center_align, True, '0.0000')
set_cell(f'E{row}', '', bold_font, result_fill, center_align, True)
set_cell(f'F{row}', c['total_My_empty'], bold_font, result_fill, center_align, True, '0.0000')
row += 1

# ЦМ пустого
set_cell(f'A{row}', 'Координаты ЦМ пустого:', bold_font, None, left_align, True)
ws.merge_cells(f'A{row}:B{row}')
set_cell(f'C{row}', f'x = {c["x_cm_empty"]:.4f} м', bold_font, result_fill, center_align, True)
set_cell(f'D{row}', f'y = {c["y_cm_empty"]:.4f} м', bold_font, result_fill, center_align, True)
set_cell(f'E{row}', f'φ = {c["phi_empty"]:.2f}°', bold_font, result_fill, center_align, True)
ws.merge_cells(f'E{row}:F{row}')
row += 2

# Таблица 4: Посадка с 5% топлива
set_cell(f'A{row}', 'Таблица 4 - Центровочная ведомость для случая посадки с 5% топлива', header_font, section_fill, left_align, True)
ws.merge_cells(f'A{row}:F{row}')
row += 1

for i, h in enumerate(headers):
    set_cell(f'{get_column_letter(i+1)}{row}', h, header_font, header_fill, center_align, True)
row += 1

# Масса пустого
set_cell(f'A{row}', 'Масса пустого вертолёта', normal_font, None, left_align, True)
set_cell(f'B{row}', c['total_m_empty'], normal_font, None, center_align, True, '0.00')
set_cell(f'C{row}', '—', normal_font, None, center_align, True)
set_cell(f'D{row}', c['total_Mx_empty'], normal_font, None, center_align, True, '0.0000')
set_cell(f'E{row}', '—', normal_font, None, center_align, True)
set_cell(f'F{row}', c['total_My_empty'], normal_font, None, center_align, True, '0.0000')
row += 1

# Экипаж
set_cell(f'A{row}', 'Экипаж', normal_font, None, left_align, True)
set_cell(f'B{row}', r['m_ek'], normal_font, None, center_align, True, '0.00')
set_cell(f'C{row}', c['x_crew'], normal_font, None, center_align, True, '0.0000')
set_cell(f'D{row}', r['m_ek'] * c['x_crew'], normal_font, None, center_align, True, '0.0000')
set_cell(f'E{row}', c['y_crew'], normal_font, None, center_align, True, '0.0000')
set_cell(f'F{row}', r['m_ek'] * c['y_crew'], normal_font, None, center_align, True, '0.0000')
row += 1

# Топливо 5%
set_cell(f'A{row}', 'Топливо (5%)', normal_font, None, left_align, True)
set_cell(f'B{row}', c['m_t_5'], normal_font, None, center_align, True, '0.00')
set_cell(f'C{row}', c['x_fuel'], normal_font, None, center_align, True, '0.0000')
set_cell(f'D{row}', c['m_t_5'] * c['x_fuel'], normal_font, None, center_align, True, '0.0000')
set_cell(f'E{row}', c['y_fuel_5'], normal_font, None, center_align, True, '0.0000')
set_cell(f'F{row}', c['m_t_5'] * c['y_fuel_5'], normal_font, None, center_align, True, '0.0000')
row += 1

# Груз
set_cell(f'A{row}', 'Груз (спасат. оборудование)', normal_font, None, left_align, True)
set_cell(f'B{row}', inp['m_gr'], normal_font, None, center_align, True, '0.00')
set_cell(f'C{row}', c['x_cargo'], normal_font, None, center_align, True, '0.0000')
set_cell(f'D{row}', inp['m_gr'] * c['x_cargo'], normal_font, None, center_align, True, '0.0000')
set_cell(f'E{row}', c['y_cargo'], normal_font, None, center_align, True, '0.0000')
set_cell(f'F{row}', inp['m_gr'] * c['y_cargo'], normal_font, None, center_align, True, '0.0000')
row += 1

# Сумма
set_cell(f'A{row}', 'Сумма', bold_font, result_fill, left_align, True)
set_cell(f'B{row}', c['m_land'], bold_font, result_fill, center_align, True, '0.00')
set_cell(f'C{row}', '', bold_font, result_fill, center_align, True)
set_cell(f'D{row}', c['Mx_land'], bold_font, result_fill, center_align, True, '0.0000')
set_cell(f'E{row}', '', bold_font, result_fill, center_align, True)
set_cell(f'F{row}', c['My_land'], bold_font, result_fill, center_align, True, '0.0000')
row += 1

# ЦМ
set_cell(f'A{row}', 'Координаты ЦМ:', bold_font, None, left_align, True)
ws.merge_cells(f'A{row}:B{row}')
set_cell(f'C{row}', f'x = {c["x_cm_land"]:.4f} м', bold_font, result_fill, center_align, True)
set_cell(f'D{row}', f'y = {c["y_cm_land"]:.4f} м', bold_font, result_fill, center_align, True)
set_cell(f'E{row}', f'φ = {c["phi_land"]:.2f}°', bold_font, result_fill, center_align, True)
ws.merge_cells(f'E{row}:F{row}')
row += 2

# Таблица 5: Взлёт с макс. нагрузкой
set_cell(f'A{row}', 'Таблица 5 - Центровочная ведомость для случая взлёта с максимальной нагрузкой', header_font, section_fill, left_align, True)
ws.merge_cells(f'A{row}:F{row}')
row += 1

for i, h in enumerate(headers):
    set_cell(f'{get_column_letter(i+1)}{row}', h, header_font, header_fill, center_align, True)
row += 1

# Масса пустого
set_cell(f'A{row}', 'Масса пустого вертолёта', normal_font, None, left_align, True)
set_cell(f'B{row}', c['total_m_empty'], normal_font, None, center_align, True, '0.00')
set_cell(f'C{row}', '—', normal_font, None, center_align, True)
set_cell(f'D{row}', c['total_Mx_empty'], normal_font, None, center_align, True, '0.0000')
set_cell(f'E{row}', '—', normal_font, None, center_align, True)
set_cell(f'F{row}', c['total_My_empty'], normal_font, None, center_align, True, '0.0000')
row += 1

# Экипаж
set_cell(f'A{row}', 'Экипаж', normal_font, None, left_align, True)
set_cell(f'B{row}', r['m_ek'], normal_font, None, center_align, True, '0.00')
set_cell(f'C{row}', c['x_crew'], normal_font, None, center_align, True, '0.0000')
set_cell(f'D{row}', r['m_ek'] * c['x_crew'], normal_font, None, center_align, True, '0.0000')
set_cell(f'E{row}', c['y_crew'], normal_font, None, center_align, True, '0.0000')
set_cell(f'F{row}', r['m_ek'] * c['y_crew'], normal_font, None, center_align, True, '0.0000')
row += 1

# Топливо 100%
set_cell(f'A{row}', 'Топливо (100%)', normal_font, None, left_align, True)
set_cell(f'B{row}', r['m_t'], normal_font, None, center_align, True, '0.00')
set_cell(f'C{row}', c['x_fuel'], normal_font, None, center_align, True, '0.0000')
set_cell(f'D{row}', r['m_t'] * c['x_fuel'], normal_font, None, center_align, True, '0.0000')
set_cell(f'E{row}', c['y_fuel_100'], normal_font, None, center_align, True, '0.0000')
set_cell(f'F{row}', r['m_t'] * c['y_fuel_100'], normal_font, None, center_align, True, '0.0000')
row += 1

# Груз
set_cell(f'A{row}', 'Груз (спасат. оборудование)', normal_font, None, left_align, True)
set_cell(f'B{row}', inp['m_gr'], normal_font, None, center_align, True, '0.00')
set_cell(f'C{row}', c['x_cargo'], normal_font, None, center_align, True, '0.0000')
set_cell(f'D{row}', inp['m_gr'] * c['x_cargo'], normal_font, None, center_align, True, '0.0000')
set_cell(f'E{row}', c['y_cargo'], normal_font, None, center_align, True, '0.0000')
set_cell(f'F{row}', inp['m_gr'] * c['y_cargo'], normal_font, None, center_align, True, '0.0000')
row += 1

# Сумма
set_cell(f'A{row}', 'Сумма', bold_font, result_fill, left_align, True)
set_cell(f'B{row}', c['m_takeoff'], bold_font, result_fill, center_align, True, '0.00')
set_cell(f'C{row}', '', bold_font, result_fill, center_align, True)
set_cell(f'D{row}', c['Mx_takeoff'], bold_font, result_fill, center_align, True, '0.0000')
set_cell(f'E{row}', '', bold_font, result_fill, center_align, True)
set_cell(f'F{row}', c['My_takeoff'], bold_font, result_fill, center_align, True, '0.0000')
row += 1

# ЦМ
set_cell(f'A{row}', 'Координаты ЦМ:', bold_font, None, left_align, True)
ws.merge_cells(f'A{row}:B{row}')
set_cell(f'C{row}', f'x = {c["x_cm_takeoff"]:.4f} м', bold_font, result_fill, center_align, True)
set_cell(f'D{row}', f'y = {c["y_cm_takeoff"]:.4f} м', bold_font, result_fill, center_align, True)
set_cell(f'E{row}', f'φ = {c["phi_takeoff"]:.2f}°', bold_font, result_fill, center_align, True)
ws.merge_cells(f'E{row}:F{row}')
row += 2

# Таблица 6: Сводная таблица центровок
set_cell(f'A{row}', 'Таблица 6 - Координаты центра масс вертолёта', header_font, section_fill, left_align, True)
ws.merge_cells(f'A{row}:F{row}')
row += 1

for i, h in enumerate(['Полётный случай', 'x_цм, м', 'y_цм, м', 'φ_цм, °', '', '']):
    set_cell(f'{get_column_letter(i+1)}{row}', h, header_font, header_fill, center_align, True)
row += 1

cases = [
    ('Пустой вертолёт', c['x_cm_empty'], c['y_cm_empty'], c['phi_empty']),
    ('Посадка с 5% топлива', c['x_cm_land'], c['y_cm_land'], c['phi_land']),
    ('Взлёт с макс. нагрузкой', c['x_cm_takeoff'], c['y_cm_takeoff'], c['phi_takeoff']),
]
for case_name, x, y, phi in cases:
    set_cell(f'A{row}', case_name, normal_font, None, left_align, True)
    set_cell(f'B{row}', x, bold_font, result_fill, center_align, True, '0.0000')
    set_cell(f'C{row}', y, bold_font, result_fill, center_align, True, '0.0000')
    set_cell(f'D{row}', phi, bold_font, result_fill, center_align, True, '0.00')
    row += 1

row += 2

# Итоговая сводка
set_cell(f'A{row}', 'ИТОГОВАЯ СВОДКА ОСНОВНЫХ ПАРАМЕТРОВ', header_font, header_fill, center_align, True)
ws.merge_cells(f'A{row}:F{row}')
row += 1

summary = [
    ("Взлётная масса I приближения", r['m0_I'], "кг", '0.00'),
    ("Взлётная масса II приближения", r['m0_II'], "кг", '0.00'),
    ("Расхождение итераций", r['diff_m0'], "%", '0.00'),
    ("Число итераций", n_iter, "—", '0'),
    ("Масса пустого вертолёта", r['m_pust'], "кг", '0.00'),
    ("Радиус НВ", r['R'], "м", '0.0000'),
    ("Диаметр НВ", 2*r['R'], "м", '0.0000'),
    ("Заполнение НВ (статистическое)", r['sigma'], "—", '0.000000'),
    ("Заполнение НВ (требуемое)", r['sigma_required'], "—", '0.000000'),
    ("Приведённая мощность ДУ", r['N_priv']/1000, "кВт", '0.00'),
    ("Приведённая мощность ДУ", r['N_priv']/735.5, "л.с.", '0.00'),
    ("Мощность на 1 двигатель", r['N_priv']/inp['n_dv']/1000, "кВт", '0.00'),
    ("Крейсерская скорость", r['V_cr'], "км/ч", '0.00'),
    ("Масса топлива", r['m_t'], "кг", '0.00'),
    ("Радиус РВ", r['R_rv'], "м", '0.0000'),
    ("Расстояние НВ-РВ", r['L_rv'], "м", '0.0000'),
]
for label, val, unit, fmt in summary:
    set_cell(f'A{row}', label, normal_font, None, left_align, True)
    ws.merge_cells(f'A{row}:B{row}')
    set_cell(f'C{row}', val, bold_font, result_fill, center_align, True, fmt)
    set_cell(f'D{row}', unit, normal_font, None, center_align, True)
    ws.merge_cells(f'D{row}:F{row}')
    row += 1

# Сохранение
output_path = "/home/z/my-project/download/Расчёт_Ка-226Т_БО.xlsx"
wb.save(output_path)
print(f"Excel файл создан: {output_path}")
print(f"Всего строк: {row}")
