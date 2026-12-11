#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Плакат «План эвакуации при пожаре из кунга НПУ БВС Ка-226»
Формат А4 альбомный. Знаки безопасности — по ГОСТ Р 12.4.026-2001.
Лayout: верх — план кунга с путями эвакуации и местом сбора;
низ — действия при пожаре + легенда + штамп.
"""

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon, Arc, FancyArrow
import numpy as np

plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 8
plt.rcParams['axes.unicode_minus'] = False

THICK = 1.6
THIN  = 0.5

BLACK = '#000000'
GREY_LIGHT = '#F5F7FA'
GREY_FILL  = '#DDE3EA'

RED   = '#D32F2F'
GREEN = '#2E7D32'
YELLOW = '#F9A825'
OP_COLOR = '#37474F'

# ─────────────────────────────────────────────
# Лист А4 альбомный
# ─────────────────────────────────────────────
fig = plt.figure(figsize=(11.69, 8.27), dpi=220)
fig.patch.set_facecolor('white')
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 297)
ax.set_ylim(0, 210)
ax.set_aspect('equal')
ax.axis('off')

# Рамка (красная)
ax.add_patch(Rectangle((10, 5), 282, 200, linewidth=2.5,
                       edgecolor=RED, facecolor='none'))
# Внутренняя рамка
ax.add_patch(Rectangle((12, 7), 278, 196, linewidth=THIN,
                       edgecolor=BLACK, facecolor='none'))


# ═══════════════════════════════════════════════════════════════
# ЗАГОЛОВОК
# ═══════════════════════════════════════════════════════════════
ax.add_patch(Rectangle((15, 197), 272, 6, linewidth=0,
                       edgecolor=RED, facecolor=RED))
ax.text(148, 200, 'ПЛАН ЭВАКУАЦИИ ПРИ ПОЖАРЕ',
        fontsize=14, ha='center', va='center', fontweight='bold', color='white')
ax.text(148, 195, 'Кунг НПУ БВС Ка-226.  Категория помещения: В4.  Масштаб 1:25.',
        fontsize=8, ha='center', va='top', color=BLACK)


# ═══════════════════════════════════════════════════════════════
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ═══════════════════════════════════════════════════════════════
def fire_sign(x, y, w, h, label, fontsize=5):
    """Красный квадрат с белым текстом — знак пожарной техники."""
    ax.add_patch(Rectangle((x, y), w, h, linewidth=THIN,
                           edgecolor=BLACK, facecolor=RED, zorder=10))
    ax.text(x + w/2, y + h/2, label, fontsize=fontsize, ha='center', va='center',
            fontweight='bold', color='white', zorder=11)


def exit_sign(x, y, w, h, text='ВЫХОД'):
    """Зелёный прямоугольник — знак эвакуационного выхода."""
    ax.add_patch(Rectangle((x, y), w, h, linewidth=THIN,
                           edgecolor=BLACK, facecolor=GREEN, zorder=10))
    ax.text(x + w/2, y + h/2, text, fontsize=7, ha='center', va='center',
            fontweight='bold', color='white', zorder=11)


def assembly_point(x, y, r=5):
    """Зелёный круг — место сбора."""
    ax.add_patch(Circle((x, y), r, facecolor=GREEN, edgecolor=BLACK,
                        linewidth=THIN, zorder=10))
    # Силуэты людей внутри (упрощённо)
    for dx in (-1.5, 0, 1.5):
        ax.add_patch(Circle((x + dx, y + 1), 0.5, facecolor='white',
                            edgecolor='white', zorder=11))
        ax.add_patch(Rectangle((x + dx - 0.5, y - 2), 1, 3,
                               facecolor='white', edgecolor='white', zorder=11))
    ax.text(x, y - r - 1.5, 'МЕСТО СБОРА', fontsize=6, ha='center', va='top',
            fontweight='bold', color=GREEN)


def escape_arrow(x1, y1, x2, y2, label=''):
    """Зелёная стрелка пути эвакуации."""
    arrow = FancyArrow(x1, y1, x2 - x1, y2 - y1,
                       width=1.4, head_width=3.5, head_length=3.5,
                       length_includes_head=True,
                       facecolor=GREEN, edgecolor=GREEN, linewidth=0, zorder=5)
    ax.add_patch(arrow)
    if label:
        mid_x = (x1 + x2) / 2
        mid_y = (y1 + y2) / 2
        ax.text(mid_x, mid_y + 1.5, label, fontsize=6, ha='center', va='bottom',
                color=GREEN, fontweight='bold',
                bbox=dict(facecolor='white', edgecolor='none', pad=0.4))


def draw_dim(ax, x1, y1, x2, y2, text, offset=8, side='top', text_pad=1.5):
    """Размерная линия с extension lines и стрелками."""
    dx, dy = x2 - x1, y2 - y1
    length = np.hypot(dx, dy)
    if length == 0:
        return
    nx, ny = -dy / length, dx / length
    if side in ('bottom', 'left'):
        nx, ny = -nx, -ny
    ax.plot([x1, x1 + nx * (offset + 2)], [y1, y1 + ny * (offset + 2)],
            color=BLACK, linewidth=THIN)
    ax.plot([x2, x2 + nx * (offset + 2)], [y2, y2 + ny * (offset + 2)],
            color=BLACK, linewidth=THIN)
    dx1, dy1 = x1 + nx * offset, y1 + ny * offset
    dx2, dy2 = x2 + nx * offset, y2 + ny * offset
    ax.plot([dx1, dx2], [dy1, dy2], color=BLACK, linewidth=THIN)
    arr_size = 1.4
    t = np.arctan2(dy2 - dy1, dx2 - dx1)
    perp = (-np.sin(t), np.cos(t))
    hw = 0.45
    for end_pt, base_pt in [((dx2, dy2), (dx2 - arr_size * np.cos(t), dy2 - arr_size * np.sin(t))),
                            ((dx1, dy1), (dx1 + arr_size * np.cos(t), dy1 + arr_size * np.sin(t)))]:
        tri = Polygon([end_pt,
                       (base_pt[0] + perp[0]*hw, base_pt[1] + perp[1]*hw),
                       (base_pt[0] - perp[0]*hw, base_pt[1] - perp[1]*hw)],
                      closed=True, facecolor=BLACK, edgecolor=BLACK, linewidth=0)
        ax.add_patch(tri)
    mid_x = (dx1 + dx2) / 2
    mid_y = (dy1 + dy2) / 2
    angle = np.degrees(np.arctan2(dy, dx))
    if angle > 90 or angle < -90:
        angle += 180
    ax.text(mid_x + nx * text_pad, mid_y + ny * text_pad, text,
            fontsize=7, ha='center', va='center', rotation=angle, rotation_mode='anchor',
            bbox=dict(facecolor='white', edgecolor='none', pad=0.8))


# ═══════════════════════════════════════════════════════════════
# ПЛАН КУНГА + ВНЕШНИЙ ПУТЬ ЭВАКУАЦИИ
# Верхняя часть листа, почти на всю ширину
# ═══════════════════════════════════════════════════════════════
P_X0, P_Y0 = 18, 70
P_W,  P_H  = 270, 122

# (Заголовок «Схема эвакуации» объединён с основным заголовком выше)

SP = 25
def rx(mm): return mm / SP

# Кунг 4,0 × 2,4 м, масштаб 1:25 → 160 × 96 мм
kL = rx(4000)   # 160
kW = rx(2400)   # 96

# Кунг слева в области плана, оставляем место справа под внешний путь
kx0 = P_X0 + 10   # = 28
ky0 = P_Y0 + (P_H - kW) / 2   # = 70 + (122-96)/2 = 83

# Кунг
ax.add_patch(Rectangle((kx0, ky0), kL, kW,
                       linewidth=THICK, edgecolor=BLACK, facecolor=GREY_LIGHT))

# Дверь (на правой стене) — открытая наружу
door_w = rx(800)   # 32
door_y = ky0 + (kW - door_w) / 2   # = 83 + 32 = 115
# Стираем участок стены
ax.plot([kx0 + kL, kx0 + kL], [door_y, door_y + door_w],
        color='white', linewidth=THICK + 0.4)
# Створка двери открытая наружу
ax.plot([kx0 + kL, kx0 + kL + door_w],
        [door_y, door_y + door_w * 0.25],
        color=BLACK, linewidth=THIN)
arc_door = Arc((kx0 + kL, door_y), 2*door_w, 2*door_w,
               angle=0, theta1=-90, theta2=0,
               edgecolor=BLACK, linewidth=THIN)
ax.add_patch(arc_door)

# Знак "ВЫХОД" над дверью (снаружи)
exit_sign(kx0 + kL + 4, door_y + door_w + 2, 12, 6, 'ВЫХОД')

# ─── Оборудование внутри кунга ───
# РМ 1 (оператор управления) — слева
wp1_x = kx0 + 6
wp1_y = ky0 + 8
ax.add_patch(Rectangle((wp1_x, wp1_y), rx(1400), rx(800),
                       linewidth=THIN, edgecolor=BLACK, facecolor=GREY_FILL))
ax.add_patch(Rectangle((wp1_x + rx(50), wp1_y + rx(550)), rx(400), rx(200),
                       linewidth=THIN, edgecolor=BLACK, facecolor='#B0BEC5'))
ax.add_patch(Rectangle((wp1_x + rx(1000), wp1_y + rx(150)), rx(350), rx(450),
                       linewidth=THIN, edgecolor=BLACK, facecolor='#FFCDD2'))
ax.add_patch(Circle((wp1_x + rx(700), wp1_y - rx(50)), rx(250),
                    linewidth=THIN, edgecolor=BLACK, facecolor='#90CAF9'))
ax.text(wp1_x + rx(700), wp1_y + rx(400), 'РМ 1', fontsize=7,
        ha='center', va='center', fontweight='bold')

# РМ 2 — справа
wp2_x = kx0 + kL - 6 - rx(1400)
wp2_y = ky0 + 8
ax.add_patch(Rectangle((wp2_x, wp2_y), rx(1400), rx(800),
                       linewidth=THIN, edgecolor=BLACK, facecolor=GREY_FILL))
ax.add_patch(Rectangle((wp2_x + rx(950), wp2_y + rx(550)), rx(400), rx(200),
                       linewidth=THIN, edgecolor=BLACK, facecolor='#B0BEC5'))
ax.add_patch(Rectangle((wp2_x + rx(50), wp2_y + rx(150)), rx(350), rx(450),
                       linewidth=THIN, edgecolor=BLACK, facecolor='#FFCDD2'))
ax.add_patch(Circle((wp2_x + rx(700), wp2_y - rx(50)), rx(250),
                    linewidth=THIN, edgecolor=BLACK, facecolor='#90CAF9'))
ax.text(wp2_x + rx(700), wp2_y + rx(400), 'РМ 2', fontsize=7,
        ha='center', va='center', fontweight='bold')

# Кондиционер
ac_w, ac_d = rx(800), rx(400)
ac_x = kx0 + (kL - ac_w) / 2
ac_y = ky0 + kW - ac_d - 4
ax.add_patch(Rectangle((ac_x, ac_y), ac_w, ac_d,
                       linewidth=THIN, edgecolor=BLACK, facecolor='#FFF9C4'))
ax.text(ac_x + ac_w/2, ac_y + ac_d/2, 'СКВ', fontsize=6,
        ha='center', va='center')

# ШР
el_w, el_d = rx(500), rx(300)
el_x = kx0 + 4
el_y = ky0 + kW - el_d - 4
ax.add_patch(Rectangle((el_x, el_y), el_w, el_d,
                       linewidth=THIN, edgecolor=BLACK, facecolor='#FFE0B2'))
ax.text(el_x + el_w/2, el_y + el_d/2, 'ШР', fontsize=5,
        ha='center', va='center')

# Радиостанция Р-820
rs_w, rs_d = rx(400), rx(300)
rs_x = kx0 + kL - rs_w - 4
rs_y = ky0 + 4
ax.add_patch(Rectangle((rs_x, rs_y), rs_w, rs_d,
                       linewidth=THIN, edgecolor=BLACK, facecolor='#C5CAE9'))
ax.text(rs_x + rs_w/2, rs_y + rs_d/2, 'Р-820', fontsize=5,
        ha='center', va='center')

# ИБП
up_w, up_d = rx(300), rx(200)
up_x = kx0 + 4
up_y = ky0 + 4
ax.add_patch(Rectangle((up_x, up_y), up_w, up_d,
                       linewidth=THIN, edgecolor=BLACK, facecolor='#C8E6C9'))
ax.text(up_x + up_w/2, up_y + up_d/2, 'ИБП', fontsize=4,
        ha='center', va='center')

# ─── Первичные средства пожаротушения (знаки) ───
SIGN = 4.0   # уменьшенный размер

# Группа 1: у входной двери (правая стена)
# Столбиком: ОП-4 №1, ОУ-2, КОШМА
op1_x = kx0 + kL - SIGN - 2
op1_y = door_y + door_w - SIGN - 0.5
fire_sign(op1_x, op1_y, SIGN, SIGN, 'ОП-4', fontsize=4)

ou_x = op1_x
ou_y = op1_y - SIGN - 0.5
fire_sign(ou_x, ou_y, SIGN, SIGN, 'ОУ-2', fontsize=4)

koshma_x = op1_x
koshma_y = ou_y - SIGN - 0.5
fire_sign(koshma_x, koshma_y, SIGN, SIGN, 'КОШ', fontsize=4)

# Группа 2: у задней стенки (рядом с ШР, верхний левый угол кунга)
# В ряд: ОП-4 №2, ПЕСОК, ВОДА
op2_x = el_x + el_w + 1
op2_y = el_y + el_d - SIGN
fire_sign(op2_x, op2_y, SIGN, SIGN, 'ОП-4', fontsize=4)

sand_x = op2_x + SIGN + 1
sand_y = op2_y
fire_sign(sand_x, sand_y, SIGN, SIGN, 'ПЕС', fontsize=4)

water_x = sand_x + SIGN + 1
water_y = op2_y
fire_sign(water_x, water_y, SIGN, SIGN, 'ВОД', fontsize=4)

# Группа 3: багор и лом на левой стене
bagor_x = kx0 + 2
bagor_y = ky0 + kW/2 - SIGN/2
fire_sign(bagor_x, bagor_y, SIGN, SIGN, 'Б/Л', fontsize=4)

# Дымовые извещатели ИП 212-45
for ipos in [(kx0 + kL*0.25, ky0 + kW - 2),
             (kx0 + kL*0.5,  ky0 + kW - 2),
             (kx0 + kL*0.75, ky0 + kW - 2),
             (kx0 + kL*0.5,  ky0 + 2)]:
    ax.add_patch(Circle(ipos, 1.0, facecolor=YELLOW, edgecolor=BLACK,
                        linewidth=THIN, zorder=10))

# ─── Внутренние пути эвакуации ───
# От РМ 1 (кресло) к двери
ch1_x = wp1_x + rx(700)
ch1_y = wp1_y - rx(50)
escape_arrow(ch1_x + rx(250), ch1_y + 2, kx0 + kL - 6, door_y + door_w * 0.7,
             '')

# От РМ 2 (кресло) к двери
ch2_x = wp2_x + rx(700)
ch2_y = wp2_y - rx(50)
escape_arrow(ch2_x - rx(250), ch2_y + 2, kx0 + kL - 6, door_y + door_w * 0.3,
             '')

# Подписи путей (выноски)
ax.text(kx0 + kL/2, ky0 + 12, 'Путь эвакуации от РМ 1 →',
        fontsize=6, ha='center', va='bottom', color=GREEN, fontweight='bold',
        bbox=dict(facecolor='white', edgecolor='none', pad=0.5))
ax.text(kx0 + kL/2, ky0 + kW - 12, '← Путь эвакуации от РМ 2',
        fontsize=6, ha='center', va='top', color=GREEN, fontweight='bold',
        bbox=dict(facecolor='white', edgecolor='none', pad=0.5))

# ─── Внешний путь эвакуации ───
# От двери наружу — вправо к месту сбора
ext_start_x = kx0 + kL + door_w + 4
ext_start_y = door_y + door_w / 2
assembly_x = kx0 + kL + 70   # 70 мм = 1.75 м на плане, но реально 30 м (подписываем)
assembly_y = ext_start_y

# Стрелка внешнего пути
escape_arrow(ext_start_x, ext_start_y, assembly_x - 8, assembly_y, '')
# Подпись расстояния
draw_dim(ax, ext_start_x, ext_start_y - 5, assembly_x - 8, ext_start_y - 5,
         '≈ 30 м', offset=-6, side='bottom')

# Место сбора
assembly_point(assembly_x, assembly_y, r=6)

# Подпись "наветренная сторона"
ax.text(assembly_x, assembly_y - 12, '(с наветренной стороны)',
        fontsize=6, ha='center', va='top', color=BLACK, fontstyle='italic')

# Подпись "внешний путь"
ax.text((ext_start_x + assembly_x) / 2, ext_start_y + 8,
        'Внешний путь эвакуации',
        fontsize=6, ha='center', va='bottom', color=GREEN, fontweight='bold',
        bbox=dict(facecolor='white', edgecolor='none', pad=0.5))

# ─── Габаритные размеры кунга ───
draw_dim(ax, kx0, ky0, kx0 + kL, ky0, '4000', offset=-7, side='bottom')
draw_dim(ax, kx0, ky0, kx0, ky0 + kW, '2400', offset=-7, side='left')


# ═══════════════════════════════════════════════════════════════
# ДЕЙСТВИЯ ПРИ ПОЖАРЕ
# Нижняя левая часть
# ═══════════════════════════════════════════════════════════════
A_X0, A_Y0 = 16, 14
A_W,  A_H  = 130, 50

ax.add_patch(Rectangle((A_X0, A_Y0), A_W, A_H,
                       linewidth=THICK, edgecolor=RED, facecolor='#FFF8F8'))
ax.add_patch(Rectangle((A_X0, A_Y0 + A_H - 5), A_W, 5,
                       linewidth=0, edgecolor=RED, facecolor=RED))
ax.text(A_X0 + A_W/2, A_Y0 + A_H - 2.5, 'ДЕЙСТВИЯ ПРИ ПОЖАРЕ',
        fontsize=9, ha='center', va='center', fontweight='bold', color='white')

actions = [
    ('1.', 'Сообщить дежурному; вызвать 101 или 112;'),
    ('',   'обесточить оборудование (выключить вводный автомат в ШР).'),
    ('2.', 'Тушить: горючие материалы — ОП-4, песок, вода, кошма;'),
    ('',   'электроустановки под напряжением — ТОЛЬКО ОУ-2!'),
    ('3.', 'Эвакуироваться через входную дверь;'),
    ('',   'двигаться к месту сбора (30 м, наветренная сторона).'),
    ('4.', 'На месте сбора: проверить наличие всех (2 чел.);'),
    ('',   'доложить старшему по смене; в кунг не возвращаться.'),
    ('5.', 'При невозможности эвакуации: лечь на пол,'),
    ('',   'дышать через влажную ткань, ждать спасателей.'),
]

y_cursor = A_Y0 + A_H - 8
for num, text in actions:
    if num:
        ax.text(A_X0 + 2, y_cursor, num, fontsize=6, ha='left', va='top',
                fontweight='bold', color=RED)
    ax.text(A_X0 + 6, y_cursor, text, fontsize=6, ha='left', va='top',
            color=BLACK)
    y_cursor -= 3.6


# ═══════════════════════════════════════════════════════════════
# ЛЕГЕНДА
# Нижняя средняя часть
# ═══════════════════════════════════════════════════════════════
L_X0, L_Y0 = 150, 14
L_W,  L_H  = 70, 50

ax.add_patch(Rectangle((L_X0, L_Y0), L_W, L_H,
                       linewidth=THICK, edgecolor=BLACK, facecolor='white'))
ax.add_patch(Rectangle((L_X0, L_Y0 + L_H - 5), L_W, 5,
                       linewidth=0, edgecolor=BLACK, facecolor='#ECEFF1'))
ax.text(L_X0 + L_W/2, L_Y0 + L_H - 2.5, 'УСЛОВНЫЕ ОБОЗНАЧЕНИЯ',
        fontsize=7, ha='center', va='center', fontweight='bold')

# 2 колонки по 4 элемента
icon_size = 3.5
col_w = L_W / 2
legend_items = [
    [('ОП-4', 'Огнетушитель порошковый ОП-4 (з) АВС'),
     ('ОУ-2', 'Огнетушитель углекислотный ОУ-2')],
    [('ПЕС', 'Ящик с песком 50 кг + совок'),
     ('ВОД', 'Бочка с водой 100 л + ведро')],
    [('КОШ', 'Кошма войлочная 2×2 м'),
     ('Б/Л', 'Багор БП-1 и лом ЛП-1')],
    [('ВЫХ', 'Эвакуационный выход'),
     ('МС', 'Место сбора (30 м от кунга)')],
]

for row_idx, row in enumerate(legend_items):
    y_row = L_Y0 + L_H - 9 - row_idx * 9
    for col_idx, (icon, desc) in enumerate(row):
        x_col = L_X0 + 3 + col_idx * col_w
        # Иконка
        if icon == 'ВЫХ':
            ax.add_patch(Rectangle((x_col, y_row - icon_size), icon_size, icon_size,
                                   facecolor=GREEN, edgecolor=BLACK, linewidth=THIN, zorder=10))
            ax.text(x_col + icon_size/2, y_row - icon_size/2, icon,
                    fontsize=icon_size * 0.6, ha='center', va='center',
                    color='white', fontweight='bold', zorder=11)
        elif icon == 'МС':
            ax.add_patch(Circle((x_col + icon_size/2, y_row - icon_size/2), icon_size/2,
                                facecolor=GREEN, edgecolor=BLACK, linewidth=THIN, zorder=10))
            ax.text(x_col + icon_size/2, y_row - icon_size/2, icon,
                    fontsize=icon_size * 0.55, ha='center', va='center',
                    color='white', fontweight='bold', zorder=11)
        elif icon:
            ax.add_patch(Rectangle((x_col, y_row - icon_size), icon_size, icon_size,
                                   facecolor=RED, edgecolor=BLACK, linewidth=THIN, zorder=10))
            ax.text(x_col + icon_size/2, y_row - icon_size/2, icon,
                    fontsize=icon_size * 0.55, ha='center', va='center',
                    color='white', fontweight='bold', zorder=11)
        if desc:
            ax.text(x_col + icon_size + 1.5, y_row - icon_size/2, desc,
                    fontsize=5, ha='left', va='center', color=BLACK)


# ═══════════════════════════════════════════════════════════════
# ШТАМП
# ═══════════════════════════════════════════════════════════════
SX = 224
SY = 14
SW = 65
SH = 50

ax.add_patch(Rectangle((SX, SY), SW, SH, linewidth=THICK,
                       edgecolor=BLACK, facecolor='white'))
ax.plot([SX + 22, SX + 22], [SY, SY + SH], color=BLACK, linewidth=THIN)
ax.plot([SX + 22 + 22, SX + 22 + 22], [SY, SY + SH], color=BLACK, linewidth=THIN)

# Правая колонка
right_x = SX + 22 + 22
for i in range(1, 3):
    y = SY + SH * i / 3
    ax.plot([right_x, SX + SW], [y, y], color=BLACK, linewidth=THIN)

# Средняя колонка
mid_x = SX + 22
mid_w = 22
ax.text(mid_x + mid_w/2, SY + SH - 4, 'План эвакуации',
        fontsize=6, ha='center', va='center')
ax.text(mid_x + mid_w/2, SY + SH - 10, 'при пожаре',
        fontsize=6, ha='center', va='center')
ax.text(mid_x + 2, SY + SH - 22, 'Масштаб', fontsize=5, ha='left', va='center')
ax.text(mid_x + mid_w - 2, SY + SH - 22, '1:25', fontsize=6, ha='right', va='center')
ax.text(mid_x + 2, SY + SH - 30, 'Утв.', fontsize=5, ha='left', va='center')
ax.text(mid_x + mid_w - 2, SY + SH - 30, '_______', fontsize=6, ha='right', va='center')
ax.text(mid_x + 2, SY + SH - 38, 'Разраб.', fontsize=5, ha='left', va='center')
ax.text(mid_x + mid_w - 2, SY + SH - 38, '_______', fontsize=6, ha='right', va='center')
ax.text(mid_x + 2, SY + 3, 'Категория', fontsize=5, ha='left', va='center')
ax.text(mid_x + mid_w - 2, SY + 3, 'В4', fontsize=6, ha='right', va='center', fontweight='bold')

# Левая колонка — обозначение
ax.text(SX + 11, SY + SH/2, 'БГТУ.464551.003',
        fontsize=7, ha='center', va='center', rotation=90)

# Правая колонка
ax.text(right_x + (SW - 22 - 22)/2, SY + SH * 5/6, 'Лист', fontsize=5, ha='center', va='center')
ax.text(right_x + (SW - 22 - 22)/2, SY + SH * 1/2, '1', fontsize=8, ha='center', va='center', fontweight='bold')
ax.text(right_x + (SW - 22 - 22)/2, SY + SH * 1/6, 'Листов', fontsize=5, ha='center', va='center')


# ═══════════════════════════════════════════════════════════════
# СОХРАНЕНИЕ
# ═══════════════════════════════════════════════════════════════
plt.savefig('/home/z/my-project/download/Plan_evakuacii_NPU.png',
            dpi=220, facecolor='white', bbox_inches=None)
plt.savefig('/home/z/my-project/download/Plan_evakuacii_NPU.pdf',
            facecolor='white', bbox_inches=None)
print('OK — saved PNG + PDF')
