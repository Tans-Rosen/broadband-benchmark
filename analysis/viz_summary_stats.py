"""
Chart 04 – Summary Statistics
==============================
Two-section layout:

Top (full width) — Download speed statistics table:
  Mean, median, standard deviation, min, max, and sample size
  for each platform series.

Bottom — Mean metric per platform/series with ±1 SD error bars:
  Col 1  Download speed (Mbps)
  Col 2  Upload speed (Mbps)
  Col 3  Latency (ms)

Statistics use all successful measurements (no daily-median aggregation).

Output
------
results/04_summary_stats.png
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.lines
import pandas as pd
import numpy as np

from data_loader import (
    load_all_data,
    SERIES_ORDER, SERIES_COLORS, SERIES_DISPLAY,
    RESULTS_DIR,
)

OUTPUT_PATH = RESULTS_DIR / '04_summary_stats.png'


def _stats_table(ax, df):
    """Full-width download speed statistics table — top half of figure."""
    valid = df[df['download_mbps'].notna()]

    rows = []
    for s in SERIES_ORDER:
        vals = valid[valid['series'] == s]['download_mbps'].dropna()
        if len(vals) == 0:
            continue
        rows.append([
            SERIES_DISPLAY[s],
            f'{vals.mean():.1f}',
            f'{vals.median():.1f}',
            f'{vals.std():.1f}',
            f'{vals.min():.1f}',
            f'{vals.max():.1f}',
            str(len(vals)),
        ])

    col_labels = ['Platform / Tool', 'Mean', 'Median', 'Std Dev', 'Min', 'Max', 'n']
    col_widths  = [0.30, 0.10, 0.10, 0.12, 0.10, 0.10, 0.06]

    ax.axis('off')
    table = ax.table(
        cellText=rows,
        colLabels=col_labels,
        colWidths=col_widths,
        loc='center',
        cellLoc='center',
    )
    table.auto_set_font_size(False)
    table.set_fontsize(13)
    table.scale(1, 3.0)

    # Header row styling
    for j in range(len(col_labels)):
        cell = table[0, j]
        cell.set_facecolor('#1C2833')
        cell.set_text_props(fontweight='bold', fontsize=13, color='white')

    # Data row styling
    for i, series in enumerate(SERIES_ORDER, start=1):
        if i > len(rows):
            break
        bg = '#F5F8FA' if i % 2 == 0 else '#FFFFFF'
        for j in range(len(col_labels)):
            cell = table[i, j]
            cell.set_facecolor(bg)
            cell.set_text_props(fontsize=13)
        # Platform name cell: tinted with series color
        table[i, 0].set_facecolor(SERIES_COLORS[series] + '28')
        table[i, 0].set_text_props(fontweight='bold', fontsize=13)

    ax.set_title(
        'Download Speed Summary Statistics (Mbps)  —  All Successful Measurements',
        fontsize=13, fontweight='semibold', loc='left', pad=10,
        color='#1C2833',
    )


def _mean_bar(ax, df, metric, xlabel, title, note=''):
    """Horizontal bar chart: mean ± 1 SD per series."""
    valid = df[df[metric].notna()]
    means, stds, ns = [], [], []
    for s in SERIES_ORDER:
        vals = valid[valid['series'] == s][metric].dropna()
        means.append(vals.mean() if len(vals) > 0 else np.nan)
        stds.append(vals.std()   if len(vals) > 1 else 0)
        ns.append(len(vals))

    y = np.arange(len(SERIES_ORDER))
    ax.barh(
        y, means,
        xerr=stds, capsize=4,
        color=[SERIES_COLORS[s] for s in SERIES_ORDER],
        alpha=0.82, height=0.55,
        error_kw=dict(elinewidth=1.2, ecolor='#444444', capthick=1.2),
        zorder=2,
    )

    max_sd = max(stds) if stds else 0
    for i, (m, _) in enumerate(zip(means, ns)):
        if not np.isnan(m):
            ax.text(m + max_sd * 0.05, i,
                    f'{m:.0f}', va='center', ha='left',
                    fontsize=9.5, fontweight='bold')

    ax.set_facecolor('#FAFAFA')
    ax.set_yticks(y)
    ax.set_yticklabels([SERIES_DISPLAY[s] for s in SERIES_ORDER], fontsize=9)
    ax.set_xlabel(xlabel, fontsize=10)
    ax.set_title(title + (f'\n{note}' if note else ''),
                 fontsize=10, fontweight='semibold', loc='left', pad=4)
    ax.xaxis.grid(True, linestyle='--', alpha=0.45, color='#BBBBBB')
    ax.set_axisbelow(True)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.invert_yaxis()


def make_figure() -> plt.Figure:
    df = load_all_data(success_only=True)

    fig = plt.figure(figsize=(16, 11))
    fig.patch.set_facecolor('#FAFAFA')

    fig.suptitle(
        'Broadband Benchmark — Platform Statistics Summary',
        fontsize=14, fontweight='bold', y=0.99,
    )

    # -----------------------------------------------------------------------
    # Top section: stats table (full width)
    # [left, bottom, width, height] all in figure-fraction units
    # -----------------------------------------------------------------------
    ax_table = fig.add_axes([0.03, 0.50, 0.94, 0.44])
    ax_table.set_facecolor('#FAFAFA')
    _stats_table(ax_table, df)

    # -----------------------------------------------------------------------
    # Bottom section: 3 mean bar charts side-by-side
    # -----------------------------------------------------------------------
    # Shared y-tick labels only on the leftmost panel
    ax_dl  = fig.add_axes([0.04, 0.07, 0.27, 0.37])
    ax_ul  = fig.add_axes([0.37, 0.07, 0.27, 0.37])
    ax_lat = fig.add_axes([0.70, 0.07, 0.27, 0.37])

    for ax in [ax_dl, ax_ul, ax_lat]:
        ax.set_facecolor('#FAFAFA')

    _mean_bar(ax_dl,  df, 'download_mbps', 'Speed (Mbps)',
              'Mean Download Speed', 'Error bars = ±1 SD')
    _mean_bar(ax_ul,  df, 'upload_mbps',   'Speed (Mbps)',
              'Mean Upload Speed',   'M-Lab: 9 upload values missing')
    _mean_bar(ax_lat, df, 'latency_ms',    'Latency (ms)',
              'Mean Latency',        'Lower is better')

    # Hide y-tick labels on centre and right panels (series names already on left)
    ax_ul.set_yticklabels([])
    ax_lat.set_yticklabels([])

    # Light separator line between table and bar section
    line = matplotlib.lines.Line2D(
        [0.03, 0.97], [0.485, 0.485],
        transform=fig.transFigure,
        color='#DDDDDD', linewidth=1.0, linestyle='-',
    )
    fig.add_artist(line)

    return fig


if __name__ == '__main__':
    import matplotlib.lines
    fig = make_figure()
    fig.savefig(OUTPUT_PATH, dpi=150, bbox_inches='tight')
    print(f'Saved: {OUTPUT_PATH}')
    plt.close(fig)
