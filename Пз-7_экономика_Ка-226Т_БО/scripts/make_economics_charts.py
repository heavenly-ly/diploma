#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Генерация диаграмм (Рис. 8.1–8.5) для экономического раздела."""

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
    N_list = [1, 2, 3, 4, 5, 10, 20, 50]
    p = [_serial(RESULTS["project"], N)["Cv_N_mln"] for N in N_list]
    t = [_serial(RESULTS["prototype"], N)["Cv_N_mln"] for N in N_list]
    fig, ax = plt.subplots(figsize=(7, 4.2), constrained_layout=True)
    ax.plot(N_list, p, 'o-', label='Проект (ВК-650В)', color='#c0392b', lw=2)
    ax.plot(N_list, t, 's--', label='Прототип (Arrius 2G1)', color='#2c3e50', lw=2)
    ax.set_xlabel('Размер серии N, шт.')
    ax.set_ylabel('Цена вертолёта, млн руб')
    ax.set_title('Рисунок 8.1 — Зависимость цены вертолёта от серийности выпуска', fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper right')
    fig.savefig(os.path.join(OUT, "fig_8_1_serial.png"), dpi=150)
    plt.close(fig)


def _transport(results, L):
    t = results["transport"]
    return t.get(L) or t.get(str(L))

def fig82_transport_cost():
    L_list = [100, 200, 300, 400, 500, 600]
    p = [_transport(RESULTS["project"], L)["Ctkm"] for L in L_list]
    t = [_transport(RESULTS["prototype"], L)["Ctkm"] for L in L_list]
    fig, ax = plt.subplots(figsize=(7, 4.2), constrained_layout=True)
    ax.plot(L_list, p, 'o-', label='Проект (ВК-650В)', color='#c0392b', lw=2)
    ax.plot(L_list, t, 's--', label='Прототип (Arrius 2G1)', color='#2c3e50', lw=2)
    ax.set_xlabel('Дальность перевозки L, км')
    ax.set_ylabel('Цена тонна-километра, руб/(т·км)')
    ax.set_title('Рисунок 8.2 — Зависимость цены транспортной операции от дальности', fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='lower right')
    fig.savefig(os.path.join(OUT, "fig_8_2_transport.png"), dpi=150)
    plt.close(fig)


def _invest(results, Tch):
    t = results["invest"]
    return t.get(Tch) or t.get(str(Tch))

def fig83_npv_project():
    years = list(range(0, 11))
    Tch_list = [1, 2, 3, 4, 5]
    colors = ['#3498db', '#2ecc71', '#f39c12', '#e74c3c', '#8e44ad']
    fig, ax = plt.subplots(figsize=(7, 4.5), constrained_layout=True)
    for Tch, c in zip(Tch_list, colors):
        cum = [_invest(RESULTS["project"], Tch)["cum_npv"][t] / 1e6 for t in years]
        ax.plot(years, cum, 'o-', label=f'{Tch} ч/д', color=c, lw=1.8)
    ax.axhline(0, color='black', lw=0.8)
    ax.set_xlabel('Год эксплуатации t')
    ax.set_ylabel('Накопленный ЧДД, млн руб')
    ax.set_title('Рисунок 8.3 — Изменение ЧДД по годам (проект, ВК-650В)', fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='lower right', ncol=2)
    fig.savefig(os.path.join(OUT, "fig_8_3_npv_project.png"), dpi=150)
    plt.close(fig)


def fig84_npv_prototype():
    years = list(range(0, 11))
    Tch_list = [1, 2, 3, 4, 5]
    colors = ['#3498db', '#2ecc71', '#f39c12', '#e74c3c', '#8e44ad']
    fig, ax = plt.subplots(figsize=(7, 4.5), constrained_layout=True)
    for Tch, c in zip(Tch_list, colors):
        cum = [_invest(RESULTS["prototype"], Tch)["cum_npv"][t] / 1e6 for t in years]
        ax.plot(years, cum, 'o-', label=f'{Tch} ч/д', color=c, lw=1.8)
    ax.axhline(0, color='black', lw=0.8)
    ax.set_xlabel('Год эксплуатации t')
    ax.set_ylabel('Накопленный ЧДД, млн руб')
    ax.set_title('Рисунок 8.4 — Изменение ЧДД по годам (прототип, Arrius 2G1)', fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='lower right', ncol=2)
    fig.savefig(os.path.join(OUT, "fig_8_4_npv_prototype.png"), dpi=150)
    plt.close(fig)


def fig85_info_model():
    fig, ax = plt.subplots(figsize=(8, 5.5), constrained_layout=True)
    ax.set_xlim(0, 10); ax.set_ylim(0, 7)
    ax.axis('off')
    ax.set_title('Рисунок 8.5 — Структура информационных связей отделения эксплуатации', fontsize=10, pad=10)
    boxes = [
        (0.3, 5.5, 2.0, 0.9, 'Конструкторские\nотделы', '#d5e8d4'),
        (0.3, 3.5, 2.0, 0.9, 'Технологическое\nбюро', '#d5e8d4'),
        (0.3, 1.5, 2.0, 0.9, 'Служба\nнорма-контроля', '#d5e8d4'),
        (3.5, 5.5, 2.5, 0.9, 'Отдел\nэксплуатационно-\nтехнической документации', '#dae8fc'),
        (3.5, 3.5, 2.5, 0.9, 'Отдел ремонтной\nдокументации', '#dae8fc'),
        (3.5, 1.5, 2.5, 0.9, 'Отдел интерактивной\nграфики', '#dae8fc'),
        (7.2, 5.5, 2.5, 0.9, 'Завод-\nизготовитель', '#ffe6cc'),
        (7.2, 3.5, 2.5, 0.9, 'Эксплуатант', '#ffe6cc'),
        (7.2, 1.5, 2.5, 0.9, 'Технический\nархив', '#ffe6cc'),
    ]
    for x, y, w, h, txt, c in boxes:
        rect = plt.Rectangle((x, y), w, h, facecolor=c, edgecolor='black', lw=1.2)
        ax.add_patch(rect)
        ax.text(x + w/2, y + h/2, txt, ha='center', va='center', fontsize=8)
    arrow_kw = dict(arrowstyle='->', lw=1.2, color='black')
    for y in (5.95, 3.95, 1.95):
        ax.annotate('', xy=(3.5, y), xytext=(2.3, y), arrowprops=arrow_kw)
    for y in (5.95, 3.95, 1.95):
        ax.annotate('', xy=(7.2, y), xytext=(6.0, y), arrowprops=arrow_kw)
    ax.annotate('', xy=(4.75, 4.4), xytext=(4.75, 5.5), arrowprops=arrow_kw)
    ax.annotate('', xy=(4.75, 2.4), xytext=(4.75, 3.5), arrowprops=arrow_kw)
    fig.savefig(os.path.join(OUT, "fig_8_5_info_model.png"), dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    fig81_serial_price()
    fig82_transport_cost()
    fig83_npv_project()
    fig84_npv_prototype()
    fig85_info_model()
    print(f"Figures saved to {OUT}")
    for f in sorted(os.listdir(OUT)):
        print(f"  {f}")
