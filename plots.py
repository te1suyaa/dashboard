# plots.py — функции четырёх графиков дашборда «Формула блокбастера»
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
import pandas as pd
from config import PALETTE, HIST_BINS, SCATTER_ALPHA, PIE_BINS, DATE_COL


def clear_axes(axes: list) -> None:
    """Очистить список Axes перед перерисовкой, чтобы не было наложения."""
    for ax in axes:
        ax.cla()


# ── График 1: Линейный ────────────────────────────────────────────────────────
def plot_line(ax, df: pd.DataFrame, col: str, label: str) -> None:
    """
    Линейный график значения col по дате выхода фильма.
    Добавляет скользящее среднее (7 точек) и аннотацию максимума.
    Используется для отслеживания динамики показателя во времени.
    """
    if df.empty or col not in df.columns:
        ax.text(0.5, 0.5, 'Нет данных', ha='center', va='center',
                transform=ax.transAxes, color='white', fontsize=12)
        return

    data = df[col].dropna()
    if data.empty:
        return

    # Основная линия — прозрачная (фон)
    ax.plot(df[DATE_COL], df[col],
            color=PALETTE[0], alpha=0.3, linewidth=0.8, label='Значения')

    # Скользящее среднее
    window = min(7, len(df))
    rolling = df[col].rolling(window, min_periods=1).mean()
    ax.plot(df[DATE_COL], rolling,
            color=PALETTE[0], linewidth=2.2, label=f'Среднее ({window})')

    # Заполнить область под скользящим средним
    ax.fill_between(df[DATE_COL], rolling, alpha=0.08, color=PALETTE[0])

    # Форматирование осей
    ax.set_title(f'Динамика: {label}', fontweight='bold', pad=10,
                 color='white', fontsize=10)
    ax.set_xlabel('')
    ax.set_ylabel(label, color='0.7', fontsize=8)
    ax.legend(loc='upper left', fontsize=7, framealpha=0.2)
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    ax.xaxis.set_major_locator(mdates.YearLocator(3))
    ax.tick_params(axis='x', rotation=30, labelsize=7, colors='0.6')
    ax.tick_params(axis='y', labelsize=7, colors='0.6')

    # Аннотация максимума
    if data.notna().any():
        idx_max = data.idxmax()
        ax.annotate(
            f'max={df.loc[idx_max, col]:.1f}',
            xy=(df.loc[idx_max, DATE_COL], df.loc[idx_max, col]),
            xytext=(10, -18), textcoords='offset points',
            fontsize=7, color=PALETTE[1],
            arrowprops=dict(arrowstyle='->', color=PALETTE[1], lw=1.2)
        )

    # Сетка
    ax.grid(True, alpha=0.12, linewidth=0.5)


# ── График 2: Гистограмма ─────────────────────────────────────────────────────
def plot_histogram(ax, df: pd.DataFrame, col: str, label: str) -> None:
    """
    Гистограмма распределения значений col.
    Отображает вертикальные линии среднего (mean) и медианы (median).
    Позволяет видеть форму распределения бюджетов, сборов или рейтингов.
    """
    data = df[col].dropna()
    if data.empty:
        return

    ax.hist(data, bins=HIST_BINS, color=PALETTE[1],
            edgecolor='#1a1a2e', linewidth=0.4, alpha=0.85)

    mean_val   = data.mean()
    median_val = data.median()

    ax.axvline(mean_val,   color=PALETTE[2], linewidth=1.8,
               linestyle='--', label=f'mean={mean_val:.1f}')
    ax.axvline(median_val, color=PALETTE[3], linewidth=1.8,
               linestyle=':',  label=f'median={median_val:.1f}')

    ax.set_title(f'Распределение: {label}', fontweight='bold', pad=10,
                 color='white', fontsize=10)
    ax.set_xlabel(label, color='0.7', fontsize=8)
    ax.set_ylabel('Частота', color='0.7', fontsize=8)
    ax.legend(fontsize=7, framealpha=0.2)
    ax.tick_params(labelsize=7, colors='0.6')
    ax.grid(True, axis='y', alpha=0.12, linewidth=0.5)


# ── График 3: Scatter plot ────────────────────────────────────────────────────
def plot_scatter(ax, df: pd.DataFrame, col: str, label: str) -> None:
    """
    Scatter plot значений col в хронологическом порядке.
    Цвет каждой точки отражает относительную величину (нормализованная colormap).
    Линия тренда (полином 1-й степени) показывает общее направление изменений.
    """
    data = df[col].dropna()
    if data.empty or len(data) < 2:
        return

    # Нормализация для colormap
    normed = (data - data.min()) / (data.max() - data.min() + 1e-9)

    ax.scatter(
        range(len(data)),
        data.values,
        c=normed,
        cmap='plasma',
        alpha=SCATTER_ALPHA,
        s=14,
        edgecolors='none',
    )

    # Линия тренда (линейная регрессия)
    z     = np.polyfit(range(len(data)), data.values, 1)
    trend = np.poly1d(z)(range(len(data)))
    ax.plot(range(len(data)), trend,
            color=PALETTE[4], linewidth=1.8, linestyle='--',
            label=f'Тренд (k={z[0]:+.3f})')

    ax.set_title(f'Разброс с трендом: {label}', fontweight='bold', pad=10,
                 color='white', fontsize=10)
    ax.set_xlabel('Индекс фильма (хронологически)', color='0.7', fontsize=8)
    ax.set_ylabel(label, color='0.7', fontsize=8)
    ax.legend(fontsize=7, framealpha=0.2)
    ax.tick_params(labelsize=7, colors='0.6')
    ax.grid(True, alpha=0.12, linewidth=0.5)


# ── График 4: Pie chart ───────────────────────────────────────────────────────
def plot_pie(ax, df: pd.DataFrame, col: str, label: str) -> None:
    """
    Pie chart распределения значений col по квантильным диапазонам (PIE_BINS сегментов).
    Разбивает числовой ряд на равные по количеству наблюдений группы:
    «низкий», «средний», «выше среднего», «высокий» — и показывает их доли.
    """
    data = df[col].dropna()
    if data.empty or len(data) < PIE_BINS:
        return

    try:
        cats = pd.qcut(data, q=PIE_BINS, duplicates='drop')
    except ValueError:
        cats = pd.cut(data, bins=PIE_BINS)

    counts = cats.value_counts().sort_index()
    # Красивые короткие метки вместо интервалов
    tier_names = ['Низкий', 'Средний', 'Высокий', 'Топ'][:len(counts)]
    # Если квантилей меньше PIE_BINS — подрезать метки
    tier_names = tier_names[:len(counts)]

    ax.pie(
        counts.values,
        labels=tier_names,
        autopct='%1.1f%%',
        colors=PALETTE[:len(counts)],
        startangle=90,
        wedgeprops={'edgecolor': '#0d0d1a', 'linewidth': 2},
        pctdistance=0.72,
        textprops={'fontsize': 8, 'color': 'white'},
    )
    ax.set_title(f'Доли уровней: {label}', fontweight='bold', pad=10,
                 color='white', fontsize=10)
