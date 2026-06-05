# config.py — настройки дашборда «Формула блокбастера»
import matplotlib.pyplot as plt

# ── Данные ────────────────────────────────────────────────
CSV_PATH  = 'data/movies.csv'
DATE_COL  = 'date'
DATE_FMT  = '%Y-%m-%d'

# Четыре числовые колонки для RadioButtons
NUMERIC_COLS = {
    'Бюджет (млн $)':        'budget_mln',
    'Сборы (млн $)':         'revenue_mln',
    'Рейтинг IMDB':          'rating',
    'Оценка Metacritic':     'metascore',
}
DEFAULT_COL = 'budget_mln'

# ── Оформление — Тёмная / Ночная тема ────────────────────
STYLE   = 'dark_background'

# Палитра: Cyan · Magenta · Amber · Green · Red
PALETTE = ['#00D4FF', '#FF2D78', '#FFB400', '#00E676', '#FF4444']

TITLE    = 'Формула блокбастера: анатомия кино 2000–2023'
FIG_SIZE = (17, 9)

# ── Параметры графиков ────────────────────────────────────
HIST_BINS     = 28
SCATTER_ALPHA = 0.55
PIE_BINS      = 4
