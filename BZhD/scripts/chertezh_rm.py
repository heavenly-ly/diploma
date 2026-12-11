#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Чертёж рабочего места оператора НПУ БВС Ка-226
Формат А4 альбомный, ГОСТ-стиль
- План кунга К-4320 (вид сверху)
- Эскиз РМ оператора (вид сбоку)
- Основная надпись по ГОСТ 2.104-2006
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Rectangle, Circle, Polygon, Arc
import numpy as np

# ─────────────────────────────────────────────
# Шрифты — DejaVu Sans поддерживает кириллицу
# ─────────────────────────────────────────────
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 8
plt.rcParams['axes.unicode_minus'] = False

# ─────────────────────────────────────────────
# Типы линий по ГОСТ 2.303-68
# ─────────────────────────────────────────────
THICK   = 1.6   # сплошная основная (видимые контуры)
THIN    = 0.5   # сплошная тонкая (размеры, выноски)
DASHDOT = 0.5   # штрихпунктирная (осевые, центровые)

BLACK = '#000000'
GREY_LIGHT = '#F5F7FA'
GREY_FILL  = '#DDE3EA'
OP_COLOR   = '#37474F'   # цвет фигуры оператора

# ─────────────────────────────────────────────
# Создание листа А4 альбомный (297×210 мм)
# ─────────────────────────────────────────────
fig = plt.figure(figsize=(11.69, 8.27), dpi=220)
fig.patch.set_facecolor('white')

ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 297)
ax.set_ylim(0, 210)
ax.set_aspect('equal')
ax.axis('off')

# Рамка чертежа: слева 20 мм (под подшивку), остальные поля 5 мм
outer = Rectangle((20, 5), 272, 200, linewidth=THICK, edgecolor=BLACK, facecolor='none')
ax.add_patch(outer)


# ═══════════════════════════════════════════════════════════════
# ВСПOMОГАТЕЛЬНЫЕ ФУНКЦИИ
# ═══════════════════════════════════════════════════════════════
def draw_dim(ax, x1, y1, x2, y2, text, offset=8, side='top', text_pad=1.5):
    """
    Размерная линия с extension lines, стрелками и текстом.
    side: 'top' / 'bottom' / 'left' / 'right' — направление смещения
    offset: расстояние от объекта до размерной линии (мм на чертеже)
    """
    dx, dy = x2 - x1, y2 - y1
    length = np.hypot(dx, dy)
    if length == 0:
        return
    nx, ny = -dy / length, dx / length
    if side in ('bottom', 'left'):
        nx, ny = -nx, -ny

    # Extension lines (с маленьким зазором от объекта ~1 мм)
    ext_gap = 1.0
    ext_over = 2.0
    ax.plot([x1, x1 + nx * (offset + ext_over)],
            [y1, y1 + ny * (offset + ext_over)],
            color=BLACK, linewidth=THIN)
    ax.plot([x2, x2 + nx * (offset + ext_over)],
            [y2, y2 + ny * (offset + ext_over)],
            color=BLACK, linewidth=THIN)

    # Размерная линия (между точками со смещением)
    dx1, dy1 = x1 + nx * offset, y1 + ny * offset
    dx2, dy2 = x2 + nx * offset, y2 + ny * offset
    ax.plot([dx1, dx2], [dy1, dy2], color=BLACK, linewidth=THIN)

    # Стрелки (треугольники) на концах
    arr_size = 1.5
    # правая стрелка (в точке dx2,dy2)
    t1 = np.arctan2(dy2 - dy1, dx2 - dx1)
    p_arrow_end = (dx2, dy2)
    p_arrow_base = (dx2 - arr_size * np.cos(t1), dy2 - arr_size * np.sin(t1))
    perp = (-np.sin(t1), np.cos(t1))
    half_w = 0.5
    tri_end = Polygon([
        p_arrow_end,
        (p_arrow_base[0] + perp[0] * half_w, p_arrow_base[1] + perp[1] * half_w),
        (p_arrow_base[0] - perp[0] * half_w, p_arrow_base[1] - perp[1] * half_w),
    ], closed=True, facecolor=BLACK, edgecolor=BLACK, linewidth=0)
    ax.add_patch(tri_end)
    # левая стрелка (в точке dx1,dy1)
    p_arrow_end2 = (dx1, dy1)
    p_arrow_base2 = (dx1 + arr_size * np.cos(t1), dy1 + arr_size * np.sin(t1))
    tri_start = Polygon([
        p_arrow_end2,
        (p_arrow_base2[0] + perp[0] * half_w, p_arrow_base2[1] + perp[1] * half_w),
        (p_arrow_base2[0] - perp[0] * half_w, p_arrow_base2[1] - perp[1] * half_w),
    ], closed=True, facecolor=BLACK, edgecolor=BLACK, linewidth=0)
    ax.add_patch(tri_start)

    # Текст — по центру размерной линии
    mid_x = (dx1 + dx2) / 2
    mid_y = (dy1 + dy2) / 2
    angle = np.degrees(np.arctan2(dy, dx))
    if angle > 90 or angle < -90:
        angle += 180
    ax.text(mid_x + nx * text_pad, mid_y + ny * text_pad, text,
            fontsize=7, ha='center', va='center', rotation=angle, rotation_mode='anchor',
            bbox=dict(facecolor='white', edgecolor='none', pad=0.8))


