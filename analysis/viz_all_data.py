"""
Chart 01 – Complete Dataset Overview
=====================================
Every individual successful measurement plotted against its collection
timestamp.  No aggregation — each marker is one speed test run.

Three stacked panels: download speed · upload speed · latency.
Background shading indicates the active network context (ISP / physical
location) inferred from server and ISP metadata (see data_loader.py).

Includes all 88 usable measurements:
  • 85 rows from data/all_runs.csv  (Mar 13 – Apr 12, 2026)
  •  3 standalone JSON files         (Feb 26, 2026)

Output
------
results/01_all_data_overview.png
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.patches as mpatches
import pandas as pd
import numpy as np

from data_loader import (
    load_all_data, get_context_date_ranges,
    SERIES_ORDER, SERIES_COLORS, SERIES_MARKERS, SERIES_DISPLAY,
    CONTEXT_COLORS, RESULTS_DIR,
)

OUTPUT_PATH = RESULTS_DIR / '01_all_data_overview.png'


def _add_context_bands(ax, ctx_ranges):
    """Draw faint background rectangles for each network-context period."""
    for start, end, ctx in ctx_ranges:
        color = CONTEXT_COLORS.get(ctx, '#F5F5F5')
        ax.axvspan(
            start - pd.Timedelta(hours=12),
            end   + pd.Timedelta(hours=12),
            alpha=0.40, color=color, zorder=0, linewidth=0,
        )


def make_figure() -> plt.Figure:
    df = load_all_data(success_only=True)
    ctx_ranges = get_context_date_ranges()

    fig, axes = plt.subplots(3, 1, figsize=(16, 13), sharex=True)
    fig.patch.set_facecolor('#FAFAFA')

    fig.suptitle(
        'Broadband Benchmark — All Collected Measurements (Feb 26 – Apr 12, 2026)',
        fontsize=14, fontweight='bold', y=0.995,
    )
    fig.text(
        0.5, 0.975,
        'Every successful run shown individually — no aggregation  |  '
        'n = 88 measurements across 3 platforms',
        ha='center', fontsize=10, color='#555555',
    )

    metrics = [
        ('download_mbps', 'Download Speed (Mbps)', 'Download Speed'),
        ('upload_mbps',   'Upload Speed (Mbps)',   'Upload Speed'),
        ('latency_ms',    'Latency (ms)',           'Latency (Round-trip)'),
    ]

    for ax, (col, ylabel, title) in zip(axes, metrics):
        ax.set_facecolor('#FAFAFA')
        _add_context_bands(ax, ctx_ranges)

        for series in SERIES_ORDER:
            sub = df[(df['series'] == series) & df[col].notna()]
            if sub.empty:
                continue
            ax.scatter(
                sub['timestamp'], sub[col],
                color=SERIES_COLORS[series],
                marker=SERIES_MARKERS[series],
                s=55, alpha=0.88, zorder=3,
                label=SERIES_DISPLAY[series],
            )

        ax.set_ylabel(ylabel, fontsize=11)
        ax.set_title(title, fontsize=11, fontweight='semibold', loc='left', pad=4)
        ax.yaxis.grid(True, linestyle='--', alpha=0.45, color='#BBBBBB')
        ax.xaxis.grid(False)
        ax.set_axisbelow(True)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

    # --- Series legend (bottom panel) ---
    handles_s, labels_s = axes[0].get_legend_handles_labels()
    axes[2].legend(
        handles_s, labels_s,
        title='Platform / Tool', title_fontsize=9,
        fontsize=9, loc='lower right', framealpha=0.92,
        edgecolor='#CCCCCC',
    )

    # --- Network-context legend (top panel) ---
    ctx_patches = [
        mpatches.Patch(
            facecolor=CONTEXT_COLORS[c], edgecolor='#AAAAAA',
            alpha=0.70, label=c,
        )
        for c in CONTEXT_COLORS
    ]
    axes[0].legend(
        handles=ctx_patches,
        title='Network Context', title_fontsize=9,
        fontsize=8.5, loc='upper left', framealpha=0.92,
        edgecolor='#CCCCCC',
    )

    # --- Annotate the Feb 26 → Mar 13 data gap ---
    axes[0].annotate(
        '← 15-day gap\n   (no data collected)',
        xy=(pd.Timestamp('2026-03-05'), axes[0].get_ylim()[1] * 0.05),
        xytext=(pd.Timestamp('2026-03-05'), axes[0].get_ylim()[1] * 0.35),
        fontsize=8.5, color='#888888', ha='center',
        arrowprops=dict(arrowstyle='->', color='#AAAAAA', lw=1),
    )

    # --- X-axis formatting (shared, bottom panel drives labels) ---
    axes[2].xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=0))   # Mondays
    axes[2].xaxis.set_minor_locator(mdates.DayLocator())
    axes[2].xaxis.set_major_formatter(mdates.DateFormatter('%b %-d'))
    fig.autofmt_xdate(rotation=30, ha='right')
    axes[2].set_xlabel('Date', fontsize=11)

    fig.tight_layout(rect=[0, 0, 1, 0.965], h_pad=0.5)
    return fig


if __name__ == '__main__':
    fig = make_figure()
    fig.savefig(OUTPUT_PATH, dpi=150, bbox_inches='tight')
    print(f'Saved: {OUTPUT_PATH}')
    plt.close(fig)
