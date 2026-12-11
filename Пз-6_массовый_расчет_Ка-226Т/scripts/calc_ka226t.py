"""
Расчёт параметров вертолёта Ка-226Т (модифицированный для береговой охраны)
по методике О.А. Завалова и Д.Д. Скулкова.

Модификации:
- Модернизированная САИСЦ (система автоматизированного информационно-связного комплекса)
- Цельный (немодульный) фюзеляж

Методика предназначена для одновинтовых вертолётов. Ка-226Т имеет соосную схему,
однако в рамках дипломного проектирования для применения указанной методики расчёт
выполнен в рамках одновинтовой схемы как приближение.
"""

import math
import json

g = 9.81  # Ускорение свободного падения, м/с²

# ============================================================================
# 1. ИСХОДНЫЕ ДАННЫЕ (выбраны автором для модифицированного Ка-226Т БО)
# ============================================================================

# Массовые и геометрические характеристики
m_gr = 800        # Масса платного груза, кг (спасательное оборудование, лебёдка, сенсоры САИСЦ)
n_pass = 4        # Число пассажиров
n_ek = 2          # Число членов экипажа (пилот + бортовой оператор)
m_ek_1 = 85       # Масса одного члена экипажа, кг
L = 600           # Дальность полёта, км
p = 320           # Удельная нагрузка на ометаемую НВ площадь, Па
CxS = 1.5         # Эквивалентная вредная пластинка, м²
H_stat = 3500     # Статический потолок, м
H_din = 5500      # Динамический потолок, м
V_max = 220       # Максимальная скорость, км/ч
V_cr_1 = 215      # Крейсерская скорость (стартовое приближение), км/ч
omega_R = 200     # Окружная скорость концов лопастей НВ, м/с
eta0 = 0.76       # Относительный КПД несущего винта
S_f = 11.0        # Площадь горизонтальной проекции фюзеляжа, м²
S_go = 1.2        # Площадь горизонтального оперения, м²
S_f_om = 36.0     # Площадь омываемой поверхности фюзеляжа, м²
z_l = 4           # Число лопастей НВ (для расчёта по одновинтовой схеме)
z_l_rv = 2        # Число лопастей РВ
n_dv = 2          # Число двигателей
sigma_init = 0.065  # Заполняемость НВ (статистическое значение, для расчёта масс)

# Коэффициент массы фюзеляжа (Тищенко):
# Для цельного (немодульного) фюзеляжа w_ф = 1.06
w_f = 1.06


