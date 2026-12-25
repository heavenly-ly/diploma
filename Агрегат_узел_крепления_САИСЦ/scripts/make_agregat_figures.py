#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Рисунки к узлу крепления бортового оборудования САИСЦ (агрегат).

Рис. 1 — общий вид узла (вид в плане и сечение А-А);
Рис. 2 — расчетные схемы кронштейна и продольной балки рамы;
Рис. 3 — спектр возбуждающих частот НВ и собственные частоты узла;
Рис. 4 — амплитудно-частотная характеристика виброизоляции.
Шрифт — Times New Roman (как в пояснительной записке)."""

import json
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrow, FancyArrowPatch, Rectangle

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.normpath(os.path.join(SCRIPT_DIR, os.pardir))
OUT = os.path.join(BASE_DIR, "figures")
os.makedirs(OUT, exist_ok=True)

with open(os.path.join(SCRIPT_DIR, "results_agregat_saisc.json"),
          encoding="utf-8") as f:
    R = json.load(f)

plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.size'] = 10

C_MAIN = '#1f4e79'      # контуры
C_HATCH = '#8eaadb'
C_MUTED = '#a0332a'
C_VIB = '#2e7d32'
LW = 1.2

INP = R["input"]
VIB = R["vibro"]
F_HARM = {int(k): v for k, v in INP["f_harm"].items()}
F0 = VIB["f0"]


def dim_line(ax, x1, y1, x2, y2, text, off=0, fs=9, vertical=False):
    """Размерная линия со стрелками и текстом."""
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle='<|-|>',
                        mutation_scale=9, color='black', lw=0.8)
    ax.add_patch(a)
    xm, ym = (x1 + x2) / 2, (y1 + y2) / 2
    if vertical:
        ax.text(xm + off, ym, text, ha='left', va='center', fontsize=fs,
                rotation=90)
    else:
        ax.text(xm, ym + off, text, ha='center', va='bottom', fontsize=fs)


def leader(ax, xy, xytext, text):
    ax.annotate(text, xy=xy, xytext=xytext, fontsize=9,
                arrowprops=dict(arrowstyle='-', lw=0.7, color='black'),
                ha='left', va='center')


# ============================================================
# Рис. 1. Общий вид узла: вид в плане + сечение А-А
# ============================================================
NL = chr(10)
Lr, Br = 500, 400                       # рама, мм
UG = 25                                 # полка уголка, мм
BLOCKS = {                              # [x0, y0, w, h] на виде в плане, мм
    "BV1": [45, 40, 220, 160],
    "APD": [300, 35, 117, 67],
    "BV2": [250, 235, 240, 150],
    "BVP": [45, 235, 180, 120],
}
NAMES = {"BV1": "БВ-1" + NL + "(3,3 кг)", "APD": "АПД" + NL + "(0,39 кг)",
         "BV2": "БВ-2" + NL + "(2,04 кг)", "BVP": "БВП" + NL + "(1,0 кг)"}

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.0, 6.6),
                               gridspec_kw=dict(width_ratios=[1.3, 1]))
fig.subplots_adjust(left=0.02, right=0.995, top=0.94, bottom=0.06, wspace=0.06)

# ---- вид в плане
ax1.add_patch(Rectangle((0, 0), Lr, Br, fill=False, lw=LW, ec=C_MAIN))
for y in (0, Br - UG):                                   # продольные уголки
    ax1.add_patch(Rectangle((0, y), Lr, UG, fill=False, lw=0.7, ec=C_MAIN))
for x in (60, 225, 460):                                 # поперечины
    ax1.add_patch(Rectangle((x, UG), UG, Br - 2 * UG, fill=False, lw=0.7,
                           ec=C_MAIN))
for x0 in (-9, Lr):                                      # шпангоуты
    ax1.add_patch(Rectangle((x0, -8), 9, Br + 16, fc='none', ec='black',
                            lw=0.7, hatch='////'))
    ax1.text(x0 + 4.5 if x0 < 0 else x0 + 4.5, Br + 14,
             'шпангоут' if x0 < 0 else '', fontsize=8, ha='center')
for xb in (0, Lr - 62):                                  # кронштейны (в плане)
    for yb in (-8, Br - 33):
        ax1.add_patch(Rectangle((xb + 2, yb), 60, 40, fc='#dce6f1',
                                ec=C_MAIN, lw=0.9))
for key, (x0, y0, w, h) in BLOCKS.items():
    ax1.add_patch(Rectangle((x0, y0), w, h, fill=False, lw=LW, ec='black'))
    ax1.text(x0 + w / 2, y0 + h / 2, NAMES[key], ha='center', va='center',
             fontsize=9.5)
    for dx, dy in ((20, 20), (w - 20, 20), (20, h - 20), (w - 20, h - 20)):
        ax1.add_patch(Rectangle((x0 + dx - 5, y0 + dy - 5), 10, 10,
                                fc=C_VIB, ec='black', lw=0.5))
ax1.plot([250, 250], [Br + 6, Br + 30], lw=0.8, color='black')
ax1.text(250, Br + 34, 'А', ha='center', va='bottom', fontsize=11)
dim_line(ax1, 0, -44, Lr, -44, '500')
dim_line(ax1, Lr + 36, 0, Lr + 36, Br, '400', off=6, vertical=True)
leader(ax1, (500, UG * 0.5), (535, -34), 'кронштейн')
leader(ax1, (105, UG / 2 + 60), (140, Br + 44), 'уголок 25×25×3')
leader(ax1, (60 + 12, 200), (535, 70), 'поперечина')
ax1.set_xlim(-80, 660)
ax1.set_ylim(-90, Br + 90)
ax1.set_aspect('equal')
ax1.axis('off')
ax1.set_title('а) вид в плане', fontsize=11)

# ---- вид сбоку (по стрелке): шпангоут, кронштейн, рама, блоки
HB = {"BV1": 90, "APD": 38}
YB = 50                                 # низ блоков (над виброизоляторами)
fig2_y = 0                               # уровень низа рамы (вид сбоку)
# шпангоуты
for x0 in (-12, Lr):
    ax2.add_patch(Rectangle((x0, -55), 12, 245, fc='none', ec='black', lw=0.7,
                            hatch='////'))
ax2.text(-22, 40, 'шпангоут', fontsize=8.5, rotation=90, va='center',
         ha='center')
# кронштейны (Г-образные, зеркально)
for side in (0, 1):
    xs = 0 if side == 0 else Lr
    d = 1 if side == 0 else -1
    ax2.add_patch(Rectangle((xs if side == 0 else xs - 60, -14), 60, 14,
                            fc='#dce6f1', ec=C_MAIN, lw=1.0))
    ax2.add_patch(Rectangle((xs if side == 0 else xs - 12, -14), 12, 82,
                            fc='#dce6f1', ec=C_MAIN, lw=1.0))
    for yb in (6, 46):                                    # болты М6
        ax2.plot([xs + d * 6], [yb], marker='x', ms=7, mew=1.6, color='black')
    if side == 0:
        ax2.text(xs + 30, -30, 'кронштейн', ha='center', fontsize=8.5)
        ax2.text(xs + 22, 26, '2×М6', fontsize=8)
        dim_line(ax2, 0, -46, 60, -46, '60')
# рама (боковая грань продольного уголка)
ax2.add_patch(Rectangle((60, 0), Lr - 120, UG, fc='none', ec=C_MAIN, lw=1.4))
ax2.text(250, -30, 'рама (уголок 25×25×3)', ha='center', fontsize=8.5)
# виброизоляторы (по 2 в проекции под каждым блоком)
for xz in (85, 225, 320, 400):
    ax2.add_patch(Rectangle((xz - 9, UG), 18, 4, fc=C_VIB, ec='black', lw=0.5))
    ax2.plot([xz, xz], [UG + 4, YB - 4], lw=0.8, color=C_VIB)
    for k in range(5):
        t0 = UG + 4 + (YB - UG - 8) * k / 5
        ax2.plot([xz - 6 + (k % 2) * 12, xz + 6 - (k % 2) * 12],
                 [t0, t0 + (YB - UG - 8) / 5], lw=0.8, color=C_VIB)
    ax2.add_patch(Rectangle((xz - 9, YB - 4), 18, 4, fc=C_VIB, ec='black',
                            lw=0.5))
# блоки
ax2.add_patch(Rectangle((45, YB), 220, HB["BV1"], fill=False, lw=LW, ec='black'))
ax2.text(45 + 110, YB + HB["BV1"] / 2, 'БВ-1 (90)', ha='center', va='center',
         fontsize=9)
ax2.add_patch(Rectangle((300, YB), 117, HB["APD"], fill=False, lw=LW,
                        ec='black'))
ax2.text(300 + 58, YB + HB["APD"] / 2 + 4, 'АПД (MPU5)', ha='center', va='center',
         fontsize=9)
ax2.plot([265, 300], [YB + 90, YB + 90], lw=0.8, color='black')
ax2.text(282, YB + 96, 'зазор', ha='center', fontsize=8)
dim_line(ax2, Lr + 30, YB, Lr + 30, YB + HB["APD"], '38', off=6,
         vertical=True)
dim_line(ax2, -50, UG, -50, YB, '25', off=5, vertical=True)
dim_line(ax2, 0, YB + HB["APD"] + 24, Lr, YB + HB["APD"] + 24, '500')
leader(ax2, (85, (UG + YB) / 2), (150, YB + HB["APD"] + 52),
       'виброизолятор (4 шт на блок)')
ax2.set_xlim(-70, 600)
ax2.set_ylim(-75, 240)
ax2.set_aspect('equal')
ax2.axis('off')
ax2.set_title('б) вид сбоку', fontsize=11)

fig.savefig(os.path.join(OUT, "fig_agr_1_assembly.png"), dpi=200)
plt.close(fig)

# ============================================================
# Рис. 2. Расчетные схемы
# ============================================================
lk = INP["L_kr"] * 1000                  # вылет кронштейна, мм
Lb = INP["L_beam"] * 1000                # пролет балки, мм

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.0, 5.2))
fig.subplots_adjust(left=0.03, right=0.99, top=0.90, bottom=0.12, wspace=0.22)

# ---- кронштейн: консоль
ax1.add_patch(Rectangle((-14, -60), 14, 120, fc='none', ec='black', lw=0.7,
                        hatch='||||'))
ax1.plot([0, 0], [-60, 60], lw=LW, color='black')
ax1.plot([0, lk], [10, 10], lw=2.0, color=C_MAIN)                 # щека сверху
ax1.plot([0, lk], [-10, -10], lw=2.0, color=C_MAIN)               # щека снизу
ax1.plot([lk, lk], [-10, 10], lw=2.0, color=C_MAIN)
ax1.add_patch(FancyArrow(lk, 0, 46, 0, width=1.6, head_width=9, head_length=9,
                         fc=C_MUTED, ec=C_MUTED))
ax1.text(lk + 56, 0, '$P_{расч}$ = 392 Н', va='center', fontsize=10)
for yb in (-14, 14):                                             # болты
    ax1.add_patch(Rectangle((-3, yb - 3.5), 7, 7, fc='white', ec='black',
                            lw=0.7))
dim_line(ax1, 0, -46, lk, -46, '60')
ax1.text(-12, -62, 'шпангоут', fontsize=8.5, rotation=90, va='bottom',
         ha='center')
# эпюра изгибающего момента
ax1.plot([0, lk], [84, 84], lw=0.8, color='black')
ax1.plot([0, 0], [84, 84 - 30], lw=0.8, color=C_MUTED)
ax1.plot([lk, 0], [84, 84 - 30], lw=1.4, color=C_MUTED)
ax1.fill([0, lk, 0], [84, 84 - 30, 84], fc='none', ec=C_MUTED, lw=0.5,
         hatch='///')
ax1.text(8, 84 - 33, '$M$', fontsize=10, color=C_MUTED)
ax1.text(lk + 6, 84 - 28, '23,5 Н·м', fontsize=9, color=C_MUTED, va='top')
ax1.set_xlim(-40, 210)
ax1.set_ylim(-80, 100)
ax1.set_aspect('equal')
ax1.axis('off')
ax1.set_title('а) кронштейн (случай Б)', fontsize=11)

# ---- балка рамы: две опоры, сила в середине
ax1b = ax2
for x in (0, Lb):
    ax1b.add_patch(FancyArrowPatch((x, 0), (x, -22), arrowstyle='-',
                                   mutation_scale=8, lw=0.9, color='black'))
    ax1b.add_patch(Rectangle((x - 4, -26), 8, 4, fc='none', ec='black', lw=0.9))
    ax1b.add_patch(Rectangle((x - 14, -32), 28, 6, fc='none', ec='black',
                             lw=0.7, hatch='///'))
ax1b.plot([0, Lb], [0, 0], lw=2.2, color=C_MAIN)
ax1b.add_patch(FancyArrow(Lb / 2, 64, 0, -52, width=1.6, head_width=9,
                          head_length=9, fc=C_MUTED, ec=C_MUTED))
ax1b.text(Lb / 2 + 8, 66, '$P_{расч}$ = 605 Н', fontsize=10)
dim_line(ax1b, 0, -52, Lb, -52, '440')
# эпюра M («домик»)
y0 = 30
ax1b.plot([0, Lb / 2, Lb], [y0, y0 - 24, y0], lw=0.8, color='black')
ax1b.fill([0, Lb / 2, Lb], [y0, y0 - 24, y0], fc='none', ec=C_MUTED, lw=0.6,
          hatch='///')
ax1b.text(Lb / 2, y0 - 30, '$M_{max}$ = 66,6 Н·м', ha='center', fontsize=9,
          color=C_MUTED)
ax1b.set_xlim(-70, Lb + 70)
ax1b.set_ylim(-70, 80)
ax1b.set_aspect('equal')
ax1b.axis('off')
ax1b.set_title('б) продольная балка рамы', fontsize=11)

fig.savefig(os.path.join(OUT, "fig_agr_2_schemes.png"), dpi=200)
plt.close(fig)

# ============================================================
# Рис. 3. Спектр возбуждения и собственные частоты
# ============================================================
f_kr = R["kron_freq"]["f"]
f_beam = R["beam_freq"]
fig, ax = plt.subplots(figsize=(13.5, 5.6))
fig.subplots_adjust(left=0.09, right=0.98, top=0.90, bottom=0.14)
ax.axvspan(1, F_HARM[12] * 1.06, color='#eef3fa', zorder=0)
ax.text(0.5 * F_HARM[12] * 1.06, 5.4,
        'спектр возбуждения несущих винтов', fontsize=10, ha='center',
        color=C_MAIN)
for k in (1, 3, 6, 9, 12):
    ax.axvline(F_HARM[k], ls='--', lw=1.0, color=C_MAIN, zorder=1)
    ax.text(F_HARM[k] * 1.04, 4.3, '%sΩ = %.1f' % (k if k > 1 else '',
                                                  F_HARM[k]),
            fontsize=9, color=C_MAIN, ha='left', va='center')
ax.axvline(F0, color=C_VIB, lw=1.6)
ax.text(F0 * 1.07, 2.4, 'подвес блоков\n$f_0$ = %.1f Гц' % F0, fontsize=10,
        color=C_VIB, va='center')
for f, name, ytxt in ((f_kr, 'кронштейн\n%.0f Гц' % f_kr, 3.3),
                      (f_beam, 'балка рамы\n%.0f Гц' % f_beam, 1.3)):
    ax.axvline(f, color=C_MUTED, lw=1.6)
    ax.text(f * 1.025, ytxt, name, fontsize=10, color=C_MUTED, va='center')
ax.set_xscale('log')
ax.set_xlim(1, 1000)
ax.set_ylim(0, 5.8)
ax.set_yticks([])
ax.set_xticks([1, 3, 10, 30, 100, 300, 1000])
ax.set_xticklabels(['1', '3', '10', '30', '100', '300', '1000'])
ax.set_xlabel('Частота, Гц')
for s in ('top', 'right', 'left'):
    ax.spines[s].set_visible(False)
fig.savefig(os.path.join(OUT, "fig_agr_3_freq.png"), dpi=200)
plt.close(fig)

# ============================================================
# Рис. 4. АЧХ виброизоляции
# ============================================================
zeta = INP["zeta"]


def mu(f):
    eta = f / F0
    d = 2.0 * zeta * eta
    return math.sqrt(1 + d * d) / math.sqrt((1 - eta * eta) ** 2 + d * d)


fs = [0.01 + 60.0 * i / 1200 for i in range(1201)]
ms = [mu(f) for f in fs]
fig, ax = plt.subplots(figsize=(13.5, 5.8))
fig.subplots_adjust(left=0.08, right=0.98, top=0.90, bottom=0.15)
ax.axhline(1.0, color='#777777', lw=0.8, ls=':')
ax.text(58, 1.12, 'μ = 1', fontsize=9, color='#777777', ha='right')
ax.plot(fs, ms, lw=1.8, color=C_VIB)
for k in (1, 3, 6, 9, 12):
    f = F_HARM[k]
    if f > 60:
        continue
    m = mu(f)
    ax.axvline(f, ls='--', lw=0.9, color=C_MAIN)
    ax.plot([f], [m], 'o', ms=5, color=C_MAIN, zorder=5)
    ax.annotate('%sΩ: μ = %.2f' % (k if k > 1 else '', m), xy=(f, m),
                xytext=(f + 0.8, m + (0.55 if k in (1, 3) else 0.25)),
                fontsize=9, color=C_MAIN,
                arrowprops=dict(arrowstyle='-', lw=0.5, color=C_MAIN))
ax.annotate('резонанс при раскрутке НВ\n(кратковременный, μ_рез = %.1f)' %
            VIB["mu_res"], xy=(F0, VIB["mu_res"]),
            xytext=(F0 + 2.5, VIB["mu_res"] - 0.4), fontsize=9, color=C_MUTED,
            arrowprops=dict(arrowstyle='->', lw=0.7, color=C_MUTED))
ax.set_xlim(0, 60)
ax.set_ylim(0, 7)
ax.set_xlabel('Частота, Гц')
ax.set_ylabel('Коэффициент передачи μ')
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)
fig.savefig(os.path.join(OUT, "fig_agr_4_mu.png"), dpi=200)
plt.close(fig)

print("Рисунки сохранены в", OUT)
for f in sorted(os.listdir(OUT)):
    print("  ", f)
