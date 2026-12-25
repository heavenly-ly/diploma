#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Генерация диаграмм (Рис. 8.1–8.6) для экономической главы
патрульного вертолёта Ка-226Т с САИСЦ.

На каждом рисунке показаны и проект, и прототип.
Шрифт — Times New Roman (как в пояснительной записке)."""

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.normpath(os.path.join(SCRIPT_DIR, os.pardir))
OUT = os.path.join(BASE_DIR, "figures")
os.makedirs(OUT, exist_ok=True)

with open(os.path.join(SCRIPT_DIR, "results_economics_ka226t_bo.json"),
          encoding="utf-8") as f:
    RESULTS = json.load(f)

plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.size'] = 11

P = RESULTS["project"]
T = RESULTS["prototype"]
N_list = RESULTS["norms"]["N_list"]
Lb_list = RESULTS["norms"]["Lb_list"]
Tch_list = RESULTS["norms"]["Tch_d_list"]

# проект — тёмно-синий, прототип — красно-коричневый (различимы и в градациях серого)
C_PRO = '#1f4e79'
C_PROTO = '#a0332a'


def _serial(O, N):
    return O["serial"][str(N)]


def fig81_serial_price():
    """Рис. 8.1 — Зависимость цены вертолёта от серийности выпуска."""
    fig, ax = plt.subplots(figsize=(6.3, 3.9), constrained_layout=True)
    p = [_serial(P, N)["Cv_N_mln"] for N in N_list]
    t = [_serial(T, N)["Cv_N_mln"] for N in N_list]
    ax.plot(N_list, p, 'o-', label='Проект (ВК-650В, САИСЦ)', color=C_PRO, lw=1.8, ms=5.5)
    ax.plot(N_list, t, 's--', label='Прототип (Arrius 2G1)', color=C_PROTO, lw=1.8, ms=5.5)
    for N, a, b in zip(N_list, p, t):
        ax.annotate(f'{a:.0f}', (N, a), textcoords='offset points', xytext=(0, 7),
                    ha='center', fontsize=9, color=C_PRO)
        ax.annotate(f'{b:.0f}', (N, b), textcoords='offset points', xytext=(0, -14),
                    ha='center', fontsize=9, color=C_PROTO)
    ax.set_xlabel('Серийность выпуска N, шт.')
    ax.set_ylabel('Цена вертолёта, млн руб')
    ax.set_xticks(N_list)
    ax.set_xlim(-0.6, 11.2)
    ax.set_ylim(300, 720)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper right')
    fig.savefig(os.path.join(OUT, "fig_8_1_serial.png"), dpi=220)
    plt.close(fig)


def fig82_cost_structure():
    """Рис. 8.2 — Структура себестоимости лётного часа."""
    items = [("КР", "KR_la"), ("А", "A_la"), ("ГСМ", "GSM"), ("ТО", "TO"),
             ("АЭ", "AE"), ("ПР", "PR"), ("З", "Z_lps"), ("НЗ", "NZ")]
    labels = ["Капитальные ремонты (КР)", "Амортизация (А)", "ГСМ",
              "Техобслуживание (ТО)", "Аэропортовые расходы (АЭ)",
              "Прочие расходы (ПР)", "Оплата труда персонала (З)", "Начисления на ЗП (НЗ)"]
    vals_p = [P["hour"][k] for _, k in items]
    vals_t = [T["hour"][k] for _, k in items]
    y = range(len(items))
    h = 0.38
    fig, ax = plt.subplots(figsize=(6.3, 3.9), constrained_layout=True)
    ax.barh([i + h / 2 for i in y], vals_p, height=h, color=C_PRO, label='Проект (ВК-650В, САИСЦ)')
    ax.barh([i - h / 2 for i in y], vals_t, height=h, color=C_PROTO, label='Прототип (Arrius 2G1)')
    for i, (a, b) in enumerate(zip(vals_p, vals_t)):
        ax.text(a + 600, i + h / 2, f'{a:,.0f}'.replace(',', ' ').replace('.', ','), va='center', fontsize=8.5, color=C_PRO)
        ax.text(b + 600, i - h / 2, f'{b:,.0f}'.replace(',', ' ').replace('.', ','), va='center', fontsize=8.5, color=C_PROTO)
    ax.set_yticks(list(y))
    ax.set_yticklabels(labels, fontsize=9.5)
    ax.invert_yaxis()
    ax.set_xlabel('Затраты, руб/ч')
    ax.set_xlim(0, 58000)
    ax.set_xticks([0, 10000, 20000, 30000, 40000, 50000])
    ax.set_xticklabels(['0', '10 000', '20 000', '30 000', '40 000', '50 000'])
    ax.grid(True, axis='x', alpha=0.3)
    ax.legend(loc='lower right')
    fig.savefig(os.path.join(OUT, "fig_8_2_cost_structure.png"), dpi=220)
    plt.close(fig)


def fig83_patrol_price():
    """Рис. 8.3 — Цена единицы патрульных работ от удаления района."""
    fig, ax = plt.subplots(figsize=(6.3, 3.9), constrained_layout=True)
    p = [P["patrol"][str(L)]["C_km2"] for L in Lb_list]
    t = [T["patrol"][str(L)]["C_km2"] for L in Lb_list]
    ax.plot(Lb_list, p, 'o-', label='Проект (ВК-650В, САИСЦ)', color=C_PRO, lw=1.8, ms=5.5)
    ax.plot(Lb_list, t, 's--', label='Прототип (Arrius 2G1)', color=C_PROTO, lw=1.8, ms=5.5)
    ax.set_xlabel('Удаление района патрулирования от места базирования L, км')
    ax.set_ylabel('Цена единицы работ, руб/км²')
    ax.set_xticks(Lb_list)
    ax.set_xlim(-8, 160)
    ax.set_ylim(1800, 5600)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper left')
    fig.savefig(os.path.join(OUT, "fig_8_3_patrol.png"), dpi=220)
    plt.close(fig)


# цвет кривой — интенсивность эксплуатации (от 1 ч/д — тёмный, к 8 ч/д — светлый)
_COLORS = [plt.cm.viridis(v) for v in np.linspace(0.05, 0.86, len(Tch_list))]


def _npv_curves(O, Tch):
    return [v / 1e6 for v in O["invest"][str(Tch)]["cum_npv"]]


def _npv_axes(ax, main, other, marker_main, main_label, other_label):
    years = list(range(len(_npv_curves(P, Tch_list[0]))))
    for Tch, c in zip(Tch_list, _COLORS):
        ax.plot(years, _npv_curves(other, Tch), '--', color=c, lw=1.2)
    for Tch, c in zip(Tch_list, _COLORS):
        ax.plot(years, _npv_curves(main, Tch), marker_main, color=c, lw=1.7, ms=3.6,
                label=f'{Tch} ч/д')
    ax.set_xlabel('Срок эксплуатации t, лет')
    ax.set_ylabel('Накопленный ЧДД, млн руб')
    ax.set_xticks(years)
    ax.grid(True, alpha=0.3)
    # легенда — в верхнем левом углу (там кривые отсутствуют)
    ax.set_ylim(-2280, -780)
    ax.set_xlim(-0.4, 10.3)
    h, l = ax.get_legend_handles_labels()
    style = [Line2D([], [], color='black', lw=1.7, ls='-', label=main_label),
             Line2D([], [], color='black', lw=1.2, ls='--', label=other_label)]
    ax.legend(h + style, l + [s.get_label() for s in style], loc='upper left',
              ncol=2, fontsize=8.5, title='Интенсивность эксплуатации', title_fontsize=9)


def fig84_npv_project():
    """Рис. 8.4 — ЧДД по годам для проекта (штрихом — прототип), 1–8 ч/д."""
    fig, ax = plt.subplots(figsize=(6.3, 4.3), constrained_layout=True)
    _npv_axes(ax, P, T, 'o-', 'проект (сплошная линия)', 'прототип (штриховая линия)')
    fig.savefig(os.path.join(OUT, "fig_8_4_npv_project.png"), dpi=220)
    plt.close(fig)


def fig85_npv_prototype():
    """Рис. 8.5 — ЧДД по годам для прототипа (штрихом — проект), 1–8 ч/д."""
    fig, ax = plt.subplots(figsize=(6.3, 4.3), constrained_layout=True)
    _npv_axes(ax, T, P, 's-', 'прототип (сплошная линия)', 'проект (штриховая линия)')
    fig.savefig(os.path.join(OUT, "fig_8_5_npv_prototype.png"), dpi=220)
    plt.close(fig)


def fig86_info_model():
    """Рис. 8.6 — Информационная модель проекта (контур САИСЦ — НПУ)."""
    fig, ax = plt.subplots(figsize=(6.6, 4.3), constrained_layout=True)
    ax.set_xlim(-0.2, 16.2)
    ax.set_ylim(0.0, 10.0)
    ax.axis('off')

    c_src, c_cen, c_out, c_ops = '#ddebf7', '#fce4d6', '#e2efda', '#fff2cc'
    # key: (x, y, w, h, text, color)
    boxes = {
        'A': (0.6, 8.6, 4.0, 0.9, 'Главный конструктор', c_src),
        'B': (0.6, 7.1, 4.0, 1.0, 'Бюро САИСЦ\n(ГОЭС, бортовой вычислитель)', c_src),
        'C': (0.6, 5.7, 4.0, 0.9, 'Отдел НПУ и канала\nпередачи данных', c_src),
        'D': (0.6, 4.3, 4.0, 0.9, 'Отдел силовой установки\n(ВК-650В)', c_src),
        'E': (0.6, 2.9, 4.0, 0.9, 'Отдел несущей системы,\nтрансмиссии, фюзеляжа', c_src),
        'F': (0.6, 1.2, 4.0, 1.0, 'Весовое бюро,\nэкономическое бюро', c_src),
        'G': (6.3, 3.6, 4.0, 2.2, 'Проектная группа\nпатрульного вертолёта\n(ведущий конструктор)', c_cen),
        'H': (12.0, 8.6, 4.0, 0.9, 'Служба стандартизации\nи нормоконтроля', c_out),
        'I': (12.0, 7.0, 4.0, 0.9, 'Опытный завод', c_out),
        'J': (12.0, 5.4, 4.0, 0.9, 'Служба лётных испытаний', c_out),
        'K': (12.0, 1.6, 4.0, 1.3, 'Эксплуатант (береговая охрана),\nНПУ с двумя рабочими местами\nоператоров', c_ops),
    }
    for x, y, w, h, txt, c in boxes.values():
        ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=c, edgecolor='black', lw=1.0))
        ax.text(x + w / 2, y + h / 2, txt, ha='center', va='center', fontsize=8)

    arrow = dict(arrowstyle='-|>', lw=0.9, color='black', mutation_scale=10)

    def center(key, off=0.0):
        x, y, w, h = boxes[key][:4]
        return x + w / 2, y + h / 2 + off

    def edge(key, toward):
        """Точка границы блока key на луче к точке toward."""
        x, y, w, h = boxes[key][:4]
        cx, cy = center(key)
        dx, dy = toward[0] - cx, toward[1] - cy
        tx = (w / 2) / abs(dx) if dx else float('inf')
        ty = (h / 2) / abs(dy) if dy else float('inf')
        t = min(tx, ty)
        return cx + dx * t, cy + dy * t

    def link(src, dst, num, off):
        """Стрелка src -> dst; off смещает пару встречных стрелок по вертикали."""
        p1 = edge(src, center(dst, off))
        p2 = edge(dst, center(src, off))
        ax.annotate('', xy=p2, xytext=p1, arrowprops=arrow)
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        ax.text(mx, my + (0.1 if off >= 0 else -0.1), str(num), ha='center',
                va='bottom' if off >= 0 else 'top', fontsize=7.5)

    for key, n_to, n_from in (('A', 1, 2), ('B', 3, 4), ('C', 5, 6),
                              ('D', 7, 8), ('E', 9, 10), ('F', 11, 12)):
        link(key, 'G', n_to, 0.3)
        link('G', key, n_from, -0.3)
    for key, n_to, n_from in (('H', 13, 14), ('I', 15, 16), ('J', 17, 18)):
        link('G', key, n_to, 0.3)
        link(key, 'G', n_from, -0.3)
    link('G', 'K', 19, 0.0)

    # 20 — обратная связь «НПУ эксплуатанта -> бюро САИСЦ» по внешнему контуру
    xk, yk, wk, hk = boxes['K'][:4]
    yb = center('B')[1]
    dash = dict(lw=0.9, color='#595959', linestyle=(0, (4, 2)))
    ax.plot([xk + wk / 2, xk + wk / 2, 0.15, 0.15], [yk, 0.45, 0.45, yb], **dash)
    ax.annotate('', xy=(0.6, yb), xytext=(0.15, yb),
                arrowprops=dict(arrowstyle='-|>', mutation_scale=10, **dash))
    ax.text(8.3, 0.55, '20 — обратная связь: данные наблюдений САИСЦ, '
            'журналы неисправностей', ha='center', va='bottom', fontsize=7.5,
            color='#404040', style='italic')
    fig.savefig(os.path.join(OUT, "fig_8_6_info_model.png"), dpi=220)
    plt.close(fig)


if __name__ == "__main__":
    fig81_serial_price()
    fig82_cost_structure()
    fig83_patrol_price()
    fig84_npv_project()
    fig85_npv_prototype()
    fig86_info_model()
    print(f"Figures saved to {OUT}")
    for f in sorted(os.listdir(OUT)):
        print(f"  {f}")