def calc_iteration(m0_I, sigma_use):
    """Выполняет одну итерацию расчёта параметров вертолёта.
    Возвращает словарь со всеми результатами.
    """
    r = {}
    r['m0_I'] = m0_I
    r['sigma_init'] = sigma_use
    
    # Относительные плотности воздуха
    r['Delta_stat'] = (1 - (H_stat / 1000) / 44.3) ** 4.256
    r['Delta_din'] = (1 - (H_din / 1000) / 44.3) ** 4.256
    
    # Радиус НВ
    r['R'] = math.sqrt((m0_I * g) / (math.pi * p))
    r['S_e'] = CxS / (m0_I * g)
    
    # Экономические скорости
    r['V_0_ek'] = 164 * ((1.09 * p) / (omega_R + 11.6e6 * r['S_e'])) ** 0.25
    r['V_din_ek'] = 164 * ((1.09 * p) / ((omega_R + 11.6e6 * r['S_e'] * r['Delta_din']) * r['Delta_din'])) ** 0.25
    
    # Относительные скорости
    r['V_max_otn'] = V_max / 3.6 / omega_R
    r['V_din_otn'] = r['V_din_ek'] / 3.6 / omega_R
    
    # Допускаемые C_T/σ
    r['CT_sigma_V_max'] = 0.297 - 0.36 * r['V_max_otn']
    r['CT_sigma_din'] = 0.297 - 0.36 * r['V_din_otn']
    
    # Коэффициенты тяги НВ
    r['CT_0'] = 1.63 * p / (omega_R ** 2)
    r['CT_din'] = 1.63 * p / (omega_R ** 2 * r['Delta_din'])
    
    # Требуемые коэффициенты заполнения
    r['sigma_V_max'] = r['CT_0'] / r['CT_sigma_V_max']
    r['sigma_din'] = r['CT_din'] / r['CT_sigma_din']
    r['sigma_required'] = max(r['sigma_V_max'], r['sigma_din'])
    # Используем статистическое значение sigma_init для расчёта масс (по методике)
    r['sigma'] = sigma_use
    
    # Относительное увеличение тяги
    r['T_otn'] = 1 + (0.238 * S_f + 1.32 * S_go) / (math.pi * r['R'] ** 2)
    
    # Удельные мощности
    r['N_H_st'] = (r['T_otn'] ** 1.5) * math.sqrt(p) / (1.566 * eta0 * math.sqrt(r['Delta_stat']))
    r['I_e_Vmax'] = 1.02 + 0.0004 * V_max
    r['N_Vmax'] = (16.4e-3 * omega_R * (1 + 7.08e-8 * V_max ** 3)
                   + 1.67 * (p * r['I_e_Vmax']) / V_max
                   + 13.2e-3 * r['S_e'] * V_max ** 3)
    r['N_H_din'] = (16.4e-3 * omega_R * (1 + 7.08e-8 * r['V_din_ek'] ** 3)
                    + 1.82 * p / (r['V_din_ek'] * r['Delta_din'])
                    + 13.2e-3 * r['S_e'] * r['V_din_ek'] ** 3 * r['Delta_din'])
    r['N_pr_vzl'] = (16.4e-3 * omega_R * (1 + 7.08e-8 * r['V_0_ek'] ** 3)
                     + 1.82 * p / r['V_0_ek']
                     + 13.2e-3 * r['S_e'] * r['V_0_ek'] ** 3)
    
    # Относительные мощности
    r['N_H_st_otn'] = 1 - 0.0695 * H_stat / 1000
    r['N_H_din_otn'] = 1 - 0.0965 * H_din / 1000
    r['N_V_max_otn'] = 1 + 5.5e-7 * V_max ** 2
    r['N_V_ek_din_otn'] = 1 + 5.5e-7 * r['V_din_ek'] ** 2
    r['N_V_0_ek_otn'] = 1 + 5.5e-7 * r['V_0_ek'] ** 2
    
    r['xi_0'] = 0.85
    n_factor = n_dv / (n_dv - 1) if n_dv > 1 else 1
    r['n_factor'] = n_factor
    
    # Приведённые удельные мощности
    r['N_m0g_st'] = r['N_H_st'] / (r['N_H_st_otn'] * r['xi_0'])
    r['N_m0g_Vmax'] = r['N_Vmax'] / (r['N_V_max_otn'] * 0.875)
    r['N_m0g_din'] = r['N_H_din'] / (0.7785 * r['N_H_din_otn'] * r['N_V_ek_din_otn'])
    r['N_m0g_pr_vzl'] = (r['N_pr_vzl'] / (0.865 * r['N_V_0_ek_otn'])) * n_factor
    r['N_m0g_pr_max'] = max(r['N_m0g_st'], r['N_m0g_Vmax'], r['N_m0g_din'], r['N_m0g_pr_vzl'])
    
    # Приведённая мощность
    r['N_priv'] = r['N_m0g_pr_max'] * m0_I * g  # Вт
    
    # Крейсерская скорость (итерация)
    r['V_cr_I'] = V_cr_1
    r['I_e_cr'] = 1.02 + 0.0004 * r['V_cr_I']
    r['N_V_cr_otn'] = 1 + 5.5e-7 * r['V_cr_I'] ** 2
    r['N_cr'] = 0.72 * r['N_V_cr_otn'] * r['N_m0g_Vmax']
    r['V_cr_II'] = ((r['N_cr'] - 16.4e-3 * omega_R - 1.67 * p * r['I_e_cr'] / r['V_cr_I']) /
                    (11.51e-10 * omega_R + 13.2e-3 * r['S_e'])) ** (1/3)
    r['diff_cr'] = (r['V_cr_II'] - r['V_cr_I']) / r['V_cr_I'] * 100
    r['V_cr'] = r['V_cr_II']
    
    # Удельный расход топлива
    r['C_N'] = 1.075
    r['C_V'] = 1 - 3e-7 * r['V_cr'] ** 2
    r['C_vzl'] = 3.38e-3 / (r['N_priv'] ** 0.167)
    r['C_e'] = r['C_N'] * r['C_V'] * r['C_vzl']
    
    # Масса топлива
    r['m_t'] = r['C_e'] * r['N_cr'] * (L / r['V_cr'] + 0.33) * m0_I * g
    
    # Массы агрегатов
    r['lam'] = z_l / (math.pi * sigma_use)
    r['m_l_nv'] = 90.76 * (sigma_use * r['R'] ** 2.7) / (r['lam'] ** 0.7)
    r['N_cb'] = (r['m_l_nv'] * omega_R ** 2) / (2000 * z_l * r['R'])  # кН
    r['m_vt_nv'] = 0.0527 * (1 + 0.05 * (z_l - 4)) * z_l * r['N_cb'] ** 1.35
    r['m_b_upr'] = 13.2 * z_l * r['R'] ** 3 / r['lam'] ** 2
    r['m_r_u'] = 25 * r['R']
    r['omega_nv'] = omega_R / r['R']
    r['M_kr_nv'] = (r['N_priv'] * r['xi_0']) / r['omega_nv']
    r['m_gl_r'] = 0.0748 * r['M_kr_nv'] ** 0.8
    r['R_rv'] = r['R'] * 0.16
    r['L_rv'] = r['R'] + r['R_rv'] + 0.2
    r['T_rv'] = (r['M_kr_nv'] / r['L_rv']) * 1.25
    r['N_rv'] = r['T_rv'] ** 1.5 / (2.78 * eta0 * r['R_rv'])
    r['omega_rv'] = omega_R / r['R_rv']
    r['M_kr_rv'] = r['N_rv'] / r['omega_rv']
    r['omega_v'] = 314
    r['M_v'] = r['N_rv'] / r['omega_v']
    r['m_pr_r'] = 0.0318 * r['L_rv'] * r['M_v'] ** (2/3)
    r['m_hv_r'] = 0.105 * r['M_kr_rv'] ** 0.8
    r['CT_rv'] = (0.563 * r['T_rv']) / (r['omega_rv'] ** 2 * r['R_rv'] ** 2)
    r['sigma_rv'] = r['CT_rv'] / r['CT_sigma_V_max']
    r['lam_rv'] = z_l_rv / (math.pi * r['sigma_rv'])
    r['m_l_rv'] = 90.76 * (r['sigma_rv'] * r['R_rv'] ** 2.7) / (r['lam_rv'] ** 0.7)
    r['m_vt_rv'] = 0.0527 * (1 + 0.05 * (z_l_rv - 4)) * z_l_rv * r['N_cb'] ** 1.35
    r['gamma_dv'] = 5.4e-5 + 0.01 / r['N_priv'] ** 0.3
    r['m_dv_ust'] = r['gamma_dv'] * r['N_priv']
    r['m_t_s'] = 0.09 * r['m_t']
    r['m_f'] = 0.0981 * w_f * m0_I + 0.075 * m_gr
    r['m_sh'] = 0.02 * m0_I
    r['m_el_ob'] = 37 * r['L_rv'] + 13 * r['R'] ** 2 * sigma_use
    r['m_pr_ob'] = 2 * m0_I ** 0.6
    
    # Масса пустого
    r['m_pust'] = (r['m_l_nv'] + r['m_vt_nv'] + r['m_b_upr'] + r['m_r_u'] + r['m_gl_r'] +
                   r['m_pr_r'] + r['m_hv_r'] + r['m_l_rv'] + r['m_vt_rv'] + r['m_dv_ust'] +
                   r['m_t_s'] + r['m_f'] + r['m_sh'] + r['m_el_ob'] + r['m_pr_ob'])
    
    # Взлётная масса 2-го приближения
    r['m_ek'] = n_ek * m_ek_1
    r['m0_II'] = r['m_pust'] + r['m_t'] + m_gr + r['m_ek']
    r['diff_m0'] = (r['m0_II'] - m0_I) / m0_I * 100
    
    return r


