"""
Chart 04 – Summary Statistics and Run Reliability
===================================================
Two rows of panels:

Top row — Mean metric per platform/series with ±1 SD error bars:
  Col 1  Download speed (Mbps)
  Col 2  Upload speed (Mbps)
  Col 3  Latency (ms)

Bottom row:
  Col 1–2  Success rate by platform (% of all attempted runs that produced
            a valid measurement); colour-coded bars with failure count.
  Col 3    Formatted summary-statistics table (mean / median / std / min / max
            / n) for download speed per series.

Statistics use all successful measurements (no daily-median aggregation) so
that the computed values reflect the actual sample the researcher collected.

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
import pandas as pd
import numpy as np

from data_loader import (
    load_all_data,
    SERIES_ORDER, SERIES_COLORS, SERIES_DISPLAY,
    RESULTS_DIR,
)

OUTPUT_PATH = RESULTS_DIR / '04_summary_stats.png'


def _mean_bar(ax, df, metric, ylabel, title, note=''):
    """Horizontal grouped bar chart: mean ± 1 SD per series."""
    valid = df[df[metric].notna()]

    means   = []
    stds    = []
    ns      = []
    for s in SERIES_ORDER:
        vals = valid[valid['series'] == s][metric].dropna()
        means.append(vals.mean()  if len(vals) > 0 else np.nan)
        stds.append(vals.std()    if len(vals) > 1 else 0)
        ns.append(len(vals))

    y = np.arange(len(SERIES_ORDER))
    bars = ax.barh(
        y, means,
        xerr=stds, capsize=4,
        color=[SERIES_COLORS[s] for s in SERIES_ORDER],
        alpha=0.82, height=0.55,
        error_kw=dict(elinewidth=1.2, ecolor='#444444', capthick=1.2),
        zorder=2,
    )

    # Value label on each bar
    for i, (m, n) in enumerate(zip(means, ns)):
        if not np.isnan(m):
            ax.text(m + max(stds) * 0.05, i,
                    f'{m:.0f}', va='center', ha='left', fontsize=9, fontweight='bold')

    ax.set_yticks(y)
    ax.set_yticklabels([SERIES_DISPLAY[s] for s in SERIES_ORDER], fontsize=9)
    ax.set_xlabel(ylabel, fontsize=10)
    ax.set_title(title + (f'\n{note}' if note else ''), fontsize=10,
                 fontweight='semibold', loc='left', pad=4)
    ax.xaxis.grid(True, linestyle='--', alpha=0.45, color='#BBBBBB')
    ax.set_axisbelow(True)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.invert_yaxis()


def _success_rate(ax, df_all):
    """Horizontal bar chart showing success % per platform."""
    # Use platform (not series) to aggregate success rates
    platform_map = {
        'ookla':          'Ookla (all tools)',
        'mlab':           'M-Lab (NDT7)',
        'netflix_fast':   'Netflix Fast.com',
    }
    platforms = ['ookla', 'mlab', 'netflix_fast']
    colors    = ['#D35400', '#1A5276', '#E50914']   # merged Ookla colour

    total   = df_all.groupby('platform')['run_success'].count()
    success = df_all.groupby('platform')['run_success'].sum()

    pct   = []
    labs  = []
    cols  = []
    fail_counts = []
    for p, c in zip(platforms, colors):
        t = total.get(p, 0)
        s = int(success.get(p, 0))
        pct.append(s / t * 100 if t > 0 else 0)
        labs.append(platform_map[p])
        cols.append(c)
        fail_counts.append(t - s)

    y = np.arange(len(platforms))
    bars = ax.barh(y, pct, color=cols, alpha=0.82, height=0.5, zorder=2)

    for i, (p, f) in enumerate(zip(pct, fail_counts)):
        ax.text(p + 0.8, i, f'{p:.0f}%  ({f} failed)', va='center', fontsize=9)

    ax.set_xlim(0, 115)
    ax.set_yticks(y)
    ax.set_yticklabels(labs, fontsize=9)
    ax.set_xlabel('Success Rate (%)', fontsize=10)
    ax.set_title('Test Run Reliability\nProportion of runs with valid data',
                 fontsize=10, fontweight='semibold', loc='left', pad=4)
    ax.axvline(100, color='#AAAAAA', linewidth=0.8, linestyle='--')
    ax.xaxis.grid(True, linestyle='--', alpha=0.45, color='#BBBBBB')
    ax.set_axisbelow(True)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.invert_yaxis()


def _stats_table(ax, df):
    """Render a formatted summary-statistics table for download speed."""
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

    col_labels = ['Platform', 'Mean', 'Median', 'Std Dev', 'Min', 'Max', 'n']
    col_widths = [0.28, 0.10, 0.10, 0.12, 0.10, 0.10, 0.06]

    ax.axis('off')
    table = ax.table(
        cellText=rows,
        colLabels=col_labels,
        colWidths=col_widths,
        loc='center',
        cellLoc='center',
    )
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1, 1.6)

    # Style header row
    for j in range(len(col_labels)):
        table[0, j].set_facecolor('#D6EAF8')
        table[0, j].set_text_props(fontweight='bold', fontsize=9)

    # Style data rows with alternating background and series colour accent
    for i, series in enumerate(SERIES_ORDER, start=1):
        if i > len(rows):
            break
        bg = '#F8F9FA' if i % 2 == 0 else '#FFFFFF'
        for j in range(len(col_labels)):
            table[i, j].set_facecolor(bg)
        # Colour-tint the platform name cell
        table[i, 0].set_facecolor(SERIES_COLORS[series] + '22')

    ax.set_title(
        'Download Speed Summary Statistics (Mbps)\nAll successful measurements',
        fontsize=10, fontweight='semibold', loc='left', pad=4,
    )


def make_figure() -> plt.Figure:
    df_all     = load_all_data()                   # includes failed rows
    df_success = load_all_data(success_only=True)  # only valid measurements

    fig = plt.figure(figsize=(16, 10))
    fig.patch.set_facecolor('#FAFAFA')

    # Top row: 3 equal columns
    gs_top = fig.add_gridspec(1, 3, left=0.05, right=0.97, top=0.90, bottom=0.52,
                               wspace=0.32)
    ax_dl  = fig.add_subplot(gs_top[0])
    ax_ul  = fig.add_subplot(gs_top[1])
    ax_lat = fig.add_subplot(gs_top[2])

    # Bottom row: 2/5 width for success rate, 3/5 for table
    gs_bot = fig.add_gridspec(1, 5, left=0.05, right=0.97, top=0.47, bottom=0.05,
                               wspace=0.05)
    ax_succ  = fig.add_subplot(gs_bot[0:2])
    ax_table = fig.add_subplot(gs_bot[2:5])

    for ax in [ax_dl, ax_ul, ax_lat, ax_succ, ax_table]:
        ax.set_facecolor('#FAFAFA')

    fig.suptitle(
        'Broadband Benchmark — Summary Statistics and Run Reliability',
        fontsize=14, fontweight='bold', y=0.97,
    )

    _mean_bar(ax_dl,  df_success, 'download_mbps', 'Speed (Mbps)',
              'Mean Download Speed', 'Error bars = ±1 SD')
    _mean_bar(ax_ul,  df_success, 'upload_mbps',   'Speed (Mbps)',
              'Mean Upload Speed',   'M-Lab missing 9 upload values')
    _mean_bar(ax_lat, df_success, 'latency_ms',    'Latency (ms)',
              'Mean Latency',        'Lower is better')
    _success_rate(ax_succ, df_all)
    _stats_table(ax_table, df_success)

    return fig


if __name__ == '__main__':
    fig = make_figure()
    fig.savefig(OUTPUT_PATH, dpi=150, bbox_inches='tight')
    print(f'Saved: {OUTPUT_PATH}')
    plt.close(fig)
