#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Объемная визуализация узла крепления бортового оборудования САИСЦ.

Рис. 2 записки (изометрия):
  а — общий вид узла в изометрии (рама, кронштейны, шпангоуты, блоки);
  б — узел крепления блока крупным планом (кронштейн, рама,
      виброизолятор, блок).
Шрифт — Times New Roman (как в пояснительной записке).
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d import proj3d
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.normpath(os.path.join(SCRIPT_DIR, os.pardir))
OUT = os.path.join(BASE_DIR, "figures")
os.makedirs(OUT, exist_ok=True)

plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif']
plt.rcParams['axes.unicode_minus'] = False

# палитра (различима в градациях серого)
C_RAMA_F, C_RAMA_E = '#9db8d9', '#1f4e79'       # рама (уголки)
C_KR_F, C_KR_E = '#dce6f1', '#1f4e79'           # кронштейн
C_SH_F, C_SH_E = '#c8c8c8', '#555555'           # шпангоут
C_BLK_F, C_BLK_E = '#f5e1c4', '#8a6d3b'         # блоки
C_VIB_F, C_VIB_E = '#2e7d32', '#1b4d1e'         # виброизолятор
C_BOLT = '#333333'


def box_faces(x, y, z, dx, dy, dz):
    """Грани параллелепипеда: (x,y,z) — угол, (dx,dy,dz) — размеры, мм."""
    v = np.array([[x, y, z], [x + dx, y, z], [x + dx, y + dy, z],
                  [x, y + dy, z], [x, y, z + dz], [x + dx, y, z + dz],
                  [x + dx, y + dy, z + dz], [x, y + dy, z + dz]])
    idx = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6),
           (1, 2, 6, 5), (0, 3, 7, 4)]
    return [v[list(i)] for i in idx]


def add_box(ax, x, y, z, dx, dy, dz, fc, ec, lw=0.7, alpha=1.0):
    ax.add_collection3d(Poly3DCollection(box_faces(x, y, z, dx, dy, dz),
                                         facecolors=fc, edgecolors=ec,
                                         linewidths=lw, alpha=alpha))


def add_angle(ax, x, y, z, length, orient, t=25.0, fc=C_RAMA_F, ec=C_RAMA_E):
    """Уголок 25×25 как два бруска (полка + стенка), length в мм.
    orient: 'x+' — вдоль X вниз-внутрь, 'y+' — вдоль Y, 'x-' / 'y-' — зеркально."""
    if orient == 'x+':
        add_box(ax, x, y, z, length, t, 3, fc, ec)
        add_box(ax, x, y, z, length, 3, t, fc, ec)
    elif orient == 'x-':
        add_box(ax, x, y, z, length, t, 3, fc, ec)
        add_box(ax, x, y, z - t + 3, length, 3, t, fc, ec)
    elif orient == 'y+':
        add_box(ax, x, y, z, t, length, 3, fc, ec)
        add_box(ax, x, y, z, 3, length, t, fc, ec)
    elif orient == 'y-':
        add_box(ax, x, y, z, t, length, 3, fc, ec)
        add_box(ax, x, y, z - t + 3, 3, length, t, fc, ec)


def add_bulkhead(ax, x, y0, z0, h, w_axis='y'):
    """Шпангоут: вертикальная пластина со штриховкой (имитация сеткой)."""
    ys = np.linspace(y0, y0 + h, 13)
    if w_axis == 'y':
        for i in range(len(ys) - 1):
            add_box(ax, x, ys[i], z0, 6, ys[i + 1] - ys[i] - 1.5, 210,
                    C_SH_F, C_SH_E, lw=0.35, alpha=0.55)


Lr, Br, UG = 500.0, 400.0, 25.0          # рама и полка уголка, мм
H_PL = 210.0                              # высота шпангоута, мм
Z0 = 0.0                                  # уровень рамы

fig = plt.figure(figsize=(16.2, 7.6))