# ============================================================================
# ВЫПОЛНЕНИЕ ИТЕРАЦИЙ
# ============================================================================
print("=" * 80)
print("РАСЧЁТ ПАРАМЕТРОВ ВЕРТОЛЁТА Ка-226Т (модифицированный для береговой охраны)")
print("по методике О.А. Завалова и Д.Д. Скулкова")
print("=" * 80)

print("\n--- ИСХОДНЫЕ ДАННЫЕ ---")
print(f"Масса платного груза m_гр = {m_gr} кг")
print(f"Число пассажиров = {n_pass}")
print(f"Число членов экипажа n_эк = {n_ek}")
print(f"Дальность полёта L = {L} км")
print(f"Удельная нагрузка на НВ p = {p} Па")
print(f"CxS = {CxS}")
print(f"Статический потолок H_ст = {H_stat} м")
print(f"Динамический потолок H_дин = {H_din} м")
print(f"V_max = {V_max} км/ч")
print(f"ωR_НВ = {omega_R} м/с")
print(f"η0 = {eta0}")
print(f"S_ф = {S_f} м², S_го = {S_go} м²")
print(f"z_л = {z_l}, z_л.рв = {z_l_rv}")
print(f"Число двигателей n = {n_dv}")
print(f"σ_init (статистическое) = {sigma_init}")
print(f"w_ф (для цельного фюзеляжа) = {w_f}")

# 1-я итерация
m_ek = n_ek * m_ek_1
m0_I_1 = (2 * m_gr + m_ek) / 0.5
print(f"\n--- ИТЕРАЦИЯ 1 ---")
print(f"m0_I (1) = (2·m_гр + m_эк) / 0.5 = (2·{m_gr} + {m_ek}) / 0.5 = {m0_I_1:.2f} кг")

r1 = calc_iteration(m0_I_1, sigma_init)
print(f"m_пуст (1) = {r1['m_pust']:.2f} кг")
print(f"m0_II (1) = {r1['m0_II']:.2f} кг")
print(f"Δm0 (1) = {r1['diff_m0']:.2f}%")

