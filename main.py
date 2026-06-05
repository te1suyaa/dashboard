# main.py — точка входа дашборда «Формула блокбастера: анатомия кино 2000–2023»
#
# Запуск:  python main.py
#
# Архитектура matplotlib:
#   Figure  — всё окно целиком (аналог листа бумаги)
#   Axes    — один отдельный график (система координат X/Y)
#   subplot — сетка из Axes, создаётся через plt.subplots(nrows, ncols)
#   Artist  — всё что рисуется: линии, патчи, текст (Figure и Axes тоже Artists)
#
# Схема иерархии этого дашборда:
#   Figure (17×9 дюймов)
#   ├── Axes [0,0]  — plot_line()       линейный график + rolling mean
#   ├── Axes [0,1]  — plot_histogram()  гистограмма + mean/median
#   ├── Axes [1,0]  — plot_scatter()    scatter + линия тренда
#   ├── Axes [1,1]  — plot_pie()        pie chart по квантилям
#   ├── ax_sl_start — Slider «Начало»   (add_axes)
#   ├── ax_sl_end   — Slider «Конец»    (add_axes)
#   ├── ax_radio    — RadioButtons      (add_axes)
#   └── ax_reset    — Button «Сброс»    (add_axes)
#
# Виджеты тоже живут в Axes-объектах, поэтому под них
# зарезервировано пространство через gridspec_kw={'bottom': 0.22}

import matplotlib.pyplot as plt
from config import STYLE, FIG_SIZE, TITLE, DEFAULT_COL, NUMERIC_COLS
from data_loader import load_and_prepare
from plots import plot_line, plot_histogram, plot_scatter, plot_pie
from widgets_ctrl import setup_widgets

# ── 1. Визуальный стиль ───────────────────────────────────────────────────────
plt.style.use(STYLE)

# ── 2. Загрузка данных ────────────────────────────────────────────────────────
df = load_and_prepare()

# ── 3. Figure с сеткой subplot'ов ─────────────────────────────────────────────
# gridspec_kw={'bottom': 0.22} резервирует 22% высоты снизу под виджеты.
# hspace и wspace — отступы между subplot'ами (в долях от размера Axes).
fig, axes = plt.subplots(
    nrows=2, ncols=2,
    figsize=FIG_SIZE,
    gridspec_kw={
        'hspace': 0.42,
        'wspace': 0.32,
        'bottom': 0.22,   # ← зарезервировано для виджетов (Slider, RadioButtons)
        'top':    0.93,
        'left':   0.07,
        'right':  0.97,
    },
)

fig.suptitle(TITLE, fontsize=13, fontweight='bold', y=0.985, color='white')
fig.patch.set_facecolor('#0d0d1a')  # тёмный фон самого окна

# Именованные ссылки на каждый Axes
ax_line, ax_hist = axes[0]
ax_scat, ax_pie  = axes[1]

# Тёмный фон для всех subplot'ов
for ax in [ax_line, ax_hist, ax_scat, ax_pie]:
    ax.set_facecolor('#14142a')

axes_dict = {
    'line': ax_line,
    'hist': ax_hist,
    'scat': ax_scat,
    'pie':  ax_pie,
}

# ── 4. Начальная отрисовка (полный диапазон, колонка по умолчанию) ────────────
label = {v: k for k, v in NUMERIC_COLS.items()}[DEFAULT_COL]
plot_line     (ax_line, df, DEFAULT_COL, label)
plot_histogram(ax_hist, df, DEFAULT_COL, label)
plot_scatter  (ax_scat, df, DEFAULT_COL, label)
plot_pie      (ax_pie,  df, DEFAULT_COL, label)

# ── 5. Виджеты ────────────────────────────────────────────────────────────────
# ВАЖНО: сохранить результат в переменную `widgets`.
# Если написать просто setup_widgets(...) без присвоения —
# Python уничтожит объекты виджетов через сборщик мусора
# и они перестанут реагировать на действия пользователя.
widgets = setup_widgets(fig, axes_dict, df)

# ── 6. Показать окно ──────────────────────────────────────────────────────────
plt.show()
