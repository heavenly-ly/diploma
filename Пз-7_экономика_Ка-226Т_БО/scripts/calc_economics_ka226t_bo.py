#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Экономический расчёт патрульного вертолёта Ка-226Т (соосная схема)
по методике Криволуцкого Ю.В. (формулы 8.1–8.61).

Типовая операция — одноэтапное ПАТРУЛИРОВАНИЕ (Ка-226.ОПВ вариант 4:
наибольшее время/дальность, беспилотный режим, целевое оборудование 150 кг).

Сравниваются:
  Проект    — патрульный Ка-226Т с отечественными двигателями ВК-650В,
              цельным фюзеляжем и САИСЦ (система автоматической
              идентификации и сопровождения целей), управление от НПУ.
  Прототип  — серийный Ка-226Т с двигателями Arrius 2G1.
"""

import json
import math
import os

# ============================================================
# ИСХОДНЫЕ ДАННЫЕ
# ============================================================

project = {
    "name": "Патрульный Ка-226Т (ВК-650В)",
    "m_vzl": 3540.0,      # взлётная масса, кг (из расчёта Пз-6, m0_I)
    "m_pust": 2100.0,     # масса пустого, кг (из расчёта Пз-6, соосная схема)
    "V_cr": 195.0,        # крейсерская скорость, км/ч
    "Q": 188.9,           # часовой расход топлива, кг/ч
    "m_sl": 37.0,         # служебное снаряжение, кг
    "m_cel": 150.0,       # целевое оборудование (САИСЦ), кг (вариант 4)
    "n_pers": 2,          # операторы НПУ (управление + сопровождение целей)
    "C_pers": 500.0,      # ЗП оператора НПУ, руб/ч
    "n_dv": 2,
    "Cdv": 49.8,          # цена ВК-650В, млн руб
}

prototype = {
    "name": "Ка-226Т (Arrius 2G1)",
    "m_vzl": 3600.0,
    "m_pust": 2286.0,
    "V_cr": 195.0,
    "Q": 198.0,
    "m_sl": 30.0,
    "m_cel": 150.0,       # целевое оборудование (САИСЦ), кг
    "n_pers": 2,          # экипаж (пилот + оператор наблюдения)
    "C_pers": 500.0,
    "n_dv": 2,
    "Cdv": 40.5,          # цена Arrius 2G1, млн руб
}

r_pkr = 405.0; S_pkr = 20.0
r_op  = 270.0; S_op  = 17.0
r_isp = 450.0; S_isp = 20.0
t_dov = 0.5;   K_pr  = 0.1
r_pl  = 270.0; S_pl  = 17.0
k_lop = 0.15;  k_pgi1 = 0.25; k_pgi2 = 1.5
R_ren = 1.1
T_am = 20000; C_gsm = 100.0
K_sn = 0.3; r_to = 250.0
k_AE = 0.2; k_PR = 0.1
P_profit = 0.25; NDS = 0.2
i_lease = 0.1; m_kv = 4; T_liz = 10; T_nal = 900

# Патрульная операция (одноэтапная)
H_pat = 1000.0     # высота патрулирования, м
B_pol = 0.537      # полоса наблюдения САИСЦ на H = 1000 м, км (спецчасть: 536,5 м)
Vy_p = 5.0         # скорость подъёма, м/с
Vy_s = 6.0         # скорость снижения, м/с
t_z = 0.05         # время работы двигателя на земле, ч
t_v = 0.03         # время контрольного висения, ч
t_m = 0.05         # время воздушного маневрирования, ч

# Инвестиции
K_vert = 5; K_ld = 247; T_hor = 10; E_disc = 0.1

# Массовая сводка для Kсл.вер (табл. 8.3)
# Проект: САИСЦ — новая разработка (Kсл = 1,10); СУ ВК-650В — 1,30;
# цельный фюзеляж — 1,05; трансмиссия и управление — доработки 1,05
masses_project = {
    "Несущие винты (соосные)":      {"m": 317.9, "Ksl": 1.00},
    "Трансмиссия":                  {"m": 412.0, "Ksl": 1.05},
    "Силовая установка (ВК-650В)":  {"m": 229.2, "Ksl": 1.30},
    "Фюзеляж с оперением (цельный)":{"m": 428.1, "Ksl": 1.05},
    "Шасси":                        {"m":  70.8, "Ksl": 1.00},
    "Система управления":           {"m": 248.0, "Ksl": 1.05},
    "Оборудование (с САИСЦ)":       {"m": 393.3, "Ksl": 1.10},
}
# Прототип: серийный Ка-226Т (масштабировано к m_pust = 2286 кг)
masses_prototype = {
    "Несущие винты (соосные)":      {"m": 458.0, "Ksl": 1.00},
    "Трансмиссия":                  {"m": 349.8, "Ksl": 1.00},
    "Силовая установка (Arrius 2G1)":{"m": 441.9, "Ksl": 1.00},
    "Фюзеляж с оперением":          {"m": 402.5, "Ksl": 1.00},
    "Шасси":                        {"m": 127.8, "Ksl": 1.00},
    "Система управления":           {"m": 134.9, "Ksl": 1.00},
    "Оборудование":                 {"m": 371.1, "Ksl": 1.00},
}  # Σm = 2286.0 кг


def calc_Ksl(masses, m_pust_total):
    total = 0.0
    for d in masses.values():
        m_otn = d["m"] / m_pust_total
        total += m_otn * d["Ksl"]
    return total


def calc_development(m_pust, Ksl_ver):
    R = {"Ksl_ver": Ksl_ver}
    R["t_ud_pkr"] = 696.0 * m_pust ** (-0.277)
    R["T_pkr"] = R["t_ud_pkr"] * m_pust * Ksl_ver ** 0.23
    R["t_f_pkr"] = 41.5 * m_pust ** 0.69 * Ksl_ver ** 0.23
    gamma_f_pkr = 20.0  # 20–25 % (в процентах)
    R["T_pkr_check"] = R["t_f_pkr"] / gamma_f_pkr * 100.0
    R["C_pkr"] = R["T_pkr"] * r_pkr * 100.0 / S_pkr
    R["t_ud_op"] = 5350.0 * m_pust ** (-0.36)
    R["T_op"] = R["t_ud_op"] * m_pust * Ksl_ver ** 0.23
    R["C_op"] = R["T_op"] * r_op * 100.0 / S_op
    R["t_ud_isp"] = 7475.0 * m_pust ** (-0.422)
    R["T_isp"] = R["t_ud_isp"] * m_pust * Ksl_ver ** 0.23
    R["C_isp"] = R["T_isp"] * r_isp * 100.0 / S_isp
    R["T_sert"] = 0.3 * R["T_isp"]
    R["C_sert"] = 0.3 * R["C_isp"]
    R["T_dov"] = t_dov * (R["T_pkr"] + R["T_op"] + R["T_isp"])
    R["C_dov"] = t_dov * (R["C_pkr"] + R["C_op"] + R["C_isp"])
    R["T_razr"] = R["T_pkr"] + R["T_op"] + R["T_isp"] + R["T_dov"] + R["T_sert"]
    R["C_razr"] = R["C_pkr"] + R["C_op"] + R["C_isp"] + R["C_dov"] + R["C_sert"]
    R["T_nir"] = 0.16 * R["T_razr"]
    R["C_nir"] = 0.16 * R["C_razr"]
    R["T_poln"] = R["T_razr"] + R["T_nir"]
    R["C_poln"] = R["C_razr"] + R["C_nir"]
    R["Pr"] = K_pr * R["C_poln"]
    R["C_razr_price"] = R["C_poln"] + R["Pr"]
    return R


def calc_serial(m_pl, Ksl_ver, Cdv, n_dv, N_list):
    results = {}
    # ПКИ 2-й группы фиксируется при N = 2
    T_pl_ud_2 = 3327.58 * m_pl ** (-0.44) * 2 ** (-0.31)
    T_pl_2 = T_pl_ud_2 * m_pl * Ksl_ver ** 0.17
    C_pl_2 = T_pl_2 * r_pl * 100.0 / S_pl
    C_pgi2_fixed = k_pgi2 * k_pgi1 * C_pl_2

    for N in N_list:
        R = {"N": N}
        R["T_pl_ud_N"] = 3327.58 * m_pl ** (-0.44) * N ** (-0.31)
        R["T_pl_N"] = R["T_pl_ud_N"] * m_pl * Ksl_ver ** 0.17
        R["C_pl_N"] = R["T_pl_N"] * r_pl * 100.0 / S_pl
        R["T_lop_N"] = k_lop * R["T_pl_N"]
        R["C_lop_N"] = k_lop * R["C_pl_N"]
        R["C_pgi1_N"] = k_pgi1 * R["C_pl_N"]
        R["C_pgi2"] = C_pgi2_fixed
        R["C_poln_N"] = (R["C_pl_N"] + R["C_lop_N"] + R["C_pgi1_N"]
                         + R["C_pgi2"] + Cdv * 1e6 * n_dv)
        R["Cv_N"] = R["C_poln_N"] * R_ren
        for k in ("C_pl_N", "C_lop_N", "C_pgi1_N", "C_pgi2",
                  "C_poln_N", "Cv_N"):
            R[k + "_mln"] = R[k] / 1e6
        results[N] = R
    return results


def calc_hour_cost(m_pust, Q, n_pers, C_pers, Cv_mln):
    """Себестоимость летного часа. Для беспилотного патрульного варианта
    статья ЗП — оплата труда персонала управления (операторы НПУ)."""
    R = {}
    Cv = Cv_mln * 1e6
    R["A_la"] = Cv / T_am
    R["KR_la"] = 2.0 * R["A_la"]
    R["GSM"] = C_gsm * Q
    R["Z_lps"] = C_pers * n_pers      # операторы НПУ / экипаж
    R["Z_ns"] = 0.5 * R["Z_lps"]
    R["NZ"] = K_sn * (R["Z_lps"] + R["Z_ns"])
    R["T_TO"] = 0.85 * m_pust ** 0.42
    R["TO"] = R["T_TO"] * r_to
    base = (R["A_la"] + R["KR_la"] + R["GSM"] + R["Z_lps"]
            + R["Z_ns"] + R["NZ"] + R["TO"])
    R["Slch"] = base / (1.0 - k_AE - k_PR)
    R["AE"] = k_AE * R["Slch"]
    R["PR"] = k_PR * R["Slch"]
    R["Clch"] = R["Slch"] * (1.0 + P_profit) * (1.0 + NDS)
    return R


def calc_lease(Cv_mln):
    R = {}
    Cv = Cv_mln * 1e6
    R["N_kv"] = T_liz * m_kv
    p = i_lease / m_kv
    R["PL_f"] = Cv * p / (1.0 - (1.0 + p) ** (-R["N_kv"]))
    R["Lf"] = R["PL_f"] / (T_nal / m_kv)
    return R


def calc_lease_hour_cost(Lf, KR_la, GSM, Z_lps, Z_ns, NZ, TO):
    R = {}
    base = Lf + KR_la + GSM + Z_lps + Z_ns + NZ + TO
    R["Slch_lease"] = base / (1.0 - k_AE - k_PR)
    R["Clch_lease"] = R["Slch_lease"] * (1.0 + P_profit) * (1.0 + NDS)
    return R


def calc_patrol_op(params, Clch):
    """Типовая одноэтапная патрульная операция.

    Структура: взлёт, набор высоты патрулирования, полёт по маршруту
    патрулирования протяжённостью L, снижение, посадка.
    Производительность определяется полосой наблюдения САИСЦ.
    """
    L_list = [100, 200, 300, 400, 500, 600]
    results = {}
    t_n = H_pat / (Vy_p * 3600.0)
    t_s = H_pat / (Vy_s * 3600.0)

    # Предельная масса топлива (борт без экипажа — беспилотный вариант)
    m_t_pred = (params["m_vzl"] - params["m_pust"]
                - params["m_sl"] - params["m_cel"])
    t_r_pred = m_t_pred / params["Q"]
    # Предельная протяжённость маршрута (за вычетом маневрирования)
    t_aux = t_z + t_v + t_m + t_n + t_s
    L_pred = params["V_cr"] * (t_r_pred - t_aux)
    S_pred = B_pol * L_pred       # предельная площадь контроля за вылет

    for L in L_list:
        R = {"L": L}
        R["t_n"] = t_n
        R["t_s"] = t_s
        R["t_cr"] = (L - H_pat / 1000.0 - H_pat / 1000.0) / params["V_cr"]
        if R["t_cr"] < 0:
            R["t_cr"] = 0.0
        R["t_r"] = t_aux + R["t_cr"]
        R["V_r"] = L / R["t_r"] if R["t_r"] > 0 else 0
        R["m_t"] = params["Q"] * R["t_r"]
        R["m_ost"] = m_t_pred - R["m_t"]        # остаток топлива
        # Производительность патрулирования (площадь/ч)
        R["Ptr"] = B_pol * R["V_r"]             # км²/ч
        # Площадь контроля за вылет
        R["S_kontr"] = B_pol * L                # км²
        # Цена единицы патрульной работы
        R["Ckm2"] = Clch / R["Ptr"] if R["Ptr"] > 0 else float('inf')
        results[L] = R

    limits = {"m_t_pred": m_t_pred, "t_r_pred": t_r_pred,
              "L_pred": L_pred, "S_pred": S_pred}
    return results, limits


def calc_investments(Cv_mln, Slch, Clch, Tch_d_list):
    results = {}
    Cv = Cv_mln * 1e6
    Z0 = K_vert * Cv

    for Tch_d in Tch_d_list:
        R = {"Tch_d": Tch_d}
        Z_t = Slch * K_ld * Tch_d * K_vert
        Rt = Clch * K_ld * Tch_d * K_vert
        Pt = Rt - Z_t
        flows = [-Z0]
        for t in range(1, T_hor + 1):
            flows.append(Pt)
        npv = 0.0
        cum_npv = []
        for t, f in enumerate(flows):
            npv += f / (1.0 + E_disc) ** t
            cum_npv.append(npv)
        R["flows"] = flows
        R["cum_npv"] = cum_npv
        R["NPV"] = npv
        R["ID"] = (npv + Z0) / Z0

        def npv_at(rate):
            s = 0.0
            for t, f in enumerate(flows):
                s += f / (1.0 + rate) ** t
            return s
        lo, hi = -0.5, 1.0
        for _ in range(100):
            mid = (lo + hi) / 2.0
            v = npv_at(mid)
            if v > 0:
                lo = mid
            else:
                hi = mid
        R["IRR"] = (lo + hi) / 2.0

        Tok = None
        for t in range(1, len(cum_npv)):
            if cum_npv[t - 1] < 0 <= cum_npv[t]:
                Tok = (t - 1) + (-cum_npv[t - 1]) / (cum_npv[t] - cum_npv[t - 1])
                break
        R["Tok"] = Tok if Tok is not None else float('inf')
        results[Tch_d] = R
    return results


def run():
    out = {"project": {}, "prototype": {}}
    for label, params in (("project", project), ("prototype", prototype)):
        O = {"params": params}
        masses = masses_project if label == "project" else masses_prototype
        O["masses"] = masses
        O["Ksl_ver"] = calc_Ksl(masses, params["m_pust"])
        O["dev"] = calc_development(params["m_pust"], O["Ksl_ver"])
        m_pl = 0.65 * params["m_pust"]
        O["m_pl"] = m_pl
        N_list = [1, 2, 3, 4, 5, 10, 20, 50]
        O["serial"] = calc_serial(m_pl, O["Ksl_ver"], params["Cdv"],
                                  params["n_dv"], N_list)
        Cv50 = O["serial"][50]["Cv_N_mln"]
        O["hour"] = calc_hour_cost(params["m_pust"], params["Q"],
                                   params["n_pers"], params["C_pers"], Cv50)
        O["Cv50_mln"] = Cv50
        O["lease"] = calc_lease(Cv50)
        O["lease_hour"] = calc_lease_hour_cost(
            O["lease"]["Lf"],
            O["hour"]["KR_la"], O["hour"]["GSM"],
            O["hour"]["Z_lps"], O["hour"]["Z_ns"],
            O["hour"]["NZ"], O["hour"]["TO"])
        O["transport"], O["patrol_limits"] = calc_patrol_op(
            params, O["hour"]["Clch"])
        Tch_d_list = [1, 2, 3, 4, 5]
        O["invest"] = calc_investments(Cv50, O["hour"]["Slch"],
                                       O["hour"]["Clch"], Tch_d_list)
        out[label] = O
    return out


if __name__ == "__main__":
    results = run()
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "results_economics_ka226t_bo.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2, default=str)
    print(f"Results saved to {out_path}")
    for label in ("project", "prototype"):
        O = results[label]
        lim = O["patrol_limits"]
        print(f"\n=== {O['params']['name']} ===")
        print(f"  Kсл.вер = {O['Ksl_ver']:.3f}")
        print(f"  Цразр = {O['dev']['C_razr_price']/1e6:.1f} млн руб")
        print(f"  Cv(N=50) = {O['Cv50_mln']:.1f} млн руб")
        print(f"  Слч = {O['hour']['Slch']:.0f} руб/ч")
        print(f"  Цлч = {O['hour']['Clch']:.0f} руб/ч")
        print(f"  Цлч.лиз = {O['lease_hour']['Clch_lease']:.0f} руб/ч")
        print(f"  ПАТРУЛЬ: m_т.пред = {lim['m_t_pred']:.0f} кг, "
              f"t_р.пред = {lim['t_r_pred']:.2f} ч, "
              f"L_пред = {lim['L_pred']:.0f} км, "
              f"S_пред = {lim['S_pred']:.0f} км²")
        for L in (100, 300, 600):
            tr = O["transport"].get(L) or O["transport"][str(L)]
            print(f"    L={L} км: t_р={tr['t_r']:.2f} ч, П_патр={tr['Ptr']:.1f} км²/ч, "
                  f"S={tr['S_kontr']:.0f} км², Ц={tr['Ckm2']:.0f} руб/км²")
        for Tch in (1, 3, 5):
            inv = O["invest"].get(Tch) or O["invest"][str(Tch)]
            tok_str = (f"{inv['Tok']:.1f} лет" if inv['Tok'] != float('inf')
                       else "> 10 лет")
            print(f"  ЧДД({Tch} ч/д) = {inv['NPV']/1e6:.1f} млн руб, "
                  f"ИД={inv['ID']:.2f}, ВНД={inv['IRR']*100:.1f}%, Ток={tok_str}")