# Если расхождение > 5%, выполняем 2-ю итерацию
if abs(r1['diff_m0']) > 5:
    print(f"\nРасхождение > 5%, выполняем 2-ю итерацию")
    m0_I_2 = r1['m0_II']
    print(f"m0_I (2) = m0_II (1) = {m0_I_2:.2f} кг")
    r2 = calc_iteration(m0_I_2, sigma_init)
    print(f"m_пуст (2) = {r2['m_pust']:.2f} кг")
    print(f"m0_II (2) = {r2['m0_II']:.2f} кг")
    print(f"Δm0 (2) = {r2['diff_m0']:.2f}%")
    
    # Если всё ещё > 5%, выполняем 3-ю итерацию
    if abs(r2['diff_m0']) > 5:
        print(f"\nРасхождение > 5%, выполняем 3-ю итерацию")
        m0_I_3 = r2['m0_II']
        print(f"m0_I (3) = m0_II (2) = {m0_I_3:.2f} кг")
        r3 = calc_iteration(m0_I_3, sigma_init)
        print(f"m_пуст (3) = {r3['m_pust']:.2f} кг")
        print(f"m0_II (3) = {r3['m0_II']:.2f} кг")
        print(f"Δm0 (3) = {r3['diff_m0']:.2f}%")
        r_final = r3
        n_iter = 3
    else:
        r_final = r2
        n_iter = 2
else:
    r_final = r1
    n_iter = 1

print(f"\nИтераций выполнено: {n_iter}")
print(f"Окончательная взлётная масса m0 = {r_final['m0_II']:.2f} кг")

# ============================================================================
# ВЫВОД ПОДРОБНЫХ РЕЗУЛЬТАТОВ (по последней итерации)
# ============================================================================
r = r_final

print("\n" + "=" * 80)
print("ПОДРОБНЫЕ РЕЗУЛЬТАТЫ РАСЧЁТА (по последней итерации)")
print("=" * 80)

print("\n--- Относительные плотности воздуха ---")
print(f"Δ_ст = (1 - H_ст/44.3)^4.256 = (1 - {H_stat/1000}/44.3)^4.256 = {r['Delta_stat']:.6f}")
print(f"Δ_дин = (1 - H_дин/44.3)^4.256 = (1 - {H_din/1000}/44.3)^4.256 = {r['Delta_din']:.6f}")

print("\n--- Радиус НВ ---")
print(f"R = √(m0·g / (π·p)) = √({r['m0_I']:.2f}·{g} / (π·{p})) = {r['R']:.4f} м")
print(f"S_э = CxS / (m0·g) = {CxS} / ({r['m0_I']:.2f}·{g}) = {r['S_e']:.6e} м²/Н")

print("\n--- Экономические скорости ---")
print(f"V_0_эк = 164·[(1.09·p)/(ωR + 11.6·10^6·S_э)]^(1/4) = {r['V_0_ek']:.4f} км/ч")
print(f"V_дин_эк = 164·[(1.09·p)/((ωR + 11.6·10^6·S_э·Δ_дин)·Δ_дин)]^(1/4) = {r['V_din_ek']:.4f} км/ч")

print("\n--- Допускаемые отношения C_T/σ ---")
print(f"V_max отн = {r['V_max_otn']:.6f}")
print(f"V_дин отн = {r['V_din_otn']:.6f}")
print(f"(C_T/σ)_доп V_max = 0.297 - 0.36·V_max отн = {r['CT_sigma_V_max']:.6f}")
print(f"(C_T/σ)_доп дин = 0.297 - 0.36·V_дин отн = {r['CT_sigma_din']:.6f}")

print("\n--- Коэффициенты тяги НВ ---")
print(f"C_T0 = 1.63·p / ωR² = {r['CT_0']:.6f}")
print(f"C_T дин = 1.63·p / (ωR²·Δ_дин) = {r['CT_din']:.6f}")

print("\n--- Заполнение НВ ---")
print(f"σ_V_max требуемое = C_T0 / (C_T/σ)_доп V_max = {r['sigma_V_max']:.6f}")
print(f"σ_дин требуемое = C_T дин / (C_T/σ)_доп дин = {r['sigma_din']:.6f}")
print(f"σ требуемое = max = {r['sigma_required']:.6f}")
print(f"σ (статистическое, для расчёта масс) = {r['sigma']:.6f}")

print("\n--- Относительное увеличение тяги НВ ---")
print(f"T = 1 + (0.238·S_ф + 1.32·S_го) / (π·R²) = {r['T_otn']:.6f}")

print("\n--- Удельные мощности ---")
print(f"N_H ст = {r['N_H_st']:.4f} кВт/Н")
print(f"Iэ(V_max) = {r['I_e_Vmax']:.4f}")
print(f"N_Vmax = {r['N_Vmax']:.4f} кВт/Н")
print(f"N_H дин = {r['N_H_din']:.4f} кВт/Н")
print(f"N_пр.взл = {r['N_pr_vzl']:.4f} кВт/Н")

print("\n--- Относительные мощности ---")
print(f"N_H ст отн = {r['N_H_st_otn']:.6f}")
print(f"N_H дин отн = {r['N_H_din_otn']:.6f}")
print(f"N_V max отн = {r['N_V_max_otn']:.6f}")
print(f"N_V эк дин отн = {r['N_V_ek_din_otn']:.6f}")
print(f"N_V 0 эк отн = {r['N_V_0_ek_otn']:.6f}")