def leader(ax, x_obj, y_obj, x_text, y_text, num):
    """Линия-выноса с кружком и номером."""
    ax.plot([x_obj, x_text - 1.5], [y_obj, y_text], color=BLACK, linewidth=THIN)
    circ = Circle((x_text, y_text), 2.2, facecolor='white', edgecolor=BLACK, linewidth=THIN, zorder=5)
    ax.add_patch(circ)
    ax.text(x_text, y_text, str(num), fontsize=6, ha='center', va='center',
            fontweight='bold', zorder=6)


# ═══════════════════════════════════════════════════════════════
# ОСНОВНАЯ НАДПИСЬ (штамп) — ГОСТ 2.104-2006 форма 1 (упрощ.)
# Размеры: 185 × 55 мм, в правом нижнем углу
# ═══════════════════════════════════════════════════════════════
SX = 20 + 272 - 185   # = 107
SY = 5
SW = 185
SH = 55

ax.add_patch(Rectangle((SX, SY), SW, SH, linewidth=THICK, edgecolor=BLACK, facecolor='white'))

# Вертикальные деления штампа
ax.plot([SX + 65, SX + 65], [SY, SY + SH], color=BLACK, linewidth=THIN)
ax.plot([SX + 65 + 70, SX + 65 + 70], [SY, SY + SH], color=BLACK, linewidth=THIN)

# Правая колонка — лист/листов (4 строки)
right_x = SX + 65 + 70
for i in range(1, 4):
    y = SY + SH * i / 4
    ax.plot([right_x, SX + SW], [y, y], color=BLACK, linewidth=THIN)
ax.text(right_x + 25, SY + SH * 7/8, 'Лист', fontsize=6, ha='center', va='center')
ax.text(right_x + 25, SY + SH * 5/8, '1', fontsize=9, ha='center', va='center', fontweight='bold')
ax.text(right_x + 25, SY + SH * 3/8, 'Листов', fontsize=6, ha='center', va='center')
ax.text(right_x + 25, SY + SH * 1/8, '1', fontsize=9, ha='center', va='center', fontweight='bold')

# Средняя колонка — наименование, обозначение, масштаб, разработал
mid_x = SX + 65
mid_w = 70
# Делим по горизонтали: 8, 8, 8, 8, 8, 8, 9, 8 = 65... упростим — 4 строки
rows = [8, 8, 8, 8, 8, 8, 7]
y_cur = SY + SH
for h in rows[:-1]:
    y_cur -= h
    ax.plot([mid_x, mid_x + mid_w], [y_cur, y_cur], color=BLACK, linewidth=THIN)

# Содержимое средней колонки
ax.text(mid_x + mid_w/2, SY + SH - 4, 'Рабочее место оператора',
        fontsize=7, ha='center', va='center')
