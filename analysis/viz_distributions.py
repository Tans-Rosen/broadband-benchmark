"""
Chart 03 – Performance Distributions by Platform
=================================================
Box plots showing the spread and central tendency of each metric per
platform/tool series, with individual data points overlaid as a strip.

Layout (2 rows × 2 columns)
----------------------------
Row 1, col 1  Download speed  — all data, all network contexts combined
Row 1, col 2  Download speed  — grouped by network context (mean ± 1 SD bars)
Row 2, col 1  Upload speed    — all data combined
Row 2, col 2  Latency         — all data combined

The box spans the interquartile range (Q1–Q3); the orange line is the median;
whiskers extend to 1.5 × IQR; individual points beyond whiskers are shown
as fliers.  Each data point is also jittered over the box for visibility.

Output
------
results/03_distributions.png
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import pandas as pd
import numpy as np

from data_loader import (
    load_all_data,
    SERIES_ORDER, SERIES_COLORS, SERIES_MARKERS, SERIES_DISPLAY,
    CONTEXT_COLORS, RESULTS_DIR,
)

OUTPUT_PATH = RESULTS_DIR / '03_distributions.png'

rng = np.random.default_rng(42)

CONTEXT_ORDER = [
    'Home – Miami (Comcast)',
    'Home – NYC (Spectrum)',
    'Columbia University',
    'Verizon Fios',
]


def _boxplot_series(ax, df, metric, ylabel, title, note=''):
    """
    Draw side-by-side box plots (one per series) with overlaid jitter strip.
    """
    valid = df[df[metric].notna()]
    positions = range(1, len(SERIES_ORDER) + 1)
    data_by_series = [
        valid[valid['series'] == s][metric].values
        for s in SERIES_ORDER
    ]

    bp = ax.boxplot(
        data_by_series,
        positions=list(positions),
        widths=0.45,
        patch_artist=True,
        showfliers=True,
        medianprops=dict(color='black', linewidth=1.8),
        whiskerprops=dict(linewidth=1.2),
        capprops=dict(linewidth=1.2),
        flierprops=dict(marker='x', markersize=5, alpha=0.5),
        zorder=2,
    )

    for patch, series in zip(bp['boxes'], SERIES_ORDER):
        patch.set_facecolor(SERIES_COLORS[series])
        patch.set_alpha(0.45)
        patch.set_linewidth(1.2)

    # Overlay jittered strip
    for pos, series, data in zip(positions, SERIES_ORDER, data_by_series):
        if len(data) == 0:
            continue
        jitter = rng.uniform(-0.18, 0.18, size=len(data))
        ax.scatter(
            pos + jitter, data,
            color=SERIES_COLORS[series],
            marker=SERIES_MARKERS[series],
            s=28, alpha=0.75, zorder=3,
        )

    ax.set_xticks(list(positions))
    ax.set_xticklabels(
        [SERIES_DISPLAY[s] for s in SERIES_ORDER],
        fontsize=8.5, rotation=15, ha='right',
    )
    ax.set_ylabel(ylabel, fontsize=10)
    ax.set_title(title + (f'\n{note}' if note else ''), fontsize=10,
                 fontweight='semibold', loc='left', pad=4)
    ax.yaxis.grid(True, linestyle='--', alpha=0.45, color='#BBBBBB')
    ax.set_axisbelow(True)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    # Sample size annotations below each box
    for pos, data in zip(positions, data_by_series):
        ax.text(pos, ax.get_ylim()[0] - (ax.get_ylim()[1] - ax.get_ylim()[0]) * 0.06,
                f'n={len(data)}', ha='center', fontsize=7.5, color='#666666')


def _download_by_context(ax, df):
    """
    Grouped bar chart: mean download speed per series, faceted by network context.
    Error bars show ±1 standard deviation.
    """
    valid = df[df['download_mbps'].notna() & df['network_context'].notna()]

    # Only include contexts with enough data
    ctx_counts = valid.groupby('network_context')['download_mbps'].count()
    active_contexts = [c for c in CONTEXT_ORDER if ctx_counts.get(c, 0) >= 2]

    n_ctx    = len(active_contexts)
    n_series = len(SERIES_ORDER)
    width    = 0.18
    x        = np.arange(n_ctx)

    for i, series in enumerate(SERIES_ORDER):
        sub = valid[valid['series'] == series]
        means  = []
        errors = []
        for ctx in active_contexts:
            vals = sub[sub['network_context'] == ctx]['download_mbps'].dropna()
            means.append(vals.mean() if len(vals) > 0 else np.nan)
            errors.append(vals.std() if len(vals) > 1 else 0)

        offset = (i - (n_series - 1) / 2) * width
        ax.bar(
            x + offset, means, width,
            yerr=errors, capsize=3,
            color=SERIES_COLORS[series],
            alpha=0.80, label=SERIES_DISPLAY[series],
            error_kw=dict(elinewidth=1.0, ecolor='#555555'),
            zorder=2,
        )

    ax.set_xticks(x)
    ax.set_xticklabels(
        [c.replace(' (', '\n(') for c in active_contexts],
        fontsize=8.5,
    )
    ax.set_ylabel('Download Speed (Mbps)', fontsize=10)
    ax.set_title('Download Speed by Network Context\nMean ± 1 SD per platform',
                 fontsize=10, fontweight='semibold', loc='left', pad=4)
    ax.yaxis.grid(True, linestyle='--', alpha=0.45, color='#BBBBBB')
    ax.set_axisbelow(True)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    ax.legend(
        title='Platform / Tool', title_fontsize=8,
        fontsize=8, loc='upper right', framealpha=0.92, edgecolor='#CCCCCC',
    )


def make_figure() -> plt.Figure:
    df = load_all_data(success_only=True)

    fig, axes = plt.subplots(2, 2, figsize=(15, 11))
    fig.patch.set_facecolor('#FAFAFA')
    for ax in axes.flat:
        ax.set_facecolor('#FAFAFA')

    fig.suptitle(
        'Broadband Benchmark — Performance Distributions by Platform',
        fontsize=14, fontweight='bold', y=0.995,
    )
    fig.text(
        0.5, 0.975,
        'Box: IQR (Q1–Q3)  ·  Line: median  ·  Whiskers: 1.5 × IQR  ·  '
        'Points jittered over boxes show individual measurements',
        ha='center', fontsize=9.5, color='#555555',
    )

    ax_dl_all, ax_dl_ctx, ax_ul, ax_lat = axes[0, 0], axes[0, 1], axes[1, 0], axes[1, 1]

    _boxplot_series(
        ax_dl_all, df, 'download_mbps', 'Speed (Mbps)',
        'Download Speed — All Contexts',
        note='All network environments combined',
    )
    _download_by_context(ax_dl_ctx, df)

    _boxplot_series(
        ax_ul, df, 'upload_mbps', 'Speed (Mbps)',
        'Upload Speed — All Contexts',
        note='M-Lab missing upload for 9 runs',
    )
    _boxplot_series(
        ax_lat, df, 'latency_ms', 'Latency (ms)',
        'Latency — All Contexts',
        note='Lower is better',
    )

    fig.tight_layout(rect=[0, 0, 1, 0.965], h_pad=2.5, w_pad=2.0)
    return fig


if __name__ == '__main__':
    fig = make_figure()
    fig.savefig(OUTPUT_PATH, dpi=150, bbox_inches='tight')
    print(f'Saved: {OUTPUT_PATH}')
    plt.close(fig)