print("\n--- Приведённые удельные мощности ---")
print(f"ξ0 = {r['xi_0']}")
print(f"N/m0g ст прив = {r['N_m0g_st']:.4f} кВт/Н")
print(f"N/m0g V_max прив = {r['N_m0g_Vmax']:.4f} кВт/Н")
print(f"N/m0g дин прив = {r['N_m0g_din']:.4f} кВт/Н")
print(f"N/m0g пр.взл прив = {r['N_m0g_pr_vzl']:.4f} кВт/Н (n/(n-1) = {r['n_factor']})")
print(f"N/m0g прив max = {r['N_m0g_pr_max']:.4f} кВт/Н")
print(f"N_прив = {r['N_priv']:.2f} Вт = {r['N_priv']/1000:.3f} кВт = {r['N_priv']/735.5:.2f} л.с.")
print(f"  на 1 двигатель: {r['N_priv']/n_dv/1000:.3f} кВт = {r['N_priv']/n_dv/735.5:.2f} л.с.")

print("\n--- Крейсерская скорость ---")
print(f"V_кр I = {r['V_cr_I']} км/ч")
print(f"Iэ(V_кр) = {r['I_e_cr']:.4f}")
print(f"N_V кр отн = {r['N_V_cr_otn']:.6f}")
print(f"N_кр = 0.72·N_V кр отн·(N/m0g V_max прив) = {r['N_cr']:.4f} кВт/Н")
print(f"V_кр II = {r['V_cr_II']:.4f} км/ч")
print(f"ΔV = {r['diff_cr']:.4f}%")
print(f"V_кр = {r['V_cr']:.4f} км/ч")

print("\n--- Удельный расход топлива ---")
print(f"C_N = {r['C_N']}")
print(f"C_V = {r['C_V']:.6f}")
print(f"C_взл = {r['C_vzl']:.6e} кг/(Вт·ч)")
print(f"C_e = {r['C_e']:.6e} кг/(Вт·ч)")

print("\n--- Масса топлива ---")
print(f"m_т = C_e·N_кр·(L/V_кр + 0.33)·m0·g = {r['m_t']:.4f} кг")

print("\n--- Массы агрегатов ---")
print(f"λ = z_л / (π·σ) = {z_l} / (π·{r['sigma']}) = {r['lam']:.4f}")
print(f"m_л НВ = 90.76·(σ·R^2.7)/λ^0.7 = {r['m_l_nv']:.4f} кг")
print(f"N_цб = (m_л·ωR²)/(2000·z_л·R) = {r['N_cb']:.4f} кН")
print(f"m_вт НВ = 0.0527·(1+0.05·(z_л-4))·z_л·N_цб^1.35 = {r['m_vt_nv']:.4f} кг")
print(f"m_б.упр = 13.2·z_л·R³/λ² = {r['m_b_upr']:.4f} кг")
print(f"m_р.у. = 25·R = {r['m_r_u']:.4f} кг")
print(f"ω_нв = ωR/R = {r['omega_nv']:.4f} 1/с")
print(f"M_кр нв = N_прив·ξ0/ω_нв = {r['M_kr_nv']:.4f} Н·м")
print(f"m_гл.р. = 0.0748·M_кр нв^0.8 = {r['m_gl_r']:.4f} кг")
print(f"R_рв = R·0.16 = {r['R_rv']:.4f} м")
print(f"L_рв = R + R_рв + 0.2 = {r['L_rv']:.4f} м")
print(f"T_рв = (M_кр нв/L_рв)·1.25 = {r['T_rv']:.4f} Н")
print(f"N_рв = T_рв^(3/2)/(2.78·η0·R_рв) = {r['N_rv']:.2f} Вт")
print(f"ω_рв = ωR/R_рв = {r['omega_rv']:.4f} 1/с")
print(f"M_кр рв = N_рв/ω_рв = {r['M_kr_rv']:.4f} Н·м")
print(f"M_в = N_рв/ω_в = {r['M_v']:.4f} Н·м")
print(f"m_пр.р. = 0.0318·L_рв·M_в^(2/3) = {r['m_pr_r']:.4f} кг")
print(f"m_хв.р. = 0.105·M_кр рв^0.8 = {r['m_hv_r']:.4f} кг")
print(f"C_T рв = 0.563·T_рв/(ω_рв²·R_рв²) = {r['CT_rv']:.6f}")
print(f"σ_рв = C_T рв/(C_T/σ)_доп V_max = {r['sigma_rv']:.6f}")
print(f"λ_рв = z_л.рв/(π·σ_рв) = {r['lam_rv']:.4f}")
print(f"m_л рв = 90.76·(σ_рв·R_рв^2.7)/λ_рв^0.7 = {r['m_l_rv']:.4f} кг")
print(f"m_вт рв = 0.0527·(1+0.05·(z_л.рв-4))·z_л.рв·N_цб^1.35 = {r['m_vt_rv']:.4f} кг")
print(f"γ_дв = {r['gamma_dv']:.6e}")
print(f"m_дв.уст. = γ_дв·N_прив = {r['m_dv_ust']:.4f} кг")
print(f"m_т.с. = 0.09·m_т = {r['m_t_s']:.4f} кг")
print(f"m_ф = 0.0981·w_ф·m0 + 0.075·m_гр = 0.0981·{w_f}·{r['m0_I']:.2f} + 0.075·{m_gr} = {r['m_f']:.4f} кг")
print(f"m_ш = 0.02·m0 = {r['m_sh']:.4f} кг")
print(f"m_эл.об. = 37·L_рв + 13·R²·σ = {r['m_el_ob']:.4f} кг")
print(f"m_пр.об. = 2·m0^0.6 = {r['m_pr_ob']:.4f} кг")