ax.text(mid_x + mid_w/2, SY + SH - 12, 'НПУ БВС Ка-226',
        fontsize=7, ha='center', va='center')
ax.text(mid_x + 3, SY + SH - 24, 'Масштаб', fontsize=5, ha='left', va='center')
ax.text(mid_x + mid_w - 3, SY + SH - 24, '1:25 / 1:10', fontsize=6, ha='right', va='center')
ax.text(mid_x + 3, SY + SH - 32, 'Разраб.', fontsize=5, ha='left', va='center')
ax.text(mid_x + mid_w - 3, SY + SH - 32, '________', fontsize=6, ha='right', va='center')
ax.text(mid_x + 3, SY + SH - 40, 'Пров.', fontsize=5, ha='left', va='center')
ax.text(mid_x + mid_w - 3, SY + SH - 40, '________', fontsize=6, ha='right', va='center')
ax.text(mid_x + mid_w/2, SY + 3.5, 'БГТУ.464551.001',
        fontsize=6, ha='center', va='center')

# Левая колонка — обозначение (повёрнутое на 90°)
ax.text(SX + 32, SY + SH/2, 'БГТУ.464551.001',
        fontsize=8, ha='center', va='center', rotation=90)


# ═══════════════════════════════════════════════════════════════
# ПЛАН КУНГА (вид сверху) — масштаб 1:25
# Размещение: верхняя часть листа
# ═══════════════════════════════════════════════════════════════
P_X0, P_Y0 = 30, 80
P_W,  P_H  = 235, 115

ax.text(P_X0 + P_W/2, P_Y0 + P_H + 4,
        'План кунга НПУ (вид сверху)',
        fontsize=11, ha='center', va='bottom', fontweight='bold')

SP = 25   # масштаб плана

def rx(mm): return mm / SP

# Кунг К-4320: 4,0 × 2,4 м (внутренние габариты)
kL = rx(4000)   # 160 мм
kW = rx(2400)   # 96 мм

# Центрируем кунг в области плана
kx0 = P_X0 + (P_W - kL) / 2
ky0 = P_Y0 + (P_H - kW) / 2

ax.add_patch(Rectangle((kx0, ky0), kL, kW,
                       linewidth=THICK, edgecolor=BLACK, facecolor=GREY_LIGHT))

# Дверь на правой стене (входная), 800 мм
door_w = rx(800)
door_y = ky0 + (kW - door_w) / 2
# Стираем участок стены (рисуем белым по стене)
ax.plot([kx0 + kL, kx0 + kL], [door_y, door_y + door_w],
        color='white', linewidth=THICK + 0.4)
# Открывающаяся створка
ax.plot([kx0 + kL, kx0 + kL - door_w],
        [door_y, door_y + door_w * 0.25],
        color=BLACK, linewidth=THIN)
arc_door = Arc((kx0 + kL, door_y), 2*door_w, 2*door_w,
               angle=0, theta1=0, theta2=90,
               edgecolor=BLACK, linewidth=THIN)
ax.add_patch(arc_door)

# ─── Оборудование внутри кунга ───
# РМ 1 (оператор управления) — слева
wp1_x = kx0 + 8
wp1_y = ky0 + 10

# Стол оператора 1 (1400 × 800)
ax.add_patch(Rectangle((wp1_x, wp1_y), rx(1400), rx(800),
                       linewidth=THICK, edgecolor=BLACK, facecolor=GREY_FILL))
# Монитор 1 на столе (400 × 200), у задней кромки
ax.add_patch(Rectangle((wp1_x + rx(50), wp1_y + rx(550)), rx(400), rx(200),
                       linewidth=THICK, edgecolor=BLACK, facecolor='#B0BEC5'))
# Клавиатура 1
ax.add_patch(Rectangle((wp1_x + rx(150), wp1_y + rx(150)), rx(400), rx(150),
                       linewidth=THIN, edgecolor=BLACK, facecolor='white'))
# Пульт управления Ка-226 (ручки) — справа на столе
ax.add_patch(Rectangle((wp1_x + rx(1000), wp1_y + rx(150)), rx(350), rx(450),
                       linewidth=THICK, edgecolor=BLACK, facecolor='#FFCDD2'))
