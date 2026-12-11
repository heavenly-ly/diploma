#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Чертёж: сравнение фактического и нормативного положения работника на РМ
Формат А4 альбомный, ГОСТ-стиль

По методическим указаниям:
«привести схематичный рисунок фактического положения работника на РМ
и рядом рисунок нормы. При этом обозначая цифрами углы положения
работника на РМ, расстояния от объектов на РМ до человека».
"""

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon, Arc
import numpy as np

# ─────────────────────────────────────────────
# Шрифт и линии по ГОСТ 2.303-68
# ─────────────────────────────────────────────
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 8
plt.rcParams['axes.unicode_minus'] = False

THICK   = 1.5
THIN    = 0.45
DASHDOT = 0.45

BLACK  = '#000000'
GREY   = '#DDE3EA'
ACTUAL = '#B71C1C'   # красный — отклонение от нормы
NORM   = '#1B5E20'   # зелёный — соответствует норме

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

# Рамка
ax.add_patch(Rectangle((20, 5), 272, 200, linewidth=THICK,
                       edgecolor=BLACK, facecolor='none'))


# ═══════════════════════════════════════════════════════════════
# ЗАГОЛОВОК ЧЕРТЕЖА
# ═══════════════════════════════════════════════════════════════
ax.text(148, 202,
        'Положение работника на РМ: фактическое и нормативное',
        fontsize=12, ha='center', va='center', fontweight='bold')


# ═══════════════════════════════════════════════════════════════
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ═══════════════════════════════════════════════════════════════
def draw_dim(ax, x1, y1, x2, y2, text, offset=8, side='top', text_pad=1.5):
    """Размерная линия с extension lines и стрелками."""
    dx, dy = x2 - x1, y2 - y1
    length = np.hypot(dx, dy)
    if length == 0:
        return
    nx, ny = -dy / length, dx / length
    if side in ('bottom', 'left'):
        nx, ny = -nx, -ny
    # Extension lines
    ax.plot([x1, x1 + nx * (offset + 2)], [y1, y1 + ny * (offset + 2)],
            color=BLACK, linewidth=THIN)
    ax.plot([x2, x2 + nx * (offset + 2)], [y2, y2 + ny * (offset + 2)],
            color=BLACK, linewidth=THIN)
    # Размерная линия
    dx1, dy1 = x1 + nx * offset, y1 + ny * offset
    dx2, dy2 = x2 + nx * offset, y2 + ny * offset
    ax.plot([dx1, dx2], [dy1, dy2], color=BLACK, linewidth=THIN)
    # Стрелки
    arr_size = 1.4
    t = np.arctan2(dy2 - dy1, dx2 - dx1)
    perp = (-np.sin(t), np.cos(t))
    hw = 0.45
    # правая стрелка
    base = (dx2 - arr_size * np.cos(t), dy2 - arr_size * np.sin(t))
    tri_end = Polygon([(dx2, dy2),
                       (base[0] + perp[0]*hw, base[1] + perp[1]*hw),
                       (base[0] - perp[0]*hw, base[1] - perp[1]*hw)],
                      closed=True, facecolor=BLACK, edgecolor=BLACK, linewidth=0)
    ax.add_patch(tri_end)
    # левая стрелка
    base = (dx1 + arr_size * np.cos(t), dy1 + arr_size * np.sin(t))
    tri_start = Polygon([(dx1, dy1),
                         (base[0] + perp[0]*hw, base[1] + perp[1]*hw),
                         (base[0] - perp[0]*hw, base[1] - perp[1]*hw)],
                        closed=True, facecolor=BLACK, edgecolor=BLACK, linewidth=0)
    ax.add_patch(tri_start)
    # Текст
    mid_x = (dx1 + dx2) / 2
    mid_y = (dy1 + dy2) / 2
    angle = np.degrees(np.arctan2(dy, dx))
    if angle > 90 or angle < -90:
        angle += 180
    ax.text(mid_x + nx * text_pad, mid_y + ny * text_pad, text,
            fontsize=7, ha='center', va='center', rotation=angle, rotation_mode='anchor',
            bbox=dict(facecolor='white', edgecolor='none', pad=0.8))


def angle_mark(ax, cx, cy, r, a1, a2, num, value=None, label_dir=None):
    """
    Дуга угла с кружком-номером. Значение не пишется (оно в таблице).
    a1, a2 — углы дуги в градусах (matplotlib convention).
    """
    arc = Arc((cx, cy), 2*r, 2*r, angle=0, theta1=min(a1, a2), theta2=max(a1, a2),
              edgecolor=BLACK, linewidth=THIN, zorder=6)
    ax.add_patch(arc)
    mid = (a1 + a2) / 2
    if label_dir:
        bx, by = label_dir
        norm = np.hypot(bx, by) or 1
        bx, by = bx / norm, by / norm
    else:
        bx, by = np.cos(np.radians(mid)), np.sin(np.radians(mid))
    # Кружок с номером — на расстоянии от дуги
    num_x = cx + (r + 5) * bx
    num_y = cy + (r + 5) * by
    # Линия выноски от дуги к кружку
    ax.plot([cx + r * bx, num_x - 2.0 * bx],
            [cy + r * by, num_y - 2.0 * by],
            color=BLACK, linewidth=THIN, zorder=5)
    ax.add_patch(Circle((num_x, num_y), 2.2, facecolor='white',
                        edgecolor=BLACK, linewidth=THIN, zorder=8))
    ax.text(num_x, num_y, str(num), fontsize=7, ha='center', va='center',
            fontweight='bold', zorder=9)


def dist_mark(ax, x1, y1, x2, y2, num, value=None, side='top', offset=4):
    """Размер с номером позиции (значение в таблице)."""
    draw_dim(ax, x1, y1, x2, y2, '', offset=offset, side=side)
    # Кружок с номером — рядом с серединой размерной линии
    dx, dy = x2 - x1, y2 - y1
    length = np.hypot(dx, dy) or 1
    nx, ny = -dy / length, dx / length
    if side in ('bottom', 'left'):
        nx, ny = -nx, -ny
    mid_x = (x1 + x2) / 2 + nx * offset
    mid_y = (y1 + y2) / 2 + ny * offset
    # Сдвинуть кружок перпендикулярно от размерной линии
    cx = mid_x + nx * 3.5
    cy = mid_y + ny * 3.5
    ax.add_patch(Circle((cx, cy), 2.2, facecolor='white',
                        edgecolor=BLACK, linewidth=THIN, zorder=8))
    ax.text(cx, cy, str(num), fontsize=7, ha='center', va='center',
            fontweight='bold', zorder=9)


# ═══════════════════════════════════════════════════════════════
# ФУНКЦИЯ РИСОВАНИЯ ОПЕРАТОРА
# ═══════════════════════════════════════════════════════════════
def draw_operator(ax, origin_x, origin_y, params, color):
    """
    Рисует фигуру оператора с заданными параметрами позы.
    Все размеры — реальные мм; масштаб чертежа 1:25.
    origin_x, origin_y — координаты пола под спинкой кресла (мм на чертеже).
    """
    SC = 25
    def s(mm): return mm / SC

    floor_y = origin_y

    # ─── Кресло ───
    seat_y = floor_y + s(params['seat_h'])
    back_x = origin_x
    # Спинка (если отклонена — рисуем под углом, но для простоты вертикально)
    ax.add_patch(Rectangle((back_x, seat_y), s(params['back_w']), s(params['back_h']),
                           linewidth=THICK, edgecolor=BLACK, facecolor='#90CAF9'))
    # Сиденье
    ax.add_patch(Rectangle((back_x + s(params['back_w']), seat_y),
                           s(params['seat_w']), s(50),
                           linewidth=THICK, edgecolor=BLACK, facecolor='#90CAF9'))
    # Подлокотник
    arm_y = seat_y + s(80)
    arm_x1 = back_x + s(params['back_w']) + s(params['seat_w']) - s(120)
    arm_x2 = back_x + s(params['back_w']) + s(params['seat_w'])
    ax.plot([arm_x1, arm_x2], [arm_y, arm_y], color=BLACK, linewidth=THIN)
    # Стойка
    chair_cx = back_x + s(params['back_w']) + s(params['seat_w']) / 2
    ax.plot([chair_cx, chair_cx], [floor_y, seat_y], color=BLACK, linewidth=THIN)
    # База 5-лучевая
    for ang in [-90, -30, 30, 90, 150, 210]:
        rad = np.radians(ang)
        ax.plot([chair_cx, chair_cx + 5*np.cos(rad)],
                [floor_y, floor_y + 5*np.sin(rad)],
                color=BLACK, linewidth=THIN)

    # ─── Точки тела ───
    # Бедро
    hip_x = back_x + s(params['back_w']) + s(params['slouch'])
    hip_y = seat_y
    # Колено (бедро горизонтально вперёд)
    knee_x = hip_x + s(params['thigh_len'])
    knee_y = seat_y
    # Голень: направление = (180° − knee_angle) относительно бедра (вперёд)
    # бедро идёт по +x, голень повёрнута на (knee_angle−180°) от +x
    shin_dir = params['knee_angle'] - 180  # в градусах
    foot_x = knee_x + s(params['shin_len']) * np.cos(np.radians(shin_dir))
    foot_y = knee_y + s(params['shin_len']) * np.sin(np.radians(shin_dir))
    # Стопа (вперёд от голеностопа)
    foot_end_x = foot_x + s(220) * np.cos(np.radians(shin_dir + 90))
    foot_end_y = foot_y + s(220) * np.sin(np.radians(shin_dir + 90))

    # Торс (наклон от вертикали на torso_angle вперёд)
    torso_len = s(params['torso_len'])
    shoulder_x = hip_x + torso_len * np.sin(np.radians(params['torso_angle']))
    shoulder_y = hip_y + torso_len * np.cos(np.radians(params['torso_angle']))

    # Шея (наклон от вертикали на neck_angle вперёд)
    neck_len = s(60)
    neck_x = shoulder_x + neck_len * np.sin(np.radians(params['neck_angle']))
    neck_y = shoulder_y + neck_len * np.cos(np.radians(params['neck_angle']))

    # Голова
    head_r = s(110) / 2
    head_cx = neck_x + head_r * np.sin(np.radians(params['neck_angle']))
    head_cy = neck_y + head_r * np.cos(np.radians(params['neck_angle']))

    # Глаз (передняя точка головы в направлении взгляда)
    eye_x = head_cx + head_r * 1.1 * np.sin(np.radians(params['neck_angle']))
    eye_y = head_cy + head_r * 0.2 * np.cos(np.radians(params['neck_angle']))

    # Плечо → локоть (плечо опущено, слегка вперёд)
    upper_arm_len = s(params['upper_arm_len'])
    elbow_x = shoulder_x + upper_arm_len * np.sin(np.radians(10))
    elbow_y = shoulder_y - upper_arm_len * np.cos(np.radians(10))
    # Предплечье: горизонтально вперёд + (90 − elbow_angle) наклон
    forearm_angle = -(90 - params['elbow_angle'])  # градусы от горизонтали
    forearm_len = s(params['forearm_len'])
    wrist_x = elbow_x + forearm_len * np.cos(np.radians(forearm_angle))
    wrist_y = elbow_y + forearm_len * np.sin(np.radians(forearm_angle))

    # ─── Отрисовка тела (толстые линии) ───
    seg = lambda x1, y1, x2, y2: ax.plot([x1, x2], [y1, y2],
                                          color=color, linewidth=THICK, zorder=5)
    seg(hip_x, hip_y, knee_x, knee_y)         # бедро
    seg(knee_x, knee_y, foot_x, foot_y)       # голень
    seg(foot_x, foot_y, foot_end_x, foot_end_y)  # стопа
    seg(hip_x, hip_y, shoulder_x, shoulder_y)  # торс
    seg(shoulder_x, shoulder_y, neck_x, neck_y)  # шея
    seg(neck_x, neck_y,
        head_cx - head_r * 0.5 * np.sin(np.radians(params['neck_angle'])),
        head_cy - head_r * 0.5 * np.cos(np.radians(params['neck_angle'])))  # голова-шея
    # Голова — круг
    ax.add_patch(Circle((head_cx, head_cy), head_r, facecolor=color,
                        edgecolor=BLACK, linewidth=THIN, zorder=6))
    # Глаз
    ax.plot([eye_x], [eye_y], 'o', color=BLACK, markersize=2.5, zorder=8)
    # Рука
    seg(shoulder_x, shoulder_y, elbow_x, elbow_y)  # плечо
    seg(elbow_x, elbow_y, wrist_x, wrist_y)        # предплечье

    # ─── Рабочий стол ───
    desk_top_y = floor_y + s(params['desk_h'])
    desk_x = wrist_x - s(50)
    desk_w = s(800)
    ax.plot([desk_x, desk_x + desk_w], [desk_top_y, desk_top_y],
            color=BLACK, linewidth=THICK)
    ax.plot([desk_x + 1, desk_x + 1], [floor_y, desk_top_y],
            color=BLACK, linewidth=THIN)
    ax.plot([desk_x + desk_w - 1, desk_x + desk_w - 1],
            [floor_y, desk_top_y], color=BLACK, linewidth=THIN)

    # Клавиатура
    kb_h = s(25)
    kb_w = s(420)
    kb_x = desk_x + s(80)
    kb_y = desk_top_y - kb_h
    ax.add_patch(Rectangle((kb_x, kb_y), kb_w, kb_h,
                           linewidth=THIN, edgecolor=BLACK, facecolor='white'))

    # ─── Монитор 19″ ───
    mon_w = s(70)
    mon_h = s(380)
    mon_stand_h = s(80)
    # Положение монитора: на заданном расстоянии «глаз → экран» по горизонтали
    screen_x = eye_x + s(params['eye_to_monitor'])
    mon_x = screen_x  # экран на левой грани монитора (лицевая сторона)
    mon_y = desk_top_y
    # Подставка
    ax.plot([mon_x + mon_w/2, mon_x + mon_w/2],
            [mon_y, mon_y + mon_stand_h], color=BLACK, linewidth=THIN)
    # Корпус
    ax.add_patch(Rectangle((mon_x, mon_y + mon_stand_h), mon_w, mon_h - mon_stand_h,
                           linewidth=THICK, edgecolor=BLACK, facecolor='#B0BEC5', zorder=4))
    # Экран (лицевая сторона)
    ax.plot([mon_x, mon_x],
            [mon_y + mon_stand_h, mon_y + mon_h],
            color=BLACK, linewidth=THICK)

    # Линия взгляда (от глаза к центру экрана)
    screen_cy = mon_y + mon_stand_h + (mon_h - mon_stand_h) / 2
    ax.plot([eye_x, mon_x], [eye_y, screen_cy],
            color=BLACK, linewidth=THIN, linestyle=(0, (4, 2)), zorder=3)
    # Горизонталь от глаза
    ax.plot([eye_x, mon_x], [eye_y, eye_y],
            color=BLACK, linewidth=THIN, linestyle=(0, (1, 2)), zorder=3)

    # ─── Вернуть геометрию для разметки углов ───
    return {
        'floor_y': floor_y,
        'seat_y': seat_y,
        'hip': (hip_x, hip_y),
        'knee': (knee_x, knee_y),
        'foot': (foot_x, foot_y),
        'shoulder': (shoulder_x, shoulder_y),
        'neck': (neck_x, neck_y),
        'head_c': (head_cx, head_cy),
        'head_r': head_r,
        'eye': (eye_x, eye_y),
        'elbow': (elbow_x, elbow_y),
        'wrist': (wrist_x, wrist_y),
        'desk_top_y': desk_top_y,
        'desk_x': desk_x,
        'desk_w': desk_w,
        'mon_x': mon_x,
        'mon_y': mon_y,
        'mon_w': mon_w,
        'mon_h': mon_h,
        'screen_c': (mon_x, screen_cy),
        'torso_angle': params['torso_angle'],
        'neck_angle': params['neck_angle'],
        'knee_angle': params['knee_angle'],
        'elbow_angle': params['elbow_angle'],
        'eye_to_monitor': params['eye_to_monitor'],
        'seat_h': params['seat_h'],
        'desk_h': params['desk_h'],
    }


# ═══════════════════════════════════════════════════════════════
# ПАРАМЕТРЫ ПОЗЫ — ФАКТ И НОРМА
# ═══════════════════════════════════════════════════════════════
# Базовые размеры (общие)
base = {
    'seat_w': 450, 'back_w': 40,
    'thigh_len': 450, 'shin_len': 500,
    'torso_len': 480, 'upper_arm_len': 280, 'forearm_len': 250,
    'desk_h': 760,
}

# ФАКТИЧЕСКОЕ положение (типовые нарушения):
#   - оператор ссутулился, корпус наклонён вперёд на 25°
#   - голова опущена на 35° (широкий угол «голова−торс»)
#   - колено острое 85° (ноги поджаты под стул)
#   - локоть острый 70° (предплечье задрано к монитору)
#   - расстояние «глаз−монитор» 450 мм (близко)
#   - высота сиденья 480 мм (немного занижена)
actual_params = {
    **base,
    'seat_h': 480,
    'back_h': 450,
    'slouch': 60,           # таз впереди спинки на 60 мм
    'torso_angle': 25,
    'neck_angle': 35,
    'knee_angle': 85,
    'elbow_angle': 70,
    'eye_to_monitor': 450,
}

# НОРМА по ГОСТ Р ИСО 9241-3-2003, ГОСТ 21855-2017:
#   - корпус отклонён назад на 5° (слабый наклон, нейтральная поза)
#   - голова на 10° вперёд (нормальный угол шеи)
#   - колено 100° (95–120°)
#   - локоть 95° (90–100°)
#   - «глаз−монитор» 650 мм (600–700 мм)
#   - высота сиденья 500 мм
norm_params = {
    **base,
    'seat_h': 500,
    'back_h': 480,
    'slouch': 0,
    'torso_angle': 5,
    'neck_angle': 10,
    'knee_angle': 100,
    'elbow_angle': 95,
    'eye_to_monitor': 650,
}


# ═══════════════════════════════════════════════════════════════
# ПАНЕЛЬ 1 — ФАКТИЧЕСКОЕ ПОЛОЖЕНИЕ (слева)
# ═══════════════════════════════════════════════════════════════
P1_X0, P1_Y0 = 25, 60      # пол под креслом
P1_W,  P1_H  = 125, 130

ax.text(P1_X0 + P1_W/2, P1_Y0 + P1_H + 5,
        'Фактическое положение',
        fontsize=11, ha='center', va='bottom', fontweight='bold', color=ACTUAL)

# Пол
floor_y1 = P1_Y0
ax.plot([P1_X0, P1_X0 + P1_W], [floor_y1, floor_y1],
        color=BLACK, linewidth=THICK)
# Штриховка пола
for hx in np.arange(P1_X0, P1_X0 + P1_W, 3):
    ax.plot([hx, hx - 1.5], [floor_y1, floor_y1 - 1.5],
            color=BLACK, linewidth=THIN)

# Оператор (факт)
g1 = draw_operator(ax, P1_X0 + 8, floor_y1, actual_params, ACTUAL)

# ─── Углы (нумерованные) ───
# 1 — наклон корпуса (угол между вертикалью и торсом, при hip)
hip1 = g1['hip']; sh1 = g1['shoulder']
# Вертикаль вверх от hip, торс к shoulder
ang1_torso = np.degrees(np.arctan2(sh1[0] - hip1[0], sh1[1] - hip1[1]))  # от вертикали
# Дуга: от 0° (вверх) до ang1_torso (вправо)
angle_mark(ax, hip1[0], hip1[1], 9, 0, ang1_torso,
           num=1, value=f"{int(actual_params['torso_angle'])}°",
           label_dir=(1, 0.3))

# 2 — наклон головы (между торсом и шеей, при shoulder)
sh1 = g1['shoulder']; nck1 = g1['neck']
# Направление торса (от shoulder назад к hip)
torso_back_dir = np.degrees(np.arctan2(hip1[1] - sh1[1], hip1[0] - sh1[0]))  # в matplotlib conv
# Направление шеи (от shoulder к neck)
neck_fwd_dir = np.degrees(np.arctan2(nck1[1] - sh1[1], nck1[0] - sh1[0]))
# Дуга: от torso_back_dir до neck_fwd_dir (против часовой)
# Эти два направления в matplotlib: торс назад-вниз = ~210°, шея вперёд-вверх = ~80°
# Угол между ними = (360 - 210) + 80 = ... проще посчитать через arctan2
# Угол наклона головы относительно торса:
neck_rel = actual_params['neck_angle'] - actual_params['torso_angle']
# Дуга от направления торса (вверх от плеча = +torso_angle от вертикали)
# до направления шеи (вверх от плеча = +neck_angle от вертикали)
# В matplotlib convention: вертикаль вверх = 90°
# Торс вверх от плеча = 90° + torso_angle (т.к. наклон вправо)
# Шея вверх от плеча = 90° + neck_angle
angle_mark(ax, sh1[0], sh1[1], 7,
           90 + actual_params['torso_angle'],
           90 + actual_params['neck_angle'],
           num=2, value=f"{int(neck_rel)}°",
           label_dir=(0.7, 0.7))

# 3 — угол в колене (между бедром и голенью, при knee)
kn1 = g1['knee']; ft1 = g1['foot']; hp1 = g1['hip']
# Бедро: hip → knee, направление = 0° (+x)
# Голень: knee → foot, направление = knee_angle - 180° (в matplotlib)
shin_dir1 = actual_params['knee_angle'] - 180
# Дуга: от 0° (бедро вперёд) до shin_dir1 (голень вниз)
angle_mark(ax, kn1[0], kn1[1], 8, shin_dir1, 0,
           num=3, value=f"{actual_params['knee_angle']}°",
           label_dir=(0.7, -0.7))

# 4 — угол в локте (между плечом и предплечьем, при elbow)
el1 = g1['elbow']; wr1 = g1['wrist']; sh1 = g1['shoulder']
# Плечо: shoulder → elbow. Угол = 10° вправо от вертикали вниз = -90° + 10° = -80° в matplotlib
# (10° вправо от вертикали вниз = направление вниз и слегка вправо = -90° + 10°? Нет.)
# matplotlib: 0°=вправо, 90°=вверх, -90°=вниз, 180°=влево
# Плечо идёт от плеча вниз-вправо под 10° от вертикали: matplotlib angle ≈ -90° + 10° = -80°
# Предплечье: горизонтально вперёд + (90 − elbow_angle) наклон
# При elbow_angle = 70°: forearm_angle = -(90-70) = -20° (20° вверх от горизонтали)
# matplotlib: -20° = чуть вверх от вправо
upper_arm_dir = -90 + 10  # = -80
forearm_dir = -(90 - actual_params['elbow_angle'])  # = -20 при 70°
angle_mark(ax, el1[0], el1[1], 7, upper_arm_dir, forearm_dir,
           num=4, value=f"{actual_params['elbow_angle']}°",
           label_dir=(1.0, 0.2))

# 5 — угол обзора экрана (между горизонталью и линией взгляда, при eye)
ey1 = g1['eye']; sc1 = g1['screen_c']
sight_angle_deg = np.degrees(np.arctan2(ey1[1] - sc1[1], sc1[0] - ey1[0]))
# Дуга: от 0° (горизонталь вправо) до -sight_angle_deg (вниз)
angle_mark(ax, ey1[0], ey1[1], 9, -sight_angle_deg, 0,
           num=5, value=f"{int(sight_angle_deg)}°",
           label_dir=(0.7, -0.5))

# ─── Расстояния (нумерованные) ───
# 6 — расстояние «газ − монитор»
dist_mark(ax, ey1[0], ey1[1] - 4, sc1[0], ey1[1] - 4,
          num=6, value=f"{actual_params['eye_to_monitor']}",
          side='bottom', offset=-4)

# 7 — высота сиденья
seat_x1 = P1_X0 + 8
dist_mark(ax, seat_x1, floor_y1, seat_x1, g1['seat_y'],
          num=7, value=f"{actual_params['seat_h']}",
          side='left', offset=-7)

# 8 — высота стола
desk_right1 = g1['desk_x'] + g1['desk_w']
dist_mark(ax, desk_right1, floor_y1, desk_right1, g1['desk_top_y'],
          num=8, value=f"{actual_params['desk_h']}",
          side='right', offset=7)

# 9 — высота глаз от пола
eye_h1 = int(round(g1['eye'][1] - floor_y1)) * 25  # обратно в мм
dist_mark(ax, g1['eye'][0] - 5, floor_y1, g1['eye'][0] - 5, g1['eye'][1],
          num=9, value=f"{eye_h1}",
          side='left', offset=-7)


# ═══════════════════════════════════════════════════════════════
# ПАНЕЛЬ 2 — НОРМА (справа)
# ═══════════════════════════════════════════════════════════════
P2_X0, P2_Y0 = 160, 60
P2_W,  P2_H  = 125, 130

ax.text(P2_X0 + P2_W/2, P2_Y0 + P2_H + 5,
        'Норма (ГОСТ Р ИСО 9241-3-2003, ГОСТ 21855-2017)',
        fontsize=11, ha='center', va='bottom', fontweight='bold', color=NORM)

# Пол
floor_y2 = P2_Y0
ax.plot([P2_X0, P2_X0 + P2_W], [floor_y2, floor_y2],
        color=BLACK, linewidth=THICK)
for hx in np.arange(P2_X0, P2_X0 + P2_W, 3):
    ax.plot([hx, hx - 1.5], [floor_y2, floor_y2 - 1.5],
            color=BLACK, linewidth=THIN)

# Оператор (норма)
g2 = draw_operator(ax, P2_X0 + 8, floor_y2, norm_params, NORM)

# Углы (те же номера 1–5)
hip2 = g2['hip']; sh2 = g2['shoulder']; nck2 = g2['neck']
kn2 = g2['knee']; ft2 = g2['foot']; el2 = g2['elbow']; wr2 = g2['wrist']
ey2 = g2['eye']; sc2 = g2['screen_c']

ang2_torso = np.degrees(np.arctan2(sh2[0] - hip2[0], sh2[1] - hip2[1]))
angle_mark(ax, hip2[0], hip2[1], 9, 0, ang2_torso,
           num=1, value=f"{int(norm_params['torso_angle'])}°",
           label_dir=(1, 0.3))

neck_rel2 = norm_params['neck_angle'] - norm_params['torso_angle']
angle_mark(ax, sh2[0], sh2[1], 7,
           90 + norm_params['torso_angle'],
           90 + norm_params['neck_angle'],
           num=2, value=f"{int(neck_rel2)}°",
           label_dir=(0.7, 0.7))

shin_dir2 = norm_params['knee_angle'] - 180
angle_mark(ax, kn2[0], kn2[1], 8, shin_dir2, 0,
           num=3, value=f"{norm_params['knee_angle']}°",
           label_dir=(0.7, -0.7))

upper_arm_dir2 = -90 + 10
forearm_dir2 = -(90 - norm_params['elbow_angle'])
angle_mark(ax, el2[0], el2[1], 7, upper_arm_dir2, forearm_dir2,
           num=4, value=f"{norm_params['elbow_angle']}°",
           label_dir=(1.0, 0.2))

sight_angle_deg2 = np.degrees(np.arctan2(ey2[1] - sc2[1], sc2[0] - ey2[0]))
angle_mark(ax, ey2[0], ey2[1], 9, -sight_angle_deg2, 0,
           num=5, value=f"{int(sight_angle_deg2)}°",
           label_dir=(0.7, -0.5))

# Расстояния
dist_mark(ax, ey2[0], ey2[1] - 4, sc2[0], ey2[1] - 4,
          num=6, value=f"{norm_params['eye_to_monitor']}",
          side='bottom', offset=-4)

seat_x2 = P2_X0 + 8
dist_mark(ax, seat_x2, floor_y2, seat_x2, g2['seat_y'],
          num=7, value=f"{norm_params['seat_h']}",
          side='left', offset=-7)

desk_right2 = g2['desk_x'] + g2['desk_w']
dist_mark(ax, desk_right2, floor_y2, desk_right2, g2['desk_top_y'],
          num=8, value=f"{norm_params['desk_h']}",
          side='right', offset=7)

eye_h2 = int(round(g2['eye'][1] - floor_y2)) * 25
dist_mark(ax, g2['eye'][0] - 5, floor_y2, g2['eye'][0] - 5, g2['eye'][1],
          num=9, value=f"{eye_h2}",
          side='left', offset=-7)


# ═══════════════════════════════════════════════════════════════
# ТАБЛИЦА-ЛЕГЕНДА (низ листа) — позиции 1–9
# ═══════════════════════════════════════════════════════════════
T_X0, T_Y0 = 22, 8
T_W,  T_H  = 200, 42   # ширина таблицы 200 мм, высота 42 мм

ax.add_patch(Rectangle((T_X0, T_Y0), T_W, T_H,
                       linewidth=THICK, edgecolor=BLACK, facecolor='white'))

# Заголовок таблицы
header_h = 6
ax.add_patch(Rectangle((T_X0, T_Y0 + T_H - header_h), T_W, header_h,
                       linewidth=THIN, edgecolor=BLACK, facecolor='#ECEFF1'))
ax.text(T_X0 + 8, T_Y0 + T_H - header_h/2, '№',
        fontsize=8, ha='center', va='center', fontweight='bold')
ax.text(T_X0 + 70, T_Y0 + T_H - header_h/2, 'Параметр',
        fontsize=8, ha='center', va='center', fontweight='bold')
ax.text(T_X0 + 140, T_Y0 + T_H - header_h/2, 'Факт',
        fontsize=8, ha='center', va='center', fontweight='bold', color=ACTUAL)
ax.text(T_X0 + 175, T_Y0 + T_H - header_h/2, 'Норма',
        fontsize=8, ha='center', va='center', fontweight='bold', color=NORM)

# Вертикальные деления
col_x = [T_X0 + 16, T_X0 + 124, T_X0 + 156, T_X0 + 194]
for x in col_x:
    ax.plot([x, x], [T_Y0, T_Y0 + T_H], color=BLACK, linewidth=THIN)

# Горизонтальные деления (9 строк)
rows_data = [
    ('1', 'Угол наклона корпуса (от вертикали)', '25°',  '5°'),
    ('2', 'Угол наклона головы (от торса)',       '10°',  '5°'),
    ('3', 'Угол в коленном суставе',              '85°',  '100°'),
    ('4', 'Угол в локтевом суставе',              '70°',  '95°'),
    ('5', 'Угол обзора экрана (ниже горизонта)',  '35°',  '18°'),
    ('6', 'Расстояние «газ — монитор», мм',       '450',  '650'),
    ('7', 'Высота сиденья, мм',                   '480',  '500'),
    ('8', 'Высота стола, мм',                     '760',  '760'),
    ('9', 'Высота глаз от пола, мм',              str(eye_h1), str(eye_h2)),
]
row_h = (T_H - header_h) / len(rows_data)
for i, (num, name, fact, norm) in enumerate(rows_data):
    y_row = T_Y0 + T_H - header_h - (i + 1) * row_h
    if i > 0:
        ax.plot([T_X0, T_X0 + T_W], [y_row + row_h, y_row + row_h],
                color=BLACK, linewidth=THIN)
    ax.text(T_X0 + 8, y_row + row_h/2, num,
            fontsize=7, ha='center', va='center', fontweight='bold')
    ax.text(T_X0 + 20, y_row + row_h/2, name,
            fontsize=7, ha='left', va='center')
    ax.text(T_X0 + 140, y_row + row_h/2, fact,
            fontsize=7, ha='center', va='center', color=ACTUAL, fontweight='bold')
    ax.text(T_X0 + 175, y_row + row_h/2, norm,
            fontsize=7, ha='center', va='center', color=NORM, fontweight='bold')


# ═══════════════════════════════════════════════════════════════
# ШТАМП (основная надпись, ГОСТ 2.104-2006)
# ═══════════════════════════════════════════════════════════════
SX = 227
SY = 8
SW = 65
SH = 42

ax.add_patch(Rectangle((SX, SY), SW, SH, linewidth=THICK,
                       edgecolor=BLACK, facecolor='white'))
# Деления штампа
ax.plot([SX + 22, SX + 22], [SY, SY + SH], color=BLACK, linewidth=THIN)
ax.plot([SX + 22 + 23, SX + 22 + 23], [SY, SY + SH], color=BLACK, linewidth=THIN)
# Правая колонка — лист/листов
right_x = SX + 22 + 23
for i in range(1, 3):
    y = SY + SH * i / 3
    ax.plot([right_x, SX + SW], [y, y], color=BLACK, linewidth=THIN)

# Средняя колонка
mid_x = SX + 22
mid_w = 23
ax.text(mid_x + mid_w/2, SY + SH - 4, 'Положение работника',
        fontsize=6, ha='center', va='center')
ax.text(mid_x + mid_w/2, SY + SH - 10, 'на РМ',
        fontsize=6, ha='center', va='center')
ax.text(mid_x + 2, SY + SH - 22, 'Масштаб', fontsize=5, ha='left', va='center')
ax.text(mid_x + mid_w - 2, SY + SH - 22, '1:25', fontsize=6, ha='right', va='center')
ax.text(mid_x + 2, SY + SH - 30, 'Разраб.', fontsize=5, ha='left', va='center')
ax.text(mid_x + mid_w - 2, SY + SH - 30, '_______', fontsize=6, ha='right', va='center')
ax.text(mid_x + 2, SY + 3, 'Пров.', fontsize=5, ha='left', va='center')
ax.text(mid_x + mid_w - 2, SY + 3, '_______', fontsize=6, ha='right', va='center')

# Левая колонка — обозначение (повёрнуто)
ax.text(SX + 11, SY + SH/2, 'БГТУ.464551.002',
        fontsize=7, ha='center', va='center', rotation=90)

# Правая колонка
ax.text(right_x + (SW - 22 - 23)/2, SY + SH * 5/6, 'Лист', fontsize=5, ha='center', va='center')
ax.text(right_x + (SW - 22 - 23)/2, SY + SH * 1/2, '1', fontsize=8, ha='center', va='center', fontweight='bold')
ax.text(right_x + (SW - 22 - 23)/2, SY + SH * 1/6, 'Листов', fontsize=5, ha='center', va='center')


# ═══════════════════════════════════════════════════════════════
# СОХРАНЕНИЕ
# ═══════════════════════════════════════════════════════════════
plt.savefig('/home/z/my-project/download/Chertezh_RM_posture.png',
            dpi=220, facecolor='white', bbox_inches=None)
plt.savefig('/home/z/my-project/download/Chertezh_RM_posture.pdf',
            facecolor='white', bbox_inches=None)
print('OK — saved PNG + PDF')
