#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Экономический расчёт вертолёта Ка-226Т БО (береговая охрана, соосная схема)
по методике Криволуцкого Ю.В. (формулы 8.1–8.61).

Сравниваются:
  Проект    — Ка-226Т БО с отечественными двигателями ВК-650В,
              цельным фюзеляжем и модернизированной САИСЦ.
  Прототип  — серийный Ка-226Т с двигателями Arrius 2G1.
"""

import json
import math
import os

# ============================================================
# ИСХОДНЫЕ ДАННЫЕ
# ============================================================

project = {
    "name": "Ка-226Т БО (ВК-650В)",
    "m_vzl": 3540.0,
    "m_pust": 2100.0,
    "V_cr": 195.0,
    "Q": 188.9,
    "m_sl": 37.0,
    "m_ek": 180.0,
    "n_ek": 2,
    "n_dv": 2,
    "Cdv": 49.8,
}

prototype = {
    "name": "Ка-226Т (Arrius 2G1)",
    "m_vzl": 3600.0,
    "m_pust": 2286.0,
    "V_cr": 195.0,
    "Q": 198.0,
    "m_sl": 30.0,
    "m_ek": 90.0,
    "n_ek": 1,
    "n_dv": 2,
    "Cdv": 40.5,
}

r_pkr = 405.0; S_pkr = 20.0
r_op  = 270.0; S_op  = 17.0
r_isp = 450.0; S_isp = 20.0
t_dov = 0.5;   K_pr  = 0.1
r_pl  = 270.0; S_pl  = 17.0
k_lop = 0.15;  k_pgi1 = 0.25; k_pgi2 = 1.5
R_ren = 1.1
T_am = 20000; C_gsm = 100.0; C_ek = 500.0
K_sn = 0.3; r_to = 250.0
k_AE = 0.2; k_PR = 0.1
P_profit = 0.25; NDS = 0.2
i_lease = 0.1; m_kv = 4; T_liz = 10; T_nal = 900
K_z = 0.7; H = 1000.0; Vy_p = 5.0; Vy_s = 6.0
t_z = 0.05; t_v = 0.03; t_m = 0.05
K_vert = 5; K_ld = 247; T_hor = 10; E_disc = 0.1

masses_project = {
    "Несущие винты (соосные)":      {"m": 317.9, "Ksl": 1.00},
    "Трансмиссия":                  {"m": 412.0, "Ksl": 1.05},
    "Силовая установка (ВК-650В)":  {"m": 229.2, "Ksl": 1.30},
    "Фюзеляж с оперением (цельный)":{"m": 428.1, "Ksl": 1.05},
    "Шасси":                        {"m":  70.8, "Ksl": 1.00},
    "Система управления":           {"m": 248.0, "Ksl": 1.05},
    "Оборудование (с САИСЦ)":       {"m": 393.3, "Ksl": 1.10},
}
# Массы агрегатов прототипа (масштабированы к m_pust = 2286 кг,
# структура от Ка-226Т с Arrius 2G1)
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
    gamma_f_pkr = 20.0  # 20–25 % (в процентах, не в долях)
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
    # ПГИ2 при N=2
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


def calc_hour_cost(m_pust, Q, n_ek, Cv_mln):
    R = {}
    Cv = Cv_mln * 1e6
    R["A_la"] = Cv / T_am
    R["KR_la"] = 2.0 * R["A_la"]
    R["GSM"] = C_gsm * Q
    R["Z_lps"] = C_ek * n_ek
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


def calc_transport_op(params, Clch):
    L_list = [100, 200, 300, 400, 500, 600]
    results = {}
    for L in L_list:
        R = {"L": L}
        R["t_n"] = H / (Vy_p * 3600.0)
        R["t_s"] = H / (Vy_s * 3600.0)
        R["t_cr"] = (L - H / 1000.0 - H / 1000.0) / params["V_cr"]
        if R["t_cr"] < 0:
            R["t_cr"] = 0.0
        R["t_r"] = t_z + t_v + t_m + R["t_n"] + R["t_s"] + R["t_cr"]
        R["V_r"] = L / R["t_r"] if R["t_r"] > 0 else 0
        R["m_t"] = params["Q"] * R["t_r"]
        R["m_kn"] = params["m_vzl"] - params["m_pust"] - params["m_sl"] - params["m_ek"] - R["m_t"]
        if R["m_kn"] < 0:
            R["m_kn"] = 0
        R["Ptr"] = R["m_kn"] / 1000.0 * R["V_r"] * K_z
        R["Ctkm"] = Clch / R["Ptr"] if R["Ptr"] > 0 else float('inf')
        results[L] = R
    return results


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
                                   params["n_ek"], Cv50)
        O["Cv50_mln"] = Cv50
        O["lease"] = calc_lease(Cv50)
        O["lease_hour"] = calc_lease_hour_cost(
            O["lease"]["Lf"],
            O["hour"]["KR_la"], O["hour"]["GSM"],
            O["hour"]["Z_lps"], O["hour"]["Z_ns"],
            O["hour"]["NZ"], O["hour"]["TO"])
        O["transport"] = calc_transport_op(params, O["hour"]["Clch"])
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
        print(f"\n=== {O['params']['name']} ===")
        print(f"  Kсл.вер = {O['Ksl_ver']:.3f}")
        print(f"  Цразр = {O['dev']['C_razr_price']/1e6:.1f} млн руб")
        print(f"  Cv(N=50) = {O['Cv50_mln']:.1f} млн руб")
        print(f"  Слч = {O['hour']['Slch']:.0f} руб/ч")
        print(f"  Цлч = {O['hour']['Clch']:.0f} руб/ч")
        print(f"  Цлч.лиз = {O['lease_hour']['Clch_lease']:.0f} руб/ч")
        for Tch in (1, 3, 5):
            inv = O["invest"][Tch]
            tok_str = f"{inv['Tok']:.1f} лет" if inv['Tok'] != float('inf') else "> 10 лет"
            print(f"  ЧДД({Tch} ч/д) = {inv['NPV']/1e6:.1f} млн руб, "
                  f"ИД={inv['ID']:.2f}, ВНД={inv['IRR']*100:.1f}%, Ток={tok_str}")