# Кресло 1 (вид сверху — круг 500 мм)
ax.add_patch(Circle((wp1_x + rx(700), wp1_y - rx(50)), rx(250),
                    linewidth=THICK, edgecolor=BLACK, facecolor='#90CAF9'))
# Спинка кресла (полумесяц сзади)
ax.add_patch(Rectangle((wp1_x + rx(450), wp1_y - rx(280)), rx(500), rx(60),
                       linewidth=THICK, edgecolor=BLACK, facecolor='#64B5F6'))
ax.text(wp1_x + rx(700), wp1_y + rx(400), 'РМ 1', fontsize=7,
        ha='center', va='center', fontweight='bold')

# РМ 2 (оператор-наблюдатель) — справа, зеркально
wp2_x = kx0 + kL - 8 - rx(1400)
wp2_y = ky0 + 10

ax.add_patch(Rectangle((wp2_x, wp2_y), rx(1400), rx(800),
                       linewidth=THICK, edgecolor=BLACK, facecolor=GREY_FILL))
ax.add_patch(Rectangle((wp2_x + rx(950), wp2_y + rx(550)), rx(400), rx(200),
                       linewidth=THICK, edgecolor=BLACK, facecolor='#B0BEC5'))
ax.add_patch(Rectangle((wp2_x + rx(850), wp2_y + rx(150)), rx(400), rx(150),
                       linewidth=THIN, edgecolor=BLACK, facecolor='white'))
ax.add_patch(Rectangle((wp2_x + rx(50), wp2_y + rx(150)), rx(350), rx(450),
                       linewidth=THICK, edgecolor=BLACK, facecolor='#FFCDD2'))
ax.add_patch(Circle((wp2_x + rx(700), wp2_y - rx(50)), rx(250),
                    linewidth=THICK, edgecolor=BLACK, facecolor='#90CAF9'))
ax.add_patch(Rectangle((wp2_x + rx(450), wp2_y - rx(280)), rx(500), rx(60),
                       linewidth=THICK, edgecolor=BLACK, facecolor='#64B5F6'))
ax.text(wp2_x + rx(700), wp2_y + rx(400), 'РМ 2', fontsize=7,
        ha='center', va='center', fontweight='bold')

# Кондиционер (на верхней стене, по центру)
ac_w, ac_d = rx(800), rx(400)
ac_x = kx0 + (kL - ac_w) / 2
ac_y = ky0 + kW - ac_d - 5
ax.add_patch(Rectangle((ac_x, ac_y), ac_w, ac_d,
                       linewidth=THICK, edgecolor=BLACK, facecolor='#FFF9C4'))
ax.text(ac_x + ac_w/2, ac_y + ac_d/2, 'СКВ', fontsize=7,
        ha='center', va='center')

# Электрощит (ШР) — левый верхний угол
el_w, el_d = rx(500), rx(300)
el_x = kx0 + 5
el_y = ky0 + kW - el_d - 5
ax.add_patch(Rectangle((el_x, el_y), el_w, el_d,
                       linewidth=THICK, edgecolor=BLACK, facecolor='#FFE0B2'))
ax.text(el_x + el_w/2, el_y + el_d/2, 'ШР', fontsize=6,
        ha='center', va='center')

# Радиостанция Р-820 — правый нижний угол
rs_w, rs_d = rx(400), rx(300)
rs_x = kx0 + kL - rs_w - 5
rs_y = ky0 + 5
ax.add_patch(Rectangle((rs_x, rs_y), rs_w, rs_d,
                       linewidth=THICK, edgecolor=BLACK, facecolor='#C5CAE9'))
ax.text(rs_x + rs_w/2, rs_y + rs_d/2, 'Р-820', fontsize=6,
        ha='center', va='center')

# ИБП — левый нижний угол
up_w, up_d = rx(300), rx(200)
up_x = kx0 + 5
up_y = ky0 + 5
ax.add_patch(Rectangle((up_x, up_y), up_w, up_d,
                       linewidth=THICK, edgecolor=BLACK, facecolor='#C8E6C9'))
