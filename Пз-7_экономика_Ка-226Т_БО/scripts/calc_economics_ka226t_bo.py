#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Экономический расчёт патрульного вертолёта Ка-226Т с САИСЦ
по методике Криволуцкого Ю.В. (формулы 8.1–8.62 настоящей главы).

Типовая операция — одноэтапное ПАТРУЛИРОВАНИЕ (Ка-226.ОПВ вариант 4:
наибольшее время/дальность, беспилотный режим, целевое оборудование 150 кг).
Производительность операции определяется полосой наблюдения САИСЦ.

Сравниваются:
  Проект    — патрульный Ка-226Т с отечественными двигателями ВК-650В,
              цельным фюзеляжем и САИСЦ (система автоматической
              идентификации и сопровождения целей), управление от НПУ.
  Прототип  — серийный Ка-226Т с двигателями Arrius 2G1.

Нормативы стоимости чел.-ч, зарплаты, ГСМ и ТО — расчётный файл
«Выбор параметров транспортных операций вертолета Ка-226Т» (листы
«Экономика ТО-2э», «Характерные скорости», «Весовой расчет»).
"""

import json
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# Весовая сводка проекта — из массового расчёта (Пз-6)
PZ6_RESULTS = os.path.join(SCRIPT_DIR, os.pardir, os.pardir,
                           "Пз-6_массовый_расчет_Ка-226Т", "scripts",
                           "results_coaxial.json")

# ============================================================
# ИСХОДНЫЕ ДАННЫЕ
# ============================================================
USD = 90.0            # курс пересчёта долларовых цен в рубли, руб./долл.

project = {
    "name": "Патрульный Ка-226Т (ВК-650В, САИСЦ)",
    "m_vzl": 3523.2,      # взлётная масса, кг (Пз-6, II приближение)
    "m_vzl_max": 3600.0,  # максимальная взлётная масса, кг
    "m_pust": 2099.3,     # масса пустого, кг (Пз-6, соосная схема)
    "V_cr": 191.7,        # крейсерская скорость, км/ч (Пз-6)
    "Q": 188.9,           # часовой расход топлива, кг/ч
    "m_sl": 37.0,         # служебное снаряжение, кг
    "n_pers": 2,          # операторы НПУ (управление + сопровождение целей)
    "C_dv_usd": 553477.0, # ВК-650В, цена на 2027 г., долл.
}

prototype = {
    "name": "Ка-226Т (Arrius 2G1)",
    "m_vzl": 3600.0,
    "m_vzl_max": 3600.0,
    "m_pust": 2091.4,     # по весовой сводке серийного Ка-226Т (Пз-6: ~2100)
    "V_cr": 195.0,
    "Q": 198.0,
    "m_sl": 30.0,
    "n_pers": 2,          # экипаж (пилот + оператор наблюдения)
    "C_dv_usd": 450000.0, # Arrius 2G1, долл.
}

n_dv = 2                # число двигателей, шт.
m_cel = 150.0           # целевая нагрузка варианта 4, кг

# Агрегаты прототипа, исключаемые из массы планера с системами
# (лист «Весовой расчет»: Ка-226Т, масса пустого 2091,4 кг), кг
proto_excl = {
    "Несущие винты (лопасти 216,0, колонка с АП 202,8)": 418.76,
    "Трансмиссия (редуктор ВР-226Н, валы)": 319.716,
    "Силовая установка": 262.5,
}

# Экспертные коэффициенты сложности агрегатов проекта относительно прототипа
# (1,0 — применяется без изменений; до 2,0 — новая разработка)
ksl_project = {
    "Несущие винты (лопасти, втулки, узел соосности)": 1.00,
    "Автомат перекоса (бустерное управление, 2 шт.)": 1.10,
    "Трансмиссия (соосный главный редуктор)": 1.10,
    "Фюзеляж с оперением (цельный)": 1.30,
    "Силовая установка (2 × ВК-650В)": 1.30,
    "Шасси": 1.00,
    "Система управления (с контуром дистанционного управления)": 1.50,
    "Топливная система": 1.10,
    "Оборудование (электро-, приборное, радио-)": 1.10,
    "САИСЦ (бортовой комплект целевой аппаратуры)": 2.00,
}
# Агрегаты, не входящие в массу планера с системами (по методике)
m_pl_excl = {
    "Несущие винты (лопасти, втулки, узел соосности)",
    "Автомат перекоса (бустерное управление, 2 шт.)",
    "Трансмиссия (соосный главный редуктор)",
    "Силовая установка (2 × ВК-650В)",
}

# Нормативы затрат на создание опытных образцов
r_pkr = 405.0; S_pkr = 20.0
r_op = 270.0; S_op = 17.0
r_isp = 450.0; S_isp = 20.0
t_dov = 0.5; K_pr = 0.1

# Нормативы серийного производства
r_pl = 270.0; S_pl = 17.0
k_lop = 0.15; k_pgi1 = 0.25; k_pgi2 = 1.5
R_ren = 1.1
N_list = [1, 2, 3, 4, 5, 10]        # серийность по заданию (до 10 шт.)
N_base = 10                         # серийность для расчётов эксплуатации
N_pgi2 = 2                          # серийность, к которой отнесена Ц_пги2
N_sens = [20, 50]                   # серийность для анализа чувствительности

# Нормативы эксплуатации
T_am = 20000; C_gsm = 100.0
C_pers = 500.0                      # часовая ЗП одного оператора / члена экипажа, руб/ч
K_sn = 0.3; r_to = 250.0
k_AE = 0.2; k_PR = 0.1
P_profit = 0.1                      # норма прибыли авиаотряда
i_lease = 0.1; m_kv = 4; T_liz = 5; T_nal = 900

# Патрульная операция (одноэтапная)
H_pat = 1000.0      # высота патрулирования, м
B_pol = 0.537       # полоса наблюдения САИСЦ на H = 1000 м, км
G_t = 616.0         # топливо при полной заправке (770 л), кг
V_fp = 110.0        # скорость патрулирования (экономическая), км/ч
K_er = 0.79         # Q_эр / Q_р — расход на экономической скорости к крейсерскому
Vy_p = 5.0          # скорость подъёма, м/с
Vy_s = 6.0          # скорость снижения, м/с
t_z = 0.05          # работа двигателя на земле, ч
t_v = 0.03          # контрольное висение, ч
Lb_list = [0, 30, 60, 90, 120, 150]  # удаление района патрулирования, км

# Инвестиции
K_vert = 5; K_ld = 247; T_hor = 10; E_disc = 0.1
Tch_d_list = [1, 2, 3, 4, 5, 6, 7, 8]   # вариация налёта по заданию (от 1 до 8 ч/д)
Tch_d_base = 5                          # налёт для таблиц прибыли по годам

ANN = sum(1.0 / (1.0 + E_disc) ** t for t in range(1, T_hor + 1))  # 6,1446


def load_project_masses():
    """Массы агрегатов проекта — из весовой сводки Пз-6 (соосная схема)."""
    with open(PZ6_RESULTS, encoding="utf-8") as f:
        aggr = {a[0]: a[1] for a in json.load(f)["centering"]["aggregates"]}
    nv = (aggr["Лопасти нижнего винта (3 шт.)"] + aggr["Лопасти верхнего винта (3 шт.)"]
          + aggr["Втулка нижнего винта"] + aggr["Втулка верхнего винта"]
          + aggr["Узел соосности втулок"])
    fus = (aggr["Носовая часть фюзеляжа (15%)"] + aggr["Средняя часть фюзеляжа (50%)"]
           + aggr["Хвостовая балка с оперением (20%)"]
           + aggr["Крепление редуктора (4%)"] + aggr["Капоты двигателей и редуктора (11%)"])
    ob = (aggr["Электрооборудование: приборы и сети (60%)"]
          + aggr["Электрооборудование: аккум. и агрегаты (40%)"]
          + aggr["Приборы в кабине (25%)"] + aggr["Радиооборудование (27%)"]
          + aggr["Гидрооборудование (20%)"] + aggr["Пневмооборудование (6%)"])
    return {
        "Несущие винты (лопасти, втулки, узел соосности)": nv,
        "Автомат перекоса (бустерное управление, 2 шт.)":
            aggr["Система бустерного управления (2 АП)"],
        "Трансмиссия (соосный главный редуктор)": aggr["Соосный главный редуктор"],
        "Фюзеляж с оперением (цельный)": fus,
        "Силовая установка (2 × ВК-650В)": aggr["Двигательная установка (2 ГТД)"],
        "Шасси": aggr["Шасси (4-опорное)"],
        "Система управления (с контуром дистанционного управления)":
            aggr["Система ручного управления"],
        "Топливная система": aggr["Топливная система (центр. отсек)"],
        "Оборудование (электро-, приборное, радио-)": ob,
        "САИСЦ (бортовой комплект целевой аппаратуры)":
            aggr["Доп. оборудование САИСЦ (22%)"],
    }


def calc_Ksl(masses, m_pust_total):
    """Kсл.вер = Σ(mотн.агр × Kсл.агр)."""
    return sum(d["m"] / m_pust_total * d["Ksl"] for d in masses)


def calc_development(m_pust, Ksl_ver):
    R = {"Ksl_ver": Ksl_ver}
    R["t_ud_pkr"] = 696.0 * m_pust ** (-0.277)
    R["T_pkr"] = R["t_ud_pkr"] * m_pust * Ksl_ver ** 0.23
    R["t_f_pkr"] = 41.5 * m_pust ** 0.69 * Ksl_ver ** 0.23
    gamma_f_pkr = 20.0  # 20–25 % трудоёмкости ПКР приходится на фюзеляж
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


def calc_serial(m_pl, Ksl_ver, C_dv_mln, Ns):
    """Затраты на серийное производство при выпуске N вертолетов.
    ПКИ 2-й группы не зависят от серийности: Цпги2 = kПГИ2 × Цпги1.N=2."""
    results = {}
    k0 = Ksl_ver ** 0.17
    T_ud_2 = 3327.58 * m_pl ** (-0.44) * N_pgi2 ** (-0.31)
    C_pl_2 = T_ud_2 * m_pl * k0 * r_pl * 100.0 / S_pl
    C_pgi2_fixed = k_pgi2 * k_pgi1 * C_pl_2

    for N in Ns:
        R = {"N": N}
        R["T_pl_ud_N"] = 3327.58 * m_pl ** (-0.44) * N ** (-0.31)
        R["T_pl_N"] = R["T_pl_ud_N"] * m_pl * k0
        R["T_lop_N"] = k_lop * R["T_pl_N"]
        R["C_pl_N"] = R["T_pl_N"] * r_pl * 100.0 / S_pl
        R["C_lop_N"] = k_lop * R["C_pl_N"]
        R["C_pgi1_N"] = k_pgi1 * R["C_pl_N"]
        R["C_pgi2"] = C_pgi2_fixed
        R["C_dv_sum"] = C_dv_mln * 1e6 * n_dv
        R["C_poln_N"] = (R["C_pl_N"] + R["C_lop_N"] + R["C_pgi1_N"]
                         + R["C_pgi2"] + R["C_dv_sum"])
        R["Cv_N"] = R["C_poln_N"] * R_ren
        for k in ("C_pl_N", "C_lop_N", "C_pgi1_N", "C_pgi2", "C_dv_sum",
                  "C_poln_N", "Cv_N"):
            R[k + "_mln"] = R[k] / 1e6
        results[N] = R
    return results


def calc_hour_cost(m_pust, Q, n_pers, Cv_mln, kr_factor=2.0, P=P_profit):
    """Себестоимость летного часа (собственный вертолет). Для беспилотного
    патрульного варианта статья ЗП — оплата труда персонала НПУ."""
    R = {"P": P}
    Cv = Cv_mln * 1e6
    R["A_la"] = Cv / T_am
    R["KR_la"] = kr_factor * R["A_la"]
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
    R["Clch"] = R["Slch"] * (1.0 + P)
    return R


def calc_lease(Cv_mln, hour):
    """Финансовый лизинг: платеж за k-й квартал складывается из возмещения
    стоимости Цв/Nкв и процентов по остатку задолженности (формула 8.45)."""
    R = {"rows": []}
    Cv = Cv_mln * 1e6
    R["N_kv"] = T_liz * m_kv
    T_kv = T_nal / m_kv                 # налёт за квартал, ч
    for k in range(1, R["N_kv"] + 1):
        PL = Cv / R["N_kv"] + (Cv - (k - 1) * Cv / R["N_kv"]) * i_lease / m_kv
        Lf = PL / T_kv
        base = (Lf + hour["KR_la"] + hour["GSM"] + hour["Z_lps"]
                + hour["Z_ns"] + hour["NZ"] + hour["TO"])
        Slch = base / (1.0 - k_AE - k_PR)
        R["rows"].append({"k": k, "PL_f": PL, "Lf": Lf, "Slch_lease": Slch,
                          "Clch_lease": Slch * (1.0 + hour["P"])})
    R["PL_f_first"] = R["rows"][0]["PL_f"]
    R["PL_f_last"] = R["rows"][-1]["PL_f"]
    R["PL_sum"] = sum(r["PL_f"] for r in R["rows"])
    R["Lf_mean"] = sum(r["Lf"] for r in R["rows"]) / len(R["rows"])
    R["Slch_lease_mean"] = (sum(r["Slch_lease"] for r in R["rows"])
                            / len(R["rows"]))
    R["Clch_lease_mean"] = (sum(r["Clch_lease"] for r in R["rows"])
                            / len(R["rows"]))
    return R


def calc_patrol(params, Clch):
    """Одноэтапная патрульная операция с САИСЦ (формулы 8.51–8.56).

    Взлёт, набор высоты H, перелёт до района патрулирования (L_б) и обратно
    на крейсерской скорости, патрулирование на экономической скорости.
    Производительность определяется полосой наблюдения САИСЦ.
    """
    Q_r = params["Q"]                     # крейсерский расход, кг/ч
    Q_er = Q_r * K_er                     # расход при патрулировании, кг/ч
    G_otz = 0.5 * Q_r                     # остаточный запас топлива (30 мин), кг
    V_fr = params["V_cr"]
    t_n = H_pat / (Vy_p * 3600.0)
    t_s = H_pat / (Vy_s * 3600.0)
    t_aux = t_z + t_v + t_n + t_s
    rows = {}
    for Lb in Lb_list:
        R = {"Lb": Lb}
        R["t_tr"] = 2.0 * Lb / V_fr
        R["t_fr"] = (G_t - R["t_tr"] * Q_r - G_otz) / Q_er
        R["L_fr"] = V_fp * R["t_fr"]
        R["S_fr"] = R["L_fr"] * B_pol
        R["t_pol"] = t_aux + R["t_tr"] + R["t_fr"]
        R["Ptr"] = R["S_fr"] / R["t_pol"]
        R["C_to"] = Clch * R["t_pol"]
        R["C_km2"] = R["C_to"] / R["S_fr"]
        rows[Lb] = R
    limits = {
        "Q_er": Q_er, "G_otz": G_otz, "t_aux": t_aux, "t_n": t_n, "t_s": t_s,
        "m_vzl_to": params["m_pust"] + params["m_sl"] + m_cel + G_t,
        "Lb_max_transit": (G_t - G_otz) * V_fr / Q_r / 2.0,
    }
    return rows, limits


def _npv(flows, rate):
    return sum(f / (1.0 + rate) ** t for t, f in enumerate(flows))


def _irr(flows):
    """ВНД: норма дисконта, при которой ЧДД = 0 (поиск с сменой знака)."""
    grid = [i / 100.0 for i in range(-99, 1001)]
    prev_x, prev_v = grid[0], _npv(flows, grid[0])
    lo = hi = None
    for x in grid[1:]:
        v = _npv(flows, x)
        if prev_v == 0.0:
            return prev_x
        if prev_v * v < 0.0:
            lo, hi = prev_x, x
            break
        prev_x, prev_v = x, v
    if lo is None:
        return float("nan")
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if _npv(flows, lo) * _npv(flows, mid) <= 0.0:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def npv_cum(flows):
    """Накопленный ЧДД по годам."""
    cum, s = [], 0.0
    for t, f in enumerate(flows):
        s += f / (1.0 + E_disc) ** t
        cum.append(s)
    return cum


def _payback(flows):
    """Срок окупаемости (лет) по накопленному ЧДД либо None, если ЧДД
    не достигает нуля в пределах расчётного периода."""
    cum, s = [], 0.0
    for t, f in enumerate(flows):
        s += f / (1.0 + E_disc) ** t
        cum.append(s)
    for t in range(1, len(cum)):
        if cum[t - 1] < 0.0 <= cum[t]:
            return (t - 1) + (-cum[t - 1]) / (cum[t] - cum[t - 1])
    return None


def calc_investments(Cv_mln, Slch, Clch, Tch_ds):
    results = {}
    Z0 = K_vert * Cv_mln * 1e6

    for Tch_d in Tch_ds:
        R = {"Tch_d": Tch_d, "Z0": Z0}
        hours = K_ld * Tch_d * K_vert          # налёт парка за год, ч
        R["hours"] = hours
        R["Z_t"] = Slch * hours
        R["R_t"] = Clch * hours
        R["Pt"] = R["R_t"] - R["Z_t"]
        flows = [-Z0] + [R["Pt"]] * T_hor
        cum, s = [], 0.0
        for t, f in enumerate(flows):
            s += f / (1.0 + E_disc) ** t
            cum.append(s)
        R["flows"] = flows
        R["cum_npv"] = cum
        R["NPV"] = cum[-1]
        R["DVP"] = sum(f / (1.0 + E_disc) ** t for t, f in enumerate(flows) if t > 0)
        R["DKV"] = Z0
        R["ID"] = R["DVP"] / R["DKV"]
        R["IRR"] = _irr(flows)
        R["Tok"] = _payback(flows)
        results[Tch_d] = R
    return results


def calc_sensitivity(params, serial, Cv_base_mln, hour):
    """Влияние мероприятий на ЧДД парка при Тч/д = 5 ч/д (10 лет).

    Цена лётного часа принимается неизменной и равной базовой (определяется
    рынком патрульных услуг); мероприятия изменяют капитальные и текущие
    затраты эксплуатанта. Исключение — мера «норма прибыли», где цена
    растёт пропорционально себестоимости (затратный принцип).
    """
    hours = K_ld * Tch_d_base * K_vert
    Z0 = K_vert * Cv_base_mln * 1e6
    Clch_base = hour["Clch"]

    def flows_at(Cv_mln, Slch, Clch=Clch_base, Tch_d=Tch_d_base):
        return ([-K_vert * Cv_mln * 1e6]
                + [(Clch - Slch) * K_ld * Tch_d * K_vert] * T_hor)

    def eval_at(Cv_mln, Slch, Clch=Clch_base, Tch_d=Tch_d_base):
        fl = flows_at(Cv_mln, Slch, Clch, Tch_d)
        return {"NPV": _npv(fl, E_disc), "Tok": _payback(fl),
                "cum": [v / 1e6 for v in npv_cum(fl)]}

    def hour_at(N, kr_factor=2.0):
        return calc_hour_cost(params["m_pust"], params["Q"], params["n_pers"],
                              serial[N]["Cv_N_mln"], kr_factor=kr_factor)

    sens = {"base": dict({"Cv": Cv_base_mln, "Slch": hour["Slch"],
                          "Clch": Clch_base}, **eval_at(Cv_base_mln, hour["Slch"]))}
    sens["series"] = [
        dict({"N": N, "Cv": serial[N]["Cv_N_mln"], "Slch": hour_at(N)["Slch"]},
             **eval_at(serial[N]["Cv_N_mln"], hour_at(N)["Slch"]))
        for N in N_sens]
    h_kr = hour_at(N_base, kr_factor=1.5)          # затраты на КР ниже на 25 %
    sens["kr"] = dict({"Cv": Cv_base_mln, "Slch": h_kr["Slch"], "Clch": Clch_base},
                      **eval_at(Cv_base_mln, h_kr["Slch"]))
    sens["profit"] = [
        dict({"P": P, "Clch": hour["Slch"] * (1.0 + P)},
             **eval_at(Cv_base_mln, hour["Slch"], hour["Slch"] * (1.0 + P)))
        for P in (0.15, 0.20, 0.25, 0.30)]
    # совместно: серия 50 шт., затраты на КР ниже на 25 %, цена часа +25 %
    N_c = N_sens[-1]
    h_c = hour_at(N_c, kr_factor=1.5)
    sens["combo"] = dict({"N": N_c, "Cv": serial[N_c]["Cv_N_mln"],
                          "Slch": h_c["Slch"], "Clch": Clch_base * 1.25},
                         **eval_at(serial[N_c]["Cv_N_mln"], h_c["Slch"],
                                   Clch_base * 1.25))
    # окупаемость: норма прибыли, цена часа и интенсивность эксплуатации
    sens["P_be"] = Z0 / (ANN * hours * hour["Slch"])
    # налёт (ч/д), при котором ЧДД = 0 в базовом варианте
    sens["Tchd_be_base"] = Z0 / (ANN * K_ld * K_vert * (Clch_base - hour["Slch"]))
    sens["Clch_be_combo"] = h_c["Slch"] + K_vert * serial[N_c]["Cv_N_mln"] * 1e6 / (ANN * hours)
    sens["Tchd_be"] = (K_vert * serial[N_c]["Cv_N_mln"] * 1e6
                       / (ANN * (Clch_base * 1.25 - h_c["Slch"]) * K_ld * K_vert))
    return sens


def run():
    out = {"norms": {
        "USD": USD, "r_pkr": r_pkr, "S_pkr": S_pkr, "r_op": r_op, "S_op": S_op,
        "r_isp": r_isp, "S_isp": S_isp, "t_dov": t_dov, "K_pr": K_pr,
        "r_pl": r_pl, "S_pl": S_pl, "k_lop": k_lop, "k_pgi1": k_pgi1,
        "k_pgi2": k_pgi2, "R_ren": R_ren, "N_list": N_list, "N_base": N_base,
        "N_pgi2": N_pgi2, "T_am": T_am, "C_gsm": C_gsm, "C_pers": C_pers,
        "K_sn": K_sn, "r_to": r_to, "k_AE": k_AE, "k_PR": k_PR,
        "P_profit": P_profit, "i_lease": i_lease, "m_kv": m_kv, "T_liz": T_liz,
        "T_nal": T_nal, "H_pat": H_pat, "B_pol": B_pol, "G_t": G_t, "V_fp": V_fp,
        "K_er": K_er, "Vy_p": Vy_p, "Vy_s": Vy_s, "t_z": t_z, "t_v": t_v,
        "Lb_list": Lb_list, "K_vert": K_vert, "K_ld": K_ld, "T_hor": T_hor,
        "E_disc": E_disc, "Tch_d_list": Tch_d_list, "Tch_d_base": Tch_d_base,
        "n_dv": n_dv, "m_cel": m_cel, "ANN": ANN,
    }}
    masses_p = load_project_masses()
    Ns = N_list + N_sens

    for label, params in (("project", project), ("prototype", prototype)):
        O = {"params": dict(params)}
        O["params"]["C_dv_mln"] = params["C_dv_usd"] * USD / 1e6

        # --- сложность конструкции
        if label == "project":
            O["masses"] = [{"name": k, "m": masses_p[k], "Ksl": v}
                           for k, v in ksl_project.items()]
            m_excl = sum(masses_p[k] for k in m_pl_excl)
            O["Ksl_ver"] = calc_Ksl(O["masses"], params["m_pust"])
            O["m_pust_sum"] = sum(d["m"] for d in O["masses"])
        else:
            # у серийного прототипа все агрегаты применяются без изменений
            O["masses"] = []
            O["Ksl_ver"] = 1.0
            m_excl = sum(proto_excl.values())

        # --- планер с системами (без винтов, АП, трансмиссии и силовой установки)
        O["m_pl"] = params["m_pust"] - m_excl

        # --- разработка, серия
        O["dev"] = calc_development(params["m_pust"], O["Ksl_ver"])
        O["serial"] = calc_serial(O["m_pl"], O["Ksl_ver"],
                                  O["params"]["C_dv_mln"], Ns)
        O["Cv_base_mln"] = O["serial"][N_base]["Cv_N_mln"]

        # --- эксплуатация
        O["hour"] = calc_hour_cost(params["m_pust"], params["Q"],
                                   params["n_pers"], O["Cv_base_mln"])
        O["lease"] = calc_lease(O["Cv_base_mln"], O["hour"])
        O["patrol"], O["patrol_limits"] = calc_patrol(params, O["hour"]["Clch"])
        O["invest"] = calc_investments(O["Cv_base_mln"], O["hour"]["Slch"],
                                       O["hour"]["Clch"], Tch_d_list)
        O["sens"] = calc_sensitivity(params, O["serial"], O["Cv_base_mln"],
                                     O["hour"])
        out[label] = O
    return out


if __name__ == "__main__":
    results = run()
    out_path = os.path.join(SCRIPT_DIR, "results_economics_ka226t_bo.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"Results saved to {out_path}")
    for label in ("project", "prototype"):
        O = results[label]
        print(f"\n=== {O['params']['name']} ===")
        print(f"  Kсл.вер = {O['Ksl_ver']:.4f}; m_пл = {O['m_pl']:.1f} кг")
        print(f"  Цразр = {O['dev']['C_razr_price']/1e6:.1f} млн руб")
        for N in N_list:
            print(f"  Цв(N={N:>2}) = {O['serial'][N]['Cv_N_mln']:.1f} млн руб")
        print(f"  Слч = {O['hour']['Slch']:.0f} руб/ч;  Цлч = {O['hour']['Clch']:.0f} руб/ч")
        ls = O["lease"]
        print(f"  Лизинг: ПЛф 1-й = {ls['PL_f_first']/1e6:.2f} млн руб/кв, "
              f"последний = {ls['PL_f_last']/1e6:.2f} млн руб/кв; "
              f"Слч.лиз ср = {ls['Slch_lease_mean']:.0f} руб/ч")
        lim = O["patrol_limits"]
        print(f"  ПАТРУЛЬ: Q_эр = {lim['Q_er']:.1f} кг/ч; "
              f"m_взл вылета = {lim['m_vzl_to']:.0f} кг")
        for Lb in Lb_list:
            r = O["patrol"][Lb]
            print(f"    L_б={Lb:>3} км: t_пол={r['t_pol']:.2f} ч, t_фр={r['t_fr']:.2f} ч, "
                  f"S={r['S_fr']:.1f} км², П={r['Ptr']:.1f} км²/ч, "
                  f"Ц={r['C_km2']:.0f} руб/км²")
        for Tch in Tch_d_list:
            inv = O["invest"][Tch]
            tok = f"{inv['Tok']:.1f} лет" if inv["Tok"] is not None else "> 10 лет"
            print(f"  ЧДД({Tch} ч/д) = {inv['NPV']/1e6:.1f} млн руб, ИД={inv['ID']:.3f}, "
                  f"ВНД={inv['IRR']*100:.1f} %, Ток={tok}")
        s = O["sens"]
        print(f"  Чувствительность (5 ч/д): N=50 → {s['series'][-1]['NPV']/1e6:.0f} млн; "
              f"КР −25 % → {s['kr']['NPV']/1e6:.0f} млн; "
              f"П=25 % → {s['profit'][2]['NPV']/1e6:.0f} млн; "
              f"комбинация → {s['combo']['NPV']/1e6:.0f} млн; "
              f"П_беф = {s['P_be']*100:.1f} %; Тч/д_беф(комб) = {s['Tchd_be']:.1f}; "
              f"Тч/д_беф(база) = {s['Tchd_be_base']:.1f}")
