#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Прочностной и вибрационный расчет узла крепления бортового оборудования
САИСЦ патрульного вертолета Ка-226Т (агрегат).

Узел: амортизационная рама бортовой электроники САИСЦ (бортовые
вычислители ZE-VC и RE1600M, аппаратура передачи данных, блок вторичного
электропитания) на четырех кронштейнах, закрепленных на двух смежных
шпангоутах фюзеляжа. Блоки установлены на раме через резинометаллические
виброизоляторы.

Расчетные случаи:
  А — полет: маневренная перегрузка n_э = 3,5 (АП-29), f = 1,5 -> n_р = 5,25;
  Б — аварийная (грубая) посадка: инерционная перегрузка n_ав = 10;
  В — вибрации от несущих винтов на оборотной и лопастных гармониках.

Результаты сохраняются в results_agregat_saisc.json для генератора Word.
"""

import json
import math
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SCRIPT_DIR, "results_agregat_saisc.json")

G = 9.81
ZETA_DEF = 0.08          # относительное демпфирование резинового виброизолятора


def f_mu(eta, zeta=ZETA_DEF):
    """Коэффициент передачи виброизолятора при отношении частот eta."""
    d = 2.0 * zeta * eta
    return math.sqrt(1.0 + d * d) / math.sqrt((1.0 - eta * eta) ** 2 + d * d)


def angle_section(a, t):
    """Геометрия равнополочного уголка: площадь, центр тяжести, Ix, W."""
    rects = [(a, t, 0.0), (t, a - t, t)]        # полка + стенка, мм (b, h, y)
    A = sum(b * h for b, h, _ in rects)
    yc = sum(b * h * (y + h / 2) for b, h, y in rects) / A
    Ix = sum(b * h ** 3 / 12.0 + b * h * (y + h / 2 - yc) ** 2
             for b, h, y in rects)
    return A, yc, Ix, Ix / max(yc, a - yc)


R = {}   # результаты

# ============================================================
# 1. Исходные данные
# ============================================================
# Несущие винты (Пз-2...5, Пз-6): omegaR = 194 м/с, R = 6,65 м
Omega = 194.0 / 6.65                          # рад/с
f_rot = Omega / (2.0 * math.pi)               # оборотная частота, Гц
HARM = [1, 3, 6, 9, 12]
f_harm = {k: k * f_rot for k in HARM}

# Материалы
MAT = {
    "AMg6": {"name": "АМг6 (плита/профиль)", "sigma_v": 320.0, "sigma_02": 160.0,
             "E": 71_000.0, "rho": 2640.0},
    "30HGSA": {"name": "30ХГСА (термообработанная)", "sigma_v": 1100.0,
               "E": 210_000.0, "rho": 7850.0},
}

# Оборудование (массы — спецчасть, гл. 7; АПД и БВП — оценка по аналогам)
blocks = [
    {"key": "BV1", "name": "БВ-1 — бортовой вычислитель ZE-VC", "m": 3.30,
     "dims": (250, 200, 90), "src": "спецчасть (опубликованные данные)"},
    {"key": "BV2", "name": "БВ-2 — вычислитель RE1600M", "m": 2.04,
     "dims": (220, 150, 40), "src": "спецчасть (опубликованные данные)"},
    {"key": "APD", "name": "АПД — терминал MPU5 (Persistent Systems, "
                         "MANET Wave Relay)", "m": 0.391,
     "dims": (117, 67, 38), "src": "спецчасть, п. 7.5.4 (по опубликованным "
                                   "данным изготовителя)"},
    {"key": "BVP", "name": "БВП — на базе модулей SynQor MCOTS-C-28-28-QT",
     "m": 1.00, "dims": (180, 120, 60),
     "src": "спецчасть, п. 7.5.6 (расчетная масса)"},
]
m_blocks = sum(b["m"] for b in blocks)
N_VIB = 4                                       # виброизоляторов на блок

# Рама: сварная из уголков 25x25x3 АМг6, 400 x 300 мм
L_RAMA, B_RAMA = 0.50, 0.40                     # м, вдоль оси / поперек
A_ug, yc_ug, Ix_ug, W_ug = angle_section(25.0, 3.0)      # мм, мм, мм^4, мм^3
m_pm = A_ug * 1e-6 * MAT["AMg6"]["rho"]                 # кг/м
m_rails = (2 * L_RAMA + 3 * B_RAMA) * m_pm              # продольные + поперечные
m_rama = m_rails + 0.20 + 0.12 + 0.10                   # + площадки, косынки, заклепки

# Кронштейн: фрезерованный из плиты АМг6, двухщечное сечение 2x(40x6)
B_KR, T_KR, L_KR = 40.0, 6.0, 0.06              # ширина щеки, толщина, вылет, м
m_kron = 2 * (0.100 * B_KR * 1e-3 * T_KR * 1e-3) * MAT["AMg6"]["rho"] + 0.05
N_KRON = 4

# Виброизоляторы и крепеж
m_vib_1 = 0.08
m_fast = 0.40
m_unit = m_blocks + m_rama + N_KRON * m_kron + N_VIB * len(blocks) * m_vib_1 + m_fast
m_per_kron = m_unit / N_KRON

# Нагрузки
n_e, f_safety, n_av = 3.5, 1.5, 10.0
n_r = n_e * f_safety
a_lop, a_rot = 0.3, 0.1                          # виброперегрузки, g

# ============================================================
# 2. Статические нагрузки
# ============================================================
P_A = n_r * G * m_per_kron                        # вертикальная, на кронштейн
P_B = n_av * G * m_per_kron                       # аварийная, на кронштейн
P_beam_A = n_r * G * m_blocks / 2.0               # на продольную балку рамы
P_beam_B = n_av * G * m_blocks / 2.0
P_vib_unit = a_lop * G * m_unit                   # вибрационная сила на узел

# ============================================================
# 3. Виброизоляция
# ============================================================
f0 = math.sqrt(f_rot * 3.0 * f_rot)               # между оборотной и лопастной
w0 = 2.0 * math.pi * f0
vib = []
for b in blocks:
    c = w0 * w0 * b["m"] / N_VIB                  # жесткость одного, Н/м
    delta = G * b["m"] / (N_VIB * c)              # статический прогиб, м
    vib.append({**b, "n_vib": N_VIB, "c": c, "delta_mm": delta * 1e3,
                "P_st": b["m"] * G / N_VIB, "P_st_A": n_r * G * b["m"] / N_VIB,
                "P_av": n_av * G * b["m"] / N_VIB})
mu_harm = {k: f_mu(f_harm[k] / f0) for k in HARM}
mu_res = f_mu(1.0)
P_vib_vib = {b["key"]: mu_harm[3] * a_lop * G * b["m"] / N_VIB for b in blocks}

# ============================================================
# 4. Болты М6 крепления кронштейнов (30ХГСА)
# ============================================================
d_b = 6.0
F_b = math.pi * d_b ** 2 / 4.0                    # мм^2
tau_v_bolt = 0.6 * MAT["30HGSA"]["sigma_v"]
n_bolts_kron = 2
e_bolts = 0.08                                    # плечо пары болтов, м
bolt = {
    "d": d_b, "F": F_b, "n": n_bolts_kron, "e": e_bolts,
    "tau_v": tau_v_bolt, "sigma_v": MAT["30HGSA"]["sigma_v"],
    # случай А (срез, вертикальная сила)
    "tau_A": P_A / n_bolts_kron / F_b,
    # случай Б (срез + отрыв пары от момента)
    "tau_B": P_B / n_bolts_kron / F_b,
    "M_B": P_B * L_KR,
    "N_B": P_B * L_KR / e_bolts,
}
bolt["sigma_B"] = bolt["N_B"] / F_b
bolt["sigma_pr_B"] = math.sqrt(bolt["sigma_B"] ** 2 + 3 * bolt["tau_B"] ** 2)
bolt["eta_A"] = tau_v_bolt / bolt["tau_A"]
bolt["eta_B"] = tau_v_bolt / bolt["tau_B"]
bolt["eta_pr_B"] = MAT["30HGSA"]["sigma_v"] / bolt["sigma_pr_B"]

# ============================================================
# 5. Кронштейн (консоль, изгиб в заделке) и его частота
# ============================================================
I_kr = 2.0 * (B_KR * 1e-3 * (T_KR * 1e-3) ** 3 / 12.0)       # м^4
W_kr = 2.0 * (B_KR * 1e-3 * (T_KR * 1e-3) ** 2 / 6.0)        # м^3
kron = {
    "I": I_kr, "W": W_kr, "l": L_KR, "b": B_KR, "t": T_KR,
    "sigma_A": P_A * L_KR / W_kr / 1e6, "sigma_B": P_B * L_KR / W_kr / 1e6,
    "sigma_sm_B": P_B / (d_b * 1e-3 * 2 * T_KR * 1e-3) / 1e6,   # смятие, МПа
}
kron["eta_A"] = MAT["AMg6"]["sigma_v"] / kron["sigma_A"]
kron["eta_B"] = MAT["AMg6"]["sigma_v"] / kron["sigma_B"]

k_kr = 3.0 * MAT["AMg6"]["E"] * 1e6 * I_kr / L_KR ** 3         # Н/м
m_pr_kr = m_per_kron + 0.24 * m_kron
f_kr = math.sqrt(k_kr / m_pr_kr) / (2.0 * math.pi)

# однощечный вариант (проверка на резонанс)
I_1sh = 0.050 * 0.005 ** 3 / 12.0
k_1sh = 3.0 * MAT["AMg6"]["E"] * 1e6 * I_1sh / L_KR ** 3
f_kr_1sh = math.sqrt(k_1sh / m_pr_kr) / (2.0 * math.pi)

# ============================================================
# 6. Продольная балка рамы (балка на двух опорах, сила в середине)
# ============================================================
L_beam = L_RAMA - 2 * 0.03                       # пролет между кронштейнами
beam = {
    "L": L_beam, "W": W_ug * 1e-9,               # W минимальный, м^3
    "M_A": P_beam_A * L_beam / 4.0, "M_B": P_beam_B * L_beam / 4.0,
    "F_2": 2 * A_ug * 1e-6,                       # площадь двух уголков
}
beam["sigma_A"] = beam["M_A"] / beam["W"] / 1e6
beam["sigma_B"] = beam["M_B"] / beam["W"] / 1e6
beam["sigma_N_B"] = P_beam_B / beam["F_2"] / 1e6     # растяжение (аварийная), МПа
beam["eta_A"] = MAT["AMg6"]["sigma_v"] / beam["sigma_A"]
beam["eta_B"] = MAT["AMg6"]["sigma_v"] / beam["sigma_B"]

EI_beam = MAT["AMg6"]["E"] * 1e6 * 2 * Ix_ug * 1e-12
m_pr_beam = 2 * m_pm
f_beam = math.pi ** 2 / L_beam ** 2 * math.sqrt(EI_beam / m_pr_beam) / (2.0 * math.pi)

# ============================================================
# 7. Выносливость болтов
# ============================================================
chi = 0.2                                        # доля переменной нагрузки
sigma_a = chi * P_vib_unit / (N_KRON * n_bolts_kron) / (F_b * 1e-6) / 1e6
sigma_m1 = 0.4 * MAT["30HGSA"]["sigma_v"]
K_f = 3.0                                        # эффективный коэф. концентрации
eta_fat = sigma_m1 / K_f / sigma_a
N_cycles = 20_000 * 3600 * f_harm[3]

# ============================================================
# 8. Итоговая таблица отстройки частот
# ============================================================
tuning = [
    {"el": "Подвес блоков на виброизоляторах", "f": f0,
     "f_exc": f_harm[1], "ratio": f0 / f_harm[1], "lim": 1.3,
     "note": "проход через резонанс при раскрутке НВ кратковременный; "
             "пик ограничен демпфированием (μ_рез = %.1f)" % mu_res},
    {"el": "Кронштейн на шпангоуте", "f": f_kr,
     "f_exc": f_harm[12], "ratio": f_kr / f_harm[12], "lim": 1.3,
     "note": "высшая учитываемая гармоника 12Ω"},
    {"el": "Продольная балка рамы (изгиб)", "f": f_beam,
     "f_exc": f_harm[12], "ratio": f_beam / f_harm[12], "lim": 1.3,
     "note": "вне спектра возбуждения"},
]

R.update({
    "input": {
        "Omega": Omega, "f_rot": f_rot, "f_harm": f_harm, "n_e": n_e,
        "f_safety": f_safety, "n_r": n_r, "n_av": n_av,
        "a_lop": a_lop, "a_rot": a_rot, "zeta": ZETA_DEF,
        "L_rama": L_RAMA, "B_rama": B_RAMA, "L_kr": L_KR, "L_beam": L_beam,
        "A_ug": A_ug, "Ix_ug": Ix_ug, "W_ug": W_ug, "yc_ug": yc_ug,
        "m_pm": m_pm, "m_rails": m_rails, "m_rama": m_rama,
        "m_kron": m_kron, "m_vib_1": m_vib_1, "m_fast": m_fast,
        "m_blocks": m_blocks, "m_unit": m_unit, "m_per_kron": m_per_kron,
        "blocks": blocks, "mat": MAT,
        "e_bolts": e_bolts, "d_bolt": d_b, "F_bolt": F_b,
        "T_am": 20_000,
    },
    "loads": {
        "P_A": P_A, "P_B": P_B, "P_beam_A": P_beam_A, "P_beam_B": P_beam_B,
        "P_vib_unit": P_vib_unit,
    },
    "vibro": {
        "f0": f0, "items": vib, "mu_harm": mu_harm, "mu_res": mu_res,
        "P_vib_per_vib": P_vib_vib,
    },
    "bolt": bolt, "kron": kron,
    "kron_freq": {"f": f_kr, "k": k_kr, "m_pr": m_pr_kr,
                  "f_1sh": f_kr_1sh, "I_1sh": I_1sh},
    "beam": beam, "beam_freq": f_beam,
    "fatigue": {"chi": chi, "sigma_a": sigma_a, "sigma_m1": sigma_m1,
                "K_f": K_f, "eta": eta_fat, "N_cycles": N_cycles},
    "tuning": tuning,
})

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(R, f, ensure_ascii=False, indent=2)

# ------------------------------------------------------------
print("Узел крепления бортового оборудования САИСЦ — расчет")
print("  масса узла: %.2f кг (блоки %.2f, рама %.2f, кронштейны %.2f, "
      "виброизоляторы %.2f, крепеж %.2f)" % (
          m_unit, m_blocks, m_rama, N_KRON * m_kron,
          N_VIB * len(blocks) * m_vib_1, m_fast))
print("  НВ: Omega = %.2f рад/с (%.2f об/мин); гармоники %s Гц" % (
    Omega, Omega * 60 / (2 * math.pi),
    ", ".join("%.2f" % f_harm[k] for k in HARM)))
print("  нагрузки: P_A = %.0f Н, P_B = %.0f Н на кронштейн" % (P_A, P_B))
print("  виброизоляция: f0 = %.2f Гц; μ(Ω)=%.2f μ(3Ω)=%.2f μ(6Ω)=%.3f "
      "μ(9Ω)=%.3f μ(12Ω)=%.3f; μ_рез = %.1f" % (
          f0, mu_harm[1], mu_harm[3], mu_harm[6], mu_harm[9], mu_harm[12],
          mu_res))
print("  болты М6: τ_A = %.2f МПа (η=%.0f), τ_B = %.2f МПа (η=%.0f), "
      "σ_B = %.1f МПа (η=%.0f), приведенное η=%.0f" % (
          bolt["tau_A"], bolt["eta_A"], bolt["tau_B"], bolt["eta_B"],
          bolt["sigma_B"], bolt["eta_B"], bolt["eta_pr_B"]))
print("  кронштейн: σ_A = %.1f МПа (η=%.1f), σ_B = %.1f МПа (η=%.1f); "
      "f = %.1f Гц (1 ст. 50x5: %.1f Гц — резонанс 12Ω)" % (
          kron["sigma_A"], kron["eta_A"], kron["sigma_B"], kron["eta_B"],
          f_kr, f_kr_1sh))
print("  балка: σ_A = %.1f МПа (η=%.1f), σ_B = %.1f МПа (η=%.1f); "
      "f = %.0f Гц" % (beam["sigma_A"], beam["eta_A"], beam["sigma_B"],
                       beam["eta_B"], f_beam))
print("  выносливость болтов: σ_a = %.3f МПа, запас %.0f; циклов %.2e" % (
    sigma_a, eta_fat, N_cycles))
print("Результаты:", OUT)