# ============================================================
# а) общий вид в изометрии
# ============================================================
ax = fig.add_subplot(1, 2, 1, projection='3d')
ax.set_proj_type('ortho')

# шпангоуты (два смежных)
add_bulkhead(ax, -8, -10, -60, Br + 20)
add_bulkhead(ax, Lr + 2, -10, -60, Br + 20)

# кронштейны: горизонтальная полка от шпангоута + вертикальная щека
for sx, sy in ((0, 0), (0, Br - 40), (Lr - 60, 0), (Lr - 60, Br - 40)):
    add_box(ax, sx, sy, Z0 - 14, 60, 40, 14, C_KR_F, C_KR_E, lw=0.8)
    vx = sx if sx == 0 else sx + 60 - 12
    add_box(ax, vx, sy, Z0 - 14, 12, 40, 96, C_KR_F, C_KR_E, lw=0.8)

# рама: продольные и поперечные уголки
add_angle(ax, 8, 0, Z0, Lr - 16, 'x+')
add_angle(ax, 8, Br - UG + 3, Z0, Lr - 16, 'x-')
for x in (60, 225, 460):
    add_angle(ax, x, UG, Z0, Br - 2 * UG, 'y+', fc='#8aa4cc')

# блоки: (x, y, dx, dy, dz, подпись)
BLOCKS = [(70, 65, 220, 160, 90, 'БВ-1 (ZE-VC, 3,3 кг)'),
          (300, 60, 117, 67, 38, 'АПД (MPU5, 0,39 кг)'),
          (255, 260, 240, 150, 60, 'БВ-2 (RE1600M, 2,04 кг)'),
          (70, 260, 180, 120, 60, 'БВП (SynQor, 1,0 кг)')]
Z_BOT = Z0 + UG + 38                     # низ блоков = верх обойм опор
LABELS = []
for x, y, dx, dy, dz, label in BLOCKS:
    # виброизоляторы (4 шт, по углам блока)
    for vx in (x + 15, x + dx - 27):
        for vy in (y + 15, y + dy - 27):
            add_box(ax, vx, vy, Z0 + UG, 12, 12, 6, C_VIB_F, C_VIB_E, lw=0.5)
            add_box(ax, vx + 1, vy + 1, Z0 + UG + 6, 10, 10, 26,
                    C_VIB_F, C_VIB_E, lw=0.5)
            add_box(ax, vx, vy, Z_BOT - 6, 12, 12, 6, C_VIB_F, C_VIB_E,
                    lw=0.5)
    add_box(ax, x, y, Z_BOT, dx, dy, dz, C_BLK_F, C_BLK_E, lw=1.0)
    LABELS.append((x + dx / 2 - 30, y - 14, Z_BOT + dz + 24, label))

# подписи поверх геометрии: проекция в плоскость экрана (2D-аннотации)
def label_2d(ax_, lx, ly, lz, text_, dx_pts=0, dy_pts=0, fs=8.5):
    x2, y2, _ = proj3d.proj_transform(lx, ly, lz, ax_.get_proj())
    ax_.annotate(text_, xy=(x2, y2), xytext=(dx_pts, dy_pts),
                 textcoords='offset points', ha='center', va='bottom',
                 fontsize=fs, color='#333333', zorder=20,
                 annotation_clip=False)


for lx, ly, lz, label in LABELS:
    if label.startswith("АПД"):
        ax.text2D(0.56, 0.82, label, transform=ax.transAxes, fontsize=8.5,
                  color='#333333', ha='left', va='bottom')
    else:
        label_2d(ax, lx, ly, lz, label, 0, 14)