ax.text(up_x + up_w/2, up_y + up_d/2, 'ИБП', fontsize=5,
        ha='center', va='center')

# Осевая линия кунга (штрихпунктирная)
ax.plot([kx0, kx0 + kL], [ky0 + kW/2, ky0 + kW/2],
        color=BLACK, linewidth=DASHDOT, linestyle=(0, (12, 3, 2, 3)))

# ─── Размеры на плане ───
# Габарит кунга по длине (сверху)
draw_dim(ax, kx0, ky0 + kW, kx0 + kL, ky0 + kW, '4000',
         offset=8, side='top')
# Габарит кунга по ширине (справа)
draw_dim(ax, kx0 + kL, ky0, kx0 + kL, ky0 + kW, '2400',
         offset=14, side='right')
# Расстояние между РМ (по осям кресел) — снизу
ch1_x = wp1_x + rx(700)
ch2_x = wp2_x + rx(700)
draw_dim(ax, ch1_x, ky0, ch2_x, ky0, '1200',
         offset=-10, side='bottom')
# Ширина двери
draw_dim(ax, kx0 + kL, door_y, kx0 + kL, door_y + door_w, '800',
         offset=18, side='right')

# ─── Выноски с номерами позиций (расположены по бокам кунга) ───
# Слева — элементы РМ 1 + ШР + ИБП; справа — Р-820, СКВ, дверь
positions_plan = [
    (wp1_x + rx(700),  wp1_y + rx(300),  kx0 - 6,            ky0 + kW - 5,  '1'),  # ПЭВМ РМ1
    (wp1_x + rx(250),  wp1_y + rx(650),  kx0 - 6,            ky0 + kW - 18, '2'),  # Монитор РМ1
    (wp1_x + rx(1175), wp1_y + rx(375),  kx0 - 6,            ky0 + kW - 31, '3'),  # Пульт РМ1
    (wp1_x + rx(700),  wp1_y - rx(100),  kx0 - 6,            ky0 + 18,      '4'),  # Кресло РМ1
    (ac_x + ac_w/2,    ac_y + ac_d/2,     kx0 + kL + 6,      ky0 + kW - 5,  '5'),  # СКВ
    (el_x + el_w/2,    el_y + el_d/2,     kx0 - 6,            ky0 + kW - 44, '6'),  # ШР
    (rs_x + rs_w/2,    rs_y + rs_d/2,     kx0 + kL + 6,      ky0 + 8,       '7'),  # Р-820
    (up_x + up_w/2,    up_y + up_d/2,     kx0 - 6,            ky0 + 5,       '8'),  # ИБП
    (kx0 + kL,         door_y + door_w/2, kx0 + kL + 6,      ky0 + kW/2,    '9'),  # Дверь
]
for xo, yo, xt, yt, num in positions_plan:
    leader(ax, xo, yo, xt, yt, num)

# Легенда — под планом (компактно, 2 строки, с зазором от эскиза ниже)
leg_y = P_Y0 - 3
legend_lines = [
    '1 — ПЭВМ оператора;   2 — Монитор 19″;   3 — Пульт управления Ка-226;   4 — Кресло рабочее;   5 — СКВ.',
    '6 — ШР;   7 — Радиостанция Р-820;   8 — ИБП-1000;   9 — Дверь входная.   Размеры в мм.   Масштаб 1:25.',
]
for i, line in enumerate(legend_lines):
    ax.text(P_X0, leg_y - i * 3.5, line, fontsize=6, ha='left', va='top')


# ═══════════════════════════════════════════════════════════════
# ЭСКИЗ РМ (вид сбоку) — масштаб 1:25
# Размещение: между планом и штампом
# Размеры на чертеже показывают истинные значения в мм
# ═══════════════════════════════════════════════════════════════
S_X0, S_Y0 = 30, 7
S_W,  S_H  = 75, 55

