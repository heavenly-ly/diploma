#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Генерация диаграмм (Рис. 8.1–8.5) для экономического раздела
патрульного вертолёта Ка-226Т."""

import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

# Шрифт для кириллицы
fm.fontManager.addfont('/usr/share/fonts/truetype/chinese/NotoSansSC-Regular.ttf')
plt.rcParams['font.sans-serif'] = ['Noto Sans SC', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.size'] = 10

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
RESULTS = json.load(open(os.path.join(SCRIPT_DIR, "results_economics_ka226t_bo.json"),
                         encoding="utf-8"))
OUT = "/home/z/my-project/download/figures_economics"
os.makedirs(OUT, exist_ok=True)


def _serial(results, N):
    s = results["serial"]
    return s.get(N) or s.get(str(N))

def fig81_serial_price():
    """Рис. 8.1 — Зависимость цены вертолёта от серийности."""
    N_list = [1, 2, 3, 4, 5, 10, 20, 50]
    p = [_serial(RESULTS["project"], N)["Cv_N_mln"] for N in N_list]
    t = [_serial(RESULTS["prototype"], N)["Cv_N_mln"] for N in N_list]
    fig, ax = plt.subplots(figsize=(7, 4.2), constrained_layout=True)
    ax.plot(N_list, p, 'o-', label='Проект (ВК-650В)', color='#c0392b', lw=2)
    ax.plot(N_list, t, 's--', label='Прототип (Arrius 2G1)', color='#2c3e50', lw=2)
    ax.set_xlabel('Размер серии N, шт.')
    ax.set_ylabel('Цена вертолёта, млн руб')
    ax.set_title('Зависимость цены вертолёта от серийности выпуска', fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper right')
    fig.savefig(os.path.join(OUT, "fig_8_1_serial.png"), dpi=150)
    plt.close(fig)


def _patrol(results, L):
    t = results["transport"]
    return t.get(L) or t.get(str(L))

def fig82_patrol_cost():
    """Рис. 8.2 — Цена квадратного километра патрулирования от
    протяжённости маршрута."""
    L_list = [100, 200, 300, 400, 500, 600]
    p = [_patrol(RESULTS["project"], L)["Ckm2"] for L in L_list]
    t = [_patrol(RESULTS["prototype"], L)["Ckm2"] for L in L_list]
    fig, ax = plt.subplots(figsize=(7, 4.2), constrained_layout=True)
    ax.plot(L_list, p, 'o-', label='Проект (ВК-650В)', color='#c0392b', lw=2)
    ax.plot(L_list, t, 's--', label='Прототип (Arrius 2G1)', color='#2c3e50', lw=2)
    ax.set_xlabel('Протяжённость маршрута патрулирования L, км')
    ax.set_ylabel('Цена кв. километра патрулирования, руб/км²')
    ax.set_title('Зависимость цены патрульной операции от протяжённости маршрута',
                 fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper right')
    fig.savefig(os.path.join(OUT, "fig_8_2_patrol.png"), dpi=150)
    plt.close(fig)


def _invest(results, Tch):
    t = results["invest"]
    return t.get(Tch) or t.get(str(Tch))

def fig83_npv_project():
    """Рис. 8.3 — ЧДД по годам, проект."""
    years = list(range(0, 11))
    Tch_list = [1, 2, 3, 4, 5]
    colors = ['#3498db', '#2ecc71', '#f39c12', '#e74c3c', '#8e44ad']
    fig, ax = plt.subplots(figsize=(7, 4.5), constrained_layout=True)
    for Tch, c in zip(Tch_list, colors):
        cum = [_invest(RESULTS["project"], Tch)["cum_npv"][t] / 1e6
               for t in years]
        ax.plot(years, cum, 'o-', label=f'{Tch} ч/д', color=c, lw=1.8)
    ax.axhline(0, color='black', lw=0.8)
    ax.set_xlabel('Год эксплуатации t')
    ax.set_ylabel('Накопленный ЧДД, млн руб')
    ax.set_title('Изменение ЧДД по годам (проект, ВК-650В)', fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='lower right', ncol=2)
    fig.savefig(os.path.join(OUT, "fig_8_3_npv_project.png"), dpi=150)
    plt.close(fig)


def fig84_npv_prototype():
    """Рис. 8.4 — ЧДД по годам, прототип."""
    years = list(range(0, 11))
    Tch_list = [1, 2, 3, 4, 5]
    colors = ['#3498db', '#2ecc71', '#f39c12', '#e74c3c', '#8e44ad']
    fig, ax = plt.subplots(figsize=(7, 4.5), constrained_layout=True)
    for Tch, c in zip(Tch_list, colors):
        cum = [_invest(RESULTS["prototype"], Tch)["cum_npv"][t] / 1e6
               for t in years]
        ax.plot(years, cum, 'o-', label=f'{Tch} ч/д', color=c, lw=1.8)
    ax.axhline(0, color='black', lw=0.8)
    ax.set_xlabel('Год эксплуатации t')
    ax.set_ylabel('Накопленный ЧДД, млн руб')
    ax.set_title('Изменение ЧДД по годам (прототип, Arrius 2G1)', fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='lower right', ncol=2)
    fig.savefig(os.path.join(OUT, "fig_8_4_npv_prototype.png"), dpi=150)
    plt.close(fig)


def fig85_info_model():
    """Рис. 8.5 — Структура информационных связей отделения эксплуатации
    патрульного вертолёта с САИСЦ и НПУ."""
    fig, ax = plt.subplots(figsize=(8.6, 6.6), constrained_layout=True)
    ax.set_xlim(-2.6, 12.5); ax.set_ylim(-1.9, 8)
    ax.axis('off')

    # Блоки: (x, y, w, h, text, color)
    boxes = [
        # Источники данных (слева, 3 блока)
        (0.2, 6.6, 2.6, 1.1, 'Конструкторские\nотделы\n(планер, СУ)', '#d5e8d4'),
        (0.2, 4.4, 2.6, 1.1, 'Бюро САИСЦ\n(спецчасть,\nсистема наблюдения)', '#d9ead3'),
        (0.2, 2.2, 2.6, 1.1, 'Технологическое\nбюро', '#d5e8d4'),
        # Отделение эксплуатации (центр: 3 отдела + служба норма-контроля)
        (3.8, 6.6, 3.2, 1.1, 'Отдел эксплуатационно-\nтехнической документации\n(РЭ, регламент ТО\nСАИСЦ)', '#dae8fc'),
        (3.8, 4.4, 3.2, 1.1, 'Отдел ремонтной\nдокументации\n(ВК-650В, трансмиссия,\nГОЭС)', '#dae8fc'),
        (3.8, 2.2, 3.2, 1.1, 'Отдел интерактивной\nграфики (обучение\nоператоров НПУ)', '#dae8fc'),
        (3.8, 0.2, 3.2, 1.1, 'Служба стандартизации\nи норма-контроля', '#d5e8d4'),
        # Адресаты (справа, 3 блока)
        (8.0, 6.6, 3.4, 1.1, 'Завод-изготовитель', '#ffe6cc'),
        (8.0, 4.4, 3.4, 1.1, 'НПУ эксплуатанта\n(2 рабочих места\nоператоров)', '#fff2cc'),
        (8.0, 0.2, 3.4, 1.1, 'Технический архив', '#ffe6cc'),
    ]
    for x, y, w, h, txt, c in boxes:
        rect = plt.Rectangle((x, y), w, h, facecolor=c, edgecolor='black', lw=1.2)
        ax.add_patch(rect)
        ax.text(x + w/2, y + h/2, txt, ha='center', va='center', fontsize=8)

    # Стрелки: источники → отделы эксплуатации
    arrow_kw = dict(arrowstyle='->', lw=1.1, color='black')
    for y in (7.15, 4.95, 2.75):
        ax.annotate('', xy=(3.8, y), xytext=(2.8, y), arrowprops=arrow_kw)
    # Отделы эксплуатации → адресаты
    for y in (7.15, 4.95):
        ax.annotate('', xy=(8.0, y), xytext=(7.0, y), arrowprops=arrow_kw)
    # Внутренние связи между отделами
    ax.annotate('', xy=(5.4, 5.5), xytext=(5.4, 6.6), arrowprops=arrow_kw)
    ax.annotate('', xy=(5.4, 3.3), xytext=(5.4, 4.4), arrowprops=arrow_kw)
    # Отделы → служба норма-контроля → технический архив
    ax.annotate('', xy=(5.4, 1.3), xytext=(5.4, 2.2), arrowprops=arrow_kw)
    ax.annotate('', xy=(8.0, 0.75), xytext=(7.0, 0.75), arrowprops=arrow_kw)

    # Обратная связь НПУ → бюро САИСЦ: маршрут по внешнему контуру
    # (не пересекает блоки): от правой стенки НПУ вправо, вниз, влево, вверх
    xs = [11.4, 12.05, 12.05, -1.75, -1.75]
    ys = [4.95, 4.95, -1.3, -1.3, 4.95]
    ax.plot(xs, ys, lw=1.1, color='#7f8c8d', linestyle=(0, (5, 3)))
    ax.annotate('', xy=(0.2, 4.95), xytext=(-0.5, 4.95),
                arrowprops=dict(arrowstyle='->', lw=1.1, color='#7f8c8d',
                                linestyle=(0, (5, 3))))
    # точки подключения контура обратной связи
    ax.plot([11.4], [4.95], marker='o', ms=3.5, color='#7f8c8d')
    # Подпись обратной связи — над нижним маршрутом, тёмным цветом
    ax.text(5.15, -1.65, 'обратная связь: данные наблюдений САИСЦ, '
            'журналы неисправностей, формуляры', fontsize=7.5,
            style='italic', color='#2c3e50', ha='center')

    fig.savefig(os.path.join(OUT, "fig_8_5_info_model.png"), dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    fig81_serial_price()
    fig82_patrol_cost()
    fig83_npv_project()
    fig84_npv_prototype()
    fig85_info_model()
    print(f"Figures saved to {OUT}")
    for f in sorted(os.listdir(OUT)):
        print(f"  {f}")