label_2d(ax, Lr / 2, -12, Z0 - 24, 'шпангоуты (2 шт.)', 0, -6, 9)
label_2d(ax, 250, Br + 30, Z0 - 6, 'рама: уголок 25×25×3 АМг6', 0, -6, 9)
ax.set_xlim(-40, 560)
ax.set_ylim(-70, 470)
ax.set_zlim(-80, 320)
ax.set_box_aspect((600, 540, 400))
ax.view_init(elev=42, azim=-58)
ax.set_axis_off()
ax.set_title('а) общий вид узла (изометрия)', fontsize=11, pad=0)

# ============================================================
# б) узел крепления блока крупным планом
# ============================================================
ax2 = fig.add_subplot(1, 2, 2, projection='3d')
ax2.set_proj_type('ortho')

# шпангоут (слева)
add_bulkhead(ax2, -14, -10, -60, 200)

# кронштейн: полка + щека + косынка
add_box(ax2, 0, 0, -14, 60, 40, 14, C_KR_F, C_KR_E, lw=0.9)
add_box(ax2, 0, 0, -14, 12, 40, 96, C_KR_F, C_KR_E, lw=0.9)
add_box(ax2, 12, 12, -14, 44, 16, 8, C_KR_F, C_KR_E, lw=0.7)

# болты к шпангоуту (2 шт) — головки на щеке
for yb in (8, 28):
    add_box(ax2, -4, yb, 10, 10, 8, 8, '#606060', C_BOLT, lw=0.6)

# рама: продольный уголок + поперечина
add_angle(ax2, 8, 0, 0, 340, 'x+')
add_angle(ax2, 90, UG, 0, 150, 'y+', fc='#8aa4cc')

# виброизоляторы (4 шт под блоком), передний — крупно с ребрами
for vx, vy, big in ((95, 45, True), (95, 150, False), (255, 45, False),
                    (255, 150, False)):
    add_box(ax2, vx, vy, UG, 34, 34, 6, C_VIB_F, C_VIB_E, lw=0.8)
    add_box(ax2, vx + 3, vy + 3, UG + 6, 28, 28, 26, C_VIB_F, C_VIB_E,
            lw=0.8)
    if big:
        for k in range(4):
            add_box(ax2, vx + 3, vy + 3 + 2 + k * 6, UG + 6, 28, 2, 26,
                    '#57a05c', C_VIB_E, lw=0.35)
    add_box(ax2, vx, vy, UG + 32, 34, 34, 6, C_VIB_F, C_VIB_E, lw=0.8)
    add_box(ax2, vx + 8, vy + 8, UG + 38, 14, 14, 5, '#606060', C_BOLT,
            lw=0.5)

# блок над виброизоляторами
add_box(ax2, 70, 30, UG + 38, 220, 160, 90, C_BLK_F, C_BLK_E, lw=1.0)
label_2d(ax2, 180, 110, UG + 128 + 6, 'БВ-1 (ZE-VC)', 0, 8, 9.5)
ax2.text2D(0.13, 0.14, 'кронштейн (2 болта М6)', transform=ax2.transAxes,
           fontsize=8.5, color='#333333', ha='left', va='bottom')
label_2d(ax2, 100, 16, UG + 16, 'виброизолятор', -8, -20, 8.5)
label_2d(ax2, 260, 70, -30, 'уголок 25×25×3', 30, -6, 8.5)
ax2.text2D(0.30, 0.78, 'шпангоут', transform=ax2.transAxes, fontsize=8.5,
           color='#333333', ha='left', va='bottom')
ax2.set_xlim(-40, 340)
ax2.set_ylim(-50, 230)
ax2.set_zlim(-60, 260)
ax2.set_box_aspect((380, 280, 320))
ax2.view_init(elev=24, azim=-62)
ax2.set_axis_off()
ax2.set_title('б) узел крепления блока (крупный план)', fontsize=11, pad=0)

fig.subplots_adjust(left=0.0, right=1.0, top=0.96, bottom=0.02)
fig.savefig(os.path.join(OUT, "fig_agr_5_iso.png"), dpi=200)
plt.close(fig)
print("сохранено:", os.path.join(OUT, "fig_agr_5_iso.png"))