ax.text(S_X0 + S_W/2, S_Y0 + S_H + 4,
        'Эскиз РМ оператора (вид сбоку).   Углы: 95° / 90° / 18°.   Масштаб 1:25',
        fontsize=8, ha='center', va='bottom', fontweight='bold')

SS = 25  # масштаб эскиза
def sx(mm): return mm / SS

# Пол
floor_y = S_Y0 + 5
ax.plot([S_X0, S_X0 + S_W], [floor_y, floor_y],
        color=BLACK, linewidth=THICK)
# Штриховка пола (косая)
for hx in np.arange(S_X0, S_X0 + S_W, 3):
    ax.plot([hx, hx - 1.5], [floor_y, floor_y - 1.5],
            color=BLACK, linewidth=THIN)

# ─── Расположение фигуры слева направо: кресло → оператор → стол → монитор ───
# Кресло (левая часть эскиза)
chair_x = S_X0 + 5           # x-координата спинки кресла
back_w = sx(40)              # 40 мм толщина спинки → 1.6 мм
back_h = sx(450)            # высота спинки 450 мм → 18 мм
seat_w = sx(450)            # глубина сиденья 450 мм → 18 мм
seat_h = sx(500)            # высота сиденья 500 мм → 20 мм
seat_y = floor_y + seat_h   # y-уровень поверхности сиденья

# Спинка кресла (заливка)
ax.add_patch(Rectangle((chair_x, seat_y), back_w, back_h,
                       linewidth=THICK, edgecolor=BLACK, facecolor='#90CAF9'))
# Сиденье (заливка)
ax.add_patch(Rectangle((chair_x + back_w, seat_y), seat_w, sx(50),
                       linewidth=THICK, edgecolor=BLACK, facecolor='#90CAF9'))
# Подлокотник
arm_y = seat_y + sx(80)
ax.plot([chair_x + back_w + seat_w - sx(120),
         chair_x + back_w + seat_w],
        [arm_y, arm_y], color=BLACK, linewidth=THIN)
# Стойка кресла
chair_center_x = chair_x + back_w + seat_w / 2
ax.plot([chair_center_x, chair_center_x], [floor_y, seat_y],
        color=BLACK, linewidth=THIN)
# База 5-лучевая
for ang in [-90, -30, 30, 90, 150, 210]:
    rad = np.radians(ang)
    ax.plot([chair_center_x, chair_center_x + 6 * np.cos(rad)],
            [floor_y, floor_y + 6 * np.sin(rad)],
            color=BLACK, linewidth=THIN)

# ─── Фигура оператора ───
# Бедро на сиденье (ближе к спинке)
hip_x = chair_x + back_w + 3
hip_y = seat_y
# Колено впереди бедра (бедро горизонтально)
knee_x = hip_x + sx(450)
knee_y = seat_y
# Голень вертикально вниз от колена
foot_x = knee_x
foot_y = floor_y
# Торс слегка наклонён вперёд
shoulder_x = hip_x + sx(50)
shoulder_y = hip_y + sx(480)
# Шея
neck_x = shoulder_x + sx(40)
neck_y = shoulder_y + sx(60)
# Голова
head_r = sx(110) / 2
head_cx = neck_x + sx(60)
head_cy = neck_y + head_r + sx(20)

# Сегменты тела (толстая линия)
ax.plot([hip_x, knee_x], [hip_y, knee_y],
        color=OP_COLOR, linewidth=THICK)                  # бедро
ax.plot([knee_x, foot_x], [knee_y, foot_y],
        color=OP_COLOR, linewidth=THICK)                  # голень
ax.plot([foot_x, foot_x + sx(220)], [foot_y, foot_y],
        color=OP_COLOR, linewidth=THICK)                  # стопа
ax.plot([hip_x, shoulder_x], [hip_y, shoulder_y],
        color=OP_COLOR, linewidth=THICK)                  # торс
ax.plot([shoulder_x, neck_x], [shoulder_y, neck_y],
        color=OP_COLOR, linewidth=THICK)                  # шея
ax.plot([neck_x, head_cx - head_r + 0.5],
        [neck_y, head_cy - sx(10)],
        color=OP_COLOR, linewidth=THICK)                  # голова-шея