print(f"\n--- Масса пустого вертолёта ---")
print(f"m_пуст = Σ m_i = {r['m_pust']:.4f} кг")
print(f"\nДетализация масс агрегатов:")
print(f"  Лопасти НВ           m_л     = {r['m_l_nv']:.2f} кг")
print(f"  Втулка НВ            m_вт    = {r['m_vt_nv']:.2f} кг")
print(f"  Сист. буст.упр.      m_б.упр = {r['m_b_upr']:.2f} кг")
print(f"  Сист. руч.упр.       m_р.у.  = {r['m_r_u']:.2f} кг")
print(f"  Главный редуктор     m_гл.р. = {r['m_gl_r']:.2f} кг")
print(f"  Трансмисс. вал       m_т.в.  = {r['m_pr_r']:.2f} кг")
print(f"  Хвостовой редуктор   m_хв.р. = {r['m_hv_r']:.2f} кг")
print(f"  Лопасти РВ           m_л.рв  = {r['m_l_rv']:.2f} кг")
print(f"  Втулка РВ            m_вт.рв = {r['m_vt_rv']:.2f} кг")
print(f"  Двигат. установка    m_дв.у. = {r['m_dv_ust']:.2f} кг")
print(f"  Топливная система    m_т.с.  = {r['m_t_s']:.2f} кг")
print(f"  Фюзеляж              m_ф     = {r['m_f']:.2f} кг")
print(f"  Шасси                m_ш     = {r['m_sh']:.2f} кг")
print(f"  Электрооборудование  m_эл.об = {r['m_el_ob']:.2f} кг")
print(f"  Прочее оборудование  m_пр.об = {r['m_pr_ob']:.2f} кг")

print(f"\n--- Взлётная масса 2-го приближения ---")
print(f"m0_II = m_пуст + m_т + m_гр + m_эк = {r['m_pust']:.2f} + {r['m_t']:.2f} + {m_gr} + {r['m_ek']} = {r['m0_II']:.2f} кг")
print(f"Δm0 = {r['diff_m0']:.4f}%")

# ============================================================================
# ЦЕНТРОВКА
# ============================================================================
print("\n" + "=" * 80)
print("ЦЕНТРОВКА ВЕРТОЛЁТА")
print("=" * 80)

# Кэф - коэффициент приведения размеров
# У прототипа Bell 407 (R=5.39): кэф = 15.55
# Для Ка-226Т: кэф пересчитан пропорционально радиусу НВ
R_Bell407 = 5.3895
kef = 15.55020695 * (r['R'] / R_Bell407)
print(f"кэф = 15.5502·(R/R_Bell407) = 15.5502·({r['R']:.4f}/{R_Bell407}) = {kef:.4f}")

def x_coord(base):
    return base * kef / 1000

def y_coord(base):
    return base * kef / 1000

# Список агрегатов для центровки (для стоянки пустого):
# Базовые значения X, Y взяты из методики (для Bell 407) - пропорция пересчитывается через кэф
aggregates_empty = [
    ("Лопасти НВ", r['m_l_nv'], 0, 0),
    ("Втулка НВ", r['m_vt_nv'], 0, 0),
    ("Сист. бустерного управления", r['m_b_upr'], -122.10, 113.10),
    ("Сист. ручного управления", r['m_r_u'], -122.10, 113.10),
    ("Главный редуктор", r['m_gl_r'], 0, 73.86),
    ("Хвостовой редуктор", r['m_hv_r'], 443.18, 87.21),
    ("Трансмиссионный вал", r['m_pr_r'], 256.94, 60.51),
    ("Лопасти РВ", r['m_l_rv'], 448.13, 76.74),
    ("Втулка РВ", r['m_vt_rv'], 448.13, 76.74),
    ("Двигательная установка", r['m_dv_ust'], 91.87, 67.00),
    ("Топливная система", r['m_t_s'], -12.29, 164.60),
    ("Носовая часть (15%)", 0.15 * r['m_f'], -141.30, 121.95),
    ("Средняя часть (50%)", 0.50 * r['m_f'], 27.90, 109.21),
    ("Хвостовая часть (20%)", 0.20 * r['m_f'], 324.85, 104.81),
    ("Крепление редуктора (4%)", 0.04 * r['m_f'], 0, 83.91),
    ("Капоты (11%)", 0.11 * r['m_f'], -58.91, 70.00),
    ("Шасси", r['m_sh'], -31.10, 191.31),
    ("Электрооборудование", r['m_el_ob'], -174.75, 122.22),
    ("Приборы в кабине (25%)", 0.25 * r['m_pr_ob'], -164.65, 112.07),
    ("Радиооборудование (27%)", 0.27 * r['m_pr_ob'], -185.23, 134.45),
    ("Гидрооборудование (20%)", 0.20 * r['m_pr_ob'], -97.95, 163.71),
    ("Пневмооборудование (6%)", 0.06 * r['m_pr_ob'], 24.10, 180.66),
    ("Доп. оборудование (22%)", 0.22 * r['m_pr_ob'], -176.45, 132.13),
]

