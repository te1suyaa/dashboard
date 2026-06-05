# widgets_ctrl.py — виджеты и интерактивность дашборда
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, RadioButtons, Button
import numpy as np
from config import NUMERIC_COLS, PALETTE, DATE_COL, TITLE
from data_loader import filter_by_period, get_date_labels
from plots import plot_line, plot_histogram, plot_scatter, plot_pie, clear_axes


def setup_widgets(fig, axes_plots: dict, df_full):
    """
    Создать все виджеты (Slider × 2, RadioButtons, Button «Сброс»),
    зарегистрировать callback-функции для интерактивного обновления графиков.

    Параметры
    ----------
    fig        : matplotlib.figure.Figure — главное окно дашборда
    axes_plots : dict с ключами 'line', 'hist', 'scat', 'pie' → Axes объекты
    df_full    : полный DataFrame (не фильтрованный)

    Возвращает словарь виджетов — ОБЯЗАТЕЛЬНО сохранить в переменную,
    иначе сборщик мусора Python уничтожит объекты и виджеты перестанут работать.
    """
    n = len(df_full)
    ax_line = axes_plots['line']
    ax_hist = axes_plots['hist']
    ax_scat = axes_plots['scat']
    ax_pie  = axes_plots['pie']

    # ── Зарезервировать Axes для виджетов ────────────────────────────────────
    # fig.add_axes([left, bottom, width, height]) — координаты в долях Figure
    ax_sl_start = fig.add_axes([0.08, 0.11, 0.38, 0.025])
    ax_sl_end   = fig.add_axes([0.08, 0.06, 0.38, 0.025])
    ax_radio    = fig.add_axes([0.54, 0.02, 0.20, 0.17])
    ax_reset    = fig.add_axes([0.78, 0.06, 0.09, 0.045])

    # Убрать рамки у панели виджетов
    for spine in ax_radio.spines.values():
        spine.set_visible(False)

    # ── Создать виджеты ───────────────────────────────────────────────────────
    sl_start = Slider(
        ax=ax_sl_start,
        label='Начало',
        valmin=0,
        valmax=n - 1,
        valinit=0,
        valstep=1,
        color=PALETTE[0],
    )
    sl_end = Slider(
        ax=ax_sl_end,
        label='Конец ',
        valmin=0,
        valmax=n - 1,
        valinit=n - 1,
        valstep=1,
        color=PALETTE[1],
    )
    radio = RadioButtons(
        ax=ax_radio,
        labels=list(NUMERIC_COLS.keys()),
        activecolor=PALETTE[0],
    )
    btn_reset = Button(
        ax_reset, 'Сброс',
        color='0.15', hovercolor='0.28'
    )

    # Стиль слайдеров
    sl_start.label.set_color('0.75')
    sl_start.label.set_fontsize(8)
    sl_end.label.set_color('0.75')
    sl_end.label.set_fontsize(8)

    # Стиль RadioButtons
    for label_obj in radio.labels:
        label_obj.set_color('0.85')
        label_obj.set_fontsize(8.5)

    btn_reset.label.set_color('0.85')
    btn_reset.label.set_fontsize(8)

    # Метки дат под слайдерами
    date_labels = get_date_labels(df_full, n=7)
    for i, lbl in enumerate(date_labels):
        fig.text(0.08 + i * 0.063, 0.145, lbl,
                 fontsize=6.5, ha='center', color='0.5')

    # Заголовок панели управления
    fig.text(0.08, 0.195, '◈  Управление дашбордом',
             fontsize=9, fontweight='bold', color=PALETTE[0])
    fig.text(0.08, 0.168, '← Временной диапазон (фильмы по дате выхода) →',
             fontsize=7.5, color='0.45')
    fig.text(0.54, 0.20, '◈  Показатель:',
             fontsize=9, fontweight='bold', color=PALETTE[0])

    # ── Центральный updater ───────────────────────────────────────────────────
    def redraw():
        """
        Пересчитать фильтрованный датасет и синхронно перерисовать
        все 4 графика дашборда. Вызывается при любом изменении виджетов.
        """
        start = int(sl_start.val)
        end   = int(sl_end.val)

        # Гарантировать корректный порядок: start < end
        if start >= end:
            end = min(start + 1, n - 1)
            sl_end.set_val(end)

        df_filt = filter_by_period(df_full, start, end)

        # Получить ключ выбранной колонки
        col_label = radio.value_selected
        col_key   = NUMERIC_COLS[col_label]

        # Обновить заголовок Figure с текущим диапазоном и колонкой
        d_from = df_filt[DATE_COL].min().strftime('%d.%m.%Y')
        d_to   = df_filt[DATE_COL].max().strftime('%d.%m.%Y')
        n_shown = len(df_filt)
        fig.suptitle(
            f'{TITLE}   │   {d_from} — {d_to}   │   {col_label}   │   n={n_shown}',
            fontsize=11, fontweight='bold', y=0.985, color='white'
        )

        # Очистить все 4 Axes перед перерисовкой (избежать наложения)
        clear_axes([ax_line, ax_hist, ax_scat, ax_pie])

        # Перерисовать все 4 графика синхронно
        plot_line     (ax_line, df_filt, col_key, col_label)
        plot_histogram(ax_hist, df_filt, col_key, col_label)
        plot_scatter  (ax_scat, df_filt, col_key, col_label)
        plot_pie      (ax_pie,  df_filt, col_key, col_label)

        # Отложенная перерисовка окна (draw_idle ждёт конца события — безопаснее draw)
        fig.canvas.draw_idle()

    # ── Зарегистрировать callback'и ───────────────────────────────────────────
    sl_start.on_changed(lambda val: redraw())
    sl_end.on_changed(  lambda val: redraw())
    radio.on_clicked(   lambda lbl: redraw())

    def on_reset(event):
        """Сбросить оба слайдера к начальным значениям (весь диапазон)."""
        sl_start.reset()
        sl_end.reset()
        redraw()

    btn_reset.on_clicked(on_reset)

    # Вернуть словарь виджетов — Python НЕ удалит их из памяти, пока
    # переменная в main.py держит ссылку
    return {
        'sl_start':  sl_start,
        'sl_end':    sl_end,
        'radio':     radio,
        'btn_reset': btn_reset,
    }