# Голова — круг
ax.add_patch(Circle((head_cx, head_cy), head_r,
                    facecolor=OP_COLOR, edgecolor=BLACK, linewidth=THIN, zorder=5))

# Рука: плечо-локоть-предплечье
elbow_x = shoulder_x + sx(20)
elbow_y = shoulder_y - sx(280)
wrist_x = elbow_x + sx(250)
wrist_y = elbow_y
ax.plot([shoulder_x, elbow_x], [shoulder_y, elbow_y],
        color=OP_COLOR, linewidth=THICK)
ax.plot([elbow_x, wrist_x], [elbow_y, wrist_y],
        color=OP_COLOR, linewidth=THICK)

# Глаз (точка)
eye_x = head_cx + head_r * 0.7
eye_y = head_cy + head_r * 0.2
ax.plot([eye_x], [eye_y], 'o', color=BLACK, markersize=2, zorder=6)

# ─── Рабочий стол (вид сбоку) ───
desk_h = sx(760)
desk_top_y = floor_y + desk_h
desk_x = foot_x + sx(50)            # стол начинается сразу за стопой
desk_w = sx(700)
# Столешница
ax.plot([desk_x, desk_x + desk_w], [desk_top_y, desk_top_y],
        color=BLACK, linewidth=THICK)
# Ножки
ax.plot([desk_x + 1, desk_x + 1], [floor_y, desk_top_y],
        color=BLACK, linewidth=THIN)
ax.plot([desk_x + desk_w - 1, desk_x + desk_w - 1],
        [floor_y, desk_top_y], color=BLACK, linewidth=THIN)

# Клавиатура на столе
kb_h = sx(25)
kb_w = sx(420)
kb_x = desk_x + sx(60)
kb_y = desk_top_y - kb_h
ax.add_patch(Rectangle((kb_x, kb_y), kb_w, kb_h,
                       linewidth=THIN, edgecolor=BLACK, facecolor='white'))

# ─── Монитор 19″ на столе (вид сбоку) ───
mon_w = sx(70)
mon_h = sx(380)
mon_stand_h = sx(80)
mon_x = desk_x + desk_w - sx(150)
mon_y = desk_top_y
# Подставка
ax.plot([mon_x + mon_w/2, mon_x + mon_w/2],
        [mon_y, mon_y + mon_stand_h], color=BLACK, linewidth=THIN)
# Корпус монитора
ax.add_patch(Rectangle((mon_x, mon_y + mon_stand_h), mon_w, mon_h - mon_stand_h,
                       linewidth=THICK, edgecolor=BLACK, facecolor='#B0BEC5', zorder=4))
# Экран (лицевая сторона — слева)
ax.plot([mon_x, mon_x],
        [mon_y + mon_stand_h, mon_y + mon_h],
        color=BLACK, linewidth=THICK)

# Центр экрана
screen_cx = mon_x
screen_cy = mon_y + mon_stand_h + (mon_h - mon_stand_h) / 2

# ─── Линия взгляда и углы ───
# Линия от глаза к центру монитора (пунктир)
ax.plot([eye_x, screen_cx], [eye_y, screen_cy],
        color=BLACK, linewidth=THIN, linestyle=(0, (4, 2)))
# Горизонталь от глаза (тонкая пунктирная)
ax.plot([eye_x, screen_cx], [eye_y, eye_y],
        color=BLACK, linewidth=THIN, linestyle=(0, (1, 2)))
# Дуга угла обзора
arc_r = sx(200)
sight_angle = np.degrees(np.arctan2(eye_y - screen_cy, screen_cx - eye_x))
ax.add_patch(Arc((eye_x, eye_y), 2*arc_r, 2*arc_r, angle=0,
                 theta1=-sight_angle, theta2=0,
                 edgecolor=BLACK, linewidth=THIN, zorder=6))
ax.text(eye_x + arc_r * 0.65 * np.cos(np.radians(-sight_angle/2)),
        eye_y + arc_r * 0.65 * np.sin(np.radians(-sight_angle/2)) - 1,
        '18°', fontsize=7, ha='center', va='center',
        bbox=dict(facecolor='white', edgecolor='none', pad=0.8), zorder=7)