print("\nЦентровочная ведомость для случая стоянки пустого вертолёта:")
print(f"{'Агрегат':<40} {'m, кг':>10} {'X, м':>10} {'M_x':>12} {'Y, м':>10} {'M_y':>12}")
print("-" * 100)

total_m_empty = 0
total_Mx_empty = 0
total_My_empty = 0
empty_table = []
for name, m_i, x_base, y_base in aggregates_empty:
    x_i = x_coord(x_base)
    y_i = y_coord(y_base)
    Mx_i = m_i * x_i
    My_i = m_i * y_i
    total_m_empty += m_i
    total_Mx_empty += Mx_i
    total_My_empty += My_i
    empty_table.append((name, m_i, x_i, Mx_i, y_i, My_i))
    print(f"{name:<40} {m_i:>10.2f} {x_i:>10.4f} {Mx_i:>12.4f} {y_i:>10.4f} {My_i:>12.4f}")

print("-" * 100)
print(f"{'Сумма':<40} {total_m_empty:>10.2f} {'':>10} {total_Mx_empty:>12.4f} {'':>10} {total_My_empty:>12.4f}")

x_cm_empty = total_Mx_empty / total_m_empty
y_cm_empty = total_My_empty / total_m_empty
phi_empty = math.degrees(math.atan(x_cm_empty / y_cm_empty)) if y_cm_empty != 0 else 0
print(f"\nЦМ пустого: x_0 = {x_cm_empty:.4f} м, y_0 = {y_cm_empty:.4f} м, φ = {phi_empty:.4f}°")

# Координаты для переменных нагрузок
# Используем прямые значения для экипажа (как в Excel)
# и базовые значения (через кэф) для топлива и груза
x_crew = 1.899  # прямое значение (как в Excel)
y_crew = 1.958
x_fuel = x_coord(-38.94)
y_fuel_5 = x_coord(173.7)
y_fuel_100 = x_coord(168.4)
x_cargo = x_coord(-52.99)
y_cargo = x_coord(116.16)

print(f"\nКоординаты переменных нагрузок (кэф={kef:.4f}):")
print(f"  Экипаж: X={x_crew:.4f} м, Y={y_crew:.4f} м")
print(f"  Топливо: X={x_fuel:.4f} м, Y(100%)={y_fuel_100:.4f} м, Y(5%)={y_fuel_5:.4f} м")
print(f"  Груз: X={x_cargo:.4f} м, Y={y_cargo:.4f} м")

# Случай 2: посадка с 5% топлива
m_t_5 = 0.05 * r['m_t']
Mx_land = total_Mx_empty + r['m_ek'] * x_crew + m_t_5 * x_fuel + m_gr * x_cargo
My_land = total_My_empty + r['m_ek'] * y_crew + m_t_5 * y_fuel_5 + m_gr * y_cargo
m_land = total_m_empty + r['m_ek'] + m_t_5 + m_gr
x_cm_land = Mx_land / m_land
y_cm_land = My_land / m_land
phi_land = math.degrees(math.atan(x_cm_land / y_cm_land)) if y_cm_land != 0 else 0

print(f"\nСлучай посадки с 5% топлива:")
print(f"  Σm = {m_land:.2f} кг, ΣM_x = {Mx_land:.2f}, ΣM_y = {My_land:.2f}")
print(f"  ЦМ: x = {x_cm_land:.4f} м, y = {y_cm_land:.4f} м, φ = {phi_land:.4f}°")

# Случай 3: взлёт с максимальной нагрузкой
Mx_takeoff = total_Mx_empty + r['m_ek'] * x_crew + r['m_t'] * x_fuel + m_gr * x_cargo
My_takeoff = total_My_empty + r['m_ek'] * y_crew + r['m_t'] * y_fuel_100 + m_gr * y_cargo
m_takeoff = total_m_empty + r['m_ek'] + r['m_t'] + m_gr
x_cm_takeoff = Mx_takeoff / m_takeoff
y_cm_takeoff = My_takeoff / m_takeoff
phi_takeoff = math.degrees(math.atan(x_cm_takeoff / y_cm_takeoff)) if y_cm_takeoff != 0 else 0