# Угол в колене (95°)
ka_r = sx(140)
ax.add_patch(Arc((knee_x, knee_y), 2*ka_r, 2*ka_r, angle=0,
                 theta1=-90, theta2=0,
                 edgecolor=BLACK, linewidth=THIN, zorder=6))
ax.text(knee_x + ka_r * 0.7 * np.cos(np.radians(-45)),
        knee_y + ka_r * 0.7 * np.sin(np.radians(-45)) - 1,
        '95°', fontsize=6, ha='center', va='center',
        bbox=dict(facecolor='white', edgecolor='none', pad=0.6), zorder=7)

# Угол в локте (90°)
ea_r = sx(110)
ax.add_patch(Arc((elbow_x, elbow_y), 2*ea_r, 2*ea_r, angle=0,
                 theta1=0, theta2=180,
                 edgecolor=BLACK, linewidth=THIN, zorder=6))
ax.text(elbow_x + ea_r * 0.7, elbow_y + 2, '90°', fontsize=6,
        ha='center', va='center',
        bbox=dict(facecolor='white', edgecolor='none', pad=0.6), zorder=7)

# ─── Размеры на эскизе (истинные значения в мм) ───
# Высота сиденья (500 мм) — слева от кресла
draw_dim(ax, chair_x, floor_y, chair_x, seat_y, '500',
         offset=-7, side='left')
# Высота стола (760 мм) — справа от стола
draw_dim(ax, desk_x + desk_w, floor_y, desk_x + desk_w, desk_top_y, '760',
         offset=7, side='right')
# Расстояние «глаз-монитор» (650 мм) — под линией взгляда
draw_dim(ax, eye_x, eye_y - 4, screen_cx, eye_y - 4, '650',
         offset=-4, side='bottom')
# Высота монитора над столом (380 мм) — справа от монитора
draw_dim(ax, mon_x + mon_w + 2, desk_top_y,
         mon_x + mon_w + 2, mon_y + mon_h,
         '380', offset=6, side='right')

# ─── Позиции на эскизе (выноски вертикальным столбцом справа) ───
# Выноски размещаем ВНУТРИ области эскиза, у правого края
lab_x = S_X0 + S_W - 4    # x-координата кружков выносок (внутри эскиза)
positions_side = [
    (head_cx, head_cy,                lab_x, S_Y0 + S_H - 4,  '1'),  # Голова
    (shoulder_x, shoulder_y - sx(20), lab_x, S_Y0 + S_H - 11, '2'),  # Торс
    (elbow_x + sx(40), elbow_y,       lab_x, S_Y0 + S_H - 18, '3'),  # Предплечье
    (hip_x + sx(20),  hip_y - sx(20), lab_x, S_Y0 + S_H - 25, '4'),  # Бедро
    (knee_x,          knee_y - sx(30),lab_x, S_Y0 + S_H - 32, '5'),  # Колено
    (chair_center_x,  seat_y - sx(20),lab_x, S_Y0 + S_H - 39, '6'),  # Кресло
    (desk_x + desk_w/2, desk_top_y + sx(2), lab_x, S_Y0 + S_H - 46, '7'),  # Стол
    (mon_x + mon_w/2, mon_y + mon_h - sx(10), lab_x, S_Y0 + 12, '8'),  # Монитор
    (kb_x + kb_w/2,   kb_y - sx(2),   lab_x, S_Y0 + 5,        '9'),  # Клавиатура
]
for xo, yo, xt, yt, num in positions_side:
    leader(ax, xo, yo, xt, yt, num)

# (Подпись эскиза объединена с заголовком выше)


# ─── Сохранение ───
plt.savefig('/home/z/my-project/download/Chertezh_RM_NPU.png',
            dpi=220, facecolor='white', bbox_inches=None)
plt.savefig('/home/z/my-project/download/Chertezh_RM_NPU.pdf',
            facecolor='white', bbox_inches=None)
print('OK — saved PNG + PDF')