print(f"\nСлучай взлёта с максимальной нагрузкой:")
print(f"  Σm = {m_takeoff:.2f} кг, ΣM_x = {Mx_takeoff:.2f}, ΣM_y = {My_takeoff:.2f}")
print(f"  ЦМ: x = {x_cm_takeoff:.4f} м, y = {y_cm_takeoff:.4f} м, φ = {phi_takeoff:.4f}°")

# ============================================================================
# СВОДКА РЕЗУЛЬТАТОВ
# ============================================================================
print("\n" + "=" * 80)
print("СВОДКА ОСНОВНЫХ РЕЗУЛЬТАТОВ РАСЧЁТА")
print("=" * 80)
print(f"Взлётная масса 1-го приближения m0_I = {r['m0_I']:.2f} кг")
print(f"Взлётная масса 2-го приближения m0_II = {r['m0_II']:.2f} кг")
print(f"Расхождение итераций = {r['diff_m0']:.2f}%")
print(f"Число итераций = {n_iter}")
print(f"Масса пустого вертолёта m_пуст = {r['m_pust']:.2f} кг")
print(f"Радиус НВ R = {r['R']:.4f} м (диаметр D = {2*r['R']:.4f} м)")
print(f"Заполнение НВ σ = {r['sigma']:.6f} (статистическое)")
print(f"  требуемое σ = {r['sigma_required']:.6f}")
print(f"Приведённая мощность N_прив = {r['N_priv']/1000:.2f} кВт ({r['N_priv']/735.5:.2f} л.с.)")
print(f"  (мощность на 1 двигатель: {r['N_priv']/n_dv/1000:.2f} кВт = {r['N_priv']/n_dv/735.5:.2f} л.с.)")
print(f"Крейсерская скорость V_кр = {r['V_cr']:.2f} км/ч")
print(f"Экономическая скорость у земли V_0_эк = {r['V_0_ek']:.2f} км/ч")
print(f"Экономическая скорость на дин. потолке V_дин_эк = {r['V_din_ek']:.2f} км/ч")
print(f"Удельный расход топлива C_e = {r['C_e']:.6e} кг/(Вт·ч)")
print(f"Масса топлива m_т = {r['m_t']:.2f} кг")
print(f"Радиус РВ R_рв = {r['R_rv']:.4f} м")
print(f"Расстояние между осями НВ и РВ L_рв = {r['L_rv']:.4f} м")
print(f"\nЦентровка:")
print(f"  Пустой: x = {x_cm_empty:.4f} м, y = {y_cm_empty:.4f} м, φ = {phi_empty:.2f}°")
print(f"  Посадка с 5%: x = {x_cm_land:.4f} м, y = {y_cm_land:.4f} м, φ = {phi_land:.2f}°")
print(f"  Взлёт с макс. нагр.: x = {x_cm_takeoff:.4f} м, y = {y_cm_takeoff:.4f} м, φ = {phi_takeoff:.2f}°")

# Сохранение результатов
results = {
    "input": {
        "m_gr": m_gr, "n_pass": n_pass, "n_ek": n_ek, "m_ek_1": m_ek_1,
        "L": L, "p": p, "CxS": CxS, "H_stat": H_stat, "H_din": H_din,
        "V_max": V_max, "V_cr_1": V_cr_1, "omega_R": omega_R, "eta0": eta0,
        "S_f": S_f, "S_go": S_go, "S_f_om": S_f_om,
        "z_l": z_l, "z_l_rv": z_l_rv, "n_dv": n_dv, "sigma_init": sigma_init,
        "w_f": w_f,
    },
    "calc": r,
    "centering": {
        "kef": kef,
        "aggregates_empty": aggregates_empty,
        "empty_table": empty_table,
        "total_m_empty": total_m_empty,
        "total_Mx_empty": total_Mx_empty,
        "total_My_empty": total_My_empty,
        "x_cm_empty": x_cm_empty, "y_cm_empty": y_cm_empty, "phi_empty": phi_empty,
        "x_crew": x_crew, "y_crew": y_crew,
        "x_fuel": x_fuel, "y_fuel_5": y_fuel_5, "y_fuel_100": y_fuel_100,
        "x_cargo": x_cargo, "y_cargo": y_cargo,
        "m_t_5": m_t_5,
        "Mx_land": Mx_land, "My_land": My_land, "m_land": m_land,
        "x_cm_land": x_cm_land, "y_cm_land": y_cm_land, "phi_land": phi_land,
        "Mx_takeoff": Mx_takeoff, "My_takeoff": My_takeoff, "m_takeoff": m_takeoff,
        "x_cm_takeoff": x_cm_takeoff, "y_cm_takeoff": y_cm_takeoff, "phi_takeoff": phi_takeoff,
    },
    "n_iter": n_iter,
    "iter_results": [r1] + ([r2] if n_iter >= 2 else []) + ([r3] if n_iter >= 3 else []),
}

with open("/home/z/my-project/scripts/results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2, default=str)

print("\nРезультаты сохранены в /home/z/my-project/scripts/results.json")
