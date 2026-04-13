"""
Chart 02 – Platform Performance Over Time (Time Series)
========================================================
Daily-median download speed, upload speed, and latency for each platform
series, plotted as connected lines with data-point markers.

Why daily medians?
  On days with multiple runs (March 13 had 3 runs per platform; March 23 had
  up to 7 rapid back-to-back runs during an exploratory session) using the
  raw measurements would make those dates appear artificially prominent.
  The daily median collapses each day to a single representative value.

Background shading shows the active network context (ISP / physical location)
on each date.  Vertical dashed lines mark notable methodology changes:
  • March 23  — Ookla switches from speedtest-cli to the official binary
  • April 6   — Test run from Columbia University campus network

Output
------
results/02_time_series.png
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
    load_all_data, get_daily_medians, get_context_date_ranges,
    SERIES_ORDER, SERIES_COLORS, SERIES_MARKERS, SERIES_DISPLAY,
    CONTEXT_COLORS, RESULTS_DIR,
)

OUTPUT_PATH = RESULTS_DIR / '02_time_series.png'


def _add_context_bands(ax, ctx_ranges):
    for start, end, ctx in ctx_ranges:
        ax.axvspan(
            start - pd.Timedelta(hours=12),
            end   + pd.Timedelta(hours=12),
            alpha=0.35, color=CONTEXT_COLORS.get(ctx, '#F5F5F5'),
            zorder=0, linewidth=0,
        )


def _annotate_event(ax, date_str, label, y_frac=0.97, color='#555555'):
    """Draw a labelled vertical dashed line at a key date."""
    d = pd.Timestamp(date_str)
    ylim = ax.get_ylim()
    ypos = ylim[0] + (ylim[1] - ylim[0]) * y_frac
    ax.axvline(d, color=color, linestyle=':', linewidth=1.2, alpha=0.7, zorder=2)
    ax.text(
        d + pd.Timedelta(hours=14), ypos,
        label, fontsize=7.5, color=color, va='top', rotation=90,
    )


def make_figure() -> plt.Figure:
    df      = load_all_data()
    medians = get_daily_medians(df)
    ctx_ranges = get_context_date_ranges()

    fig, axes = plt.subplots(3, 1, figsize=(16, 13), sharex=True)
    fig.patch.set_facecolor('#FAFAFA')

    fig.suptitle(
        'Broadband Benchmark — Platform Performance Over Time',
        fontsize=14, fontweight='bold', y=0.995,
    )
    fig.text(
        0.5, 0.975,
        'Daily median per platform  ·  Multi-run days collapsed to one value  ·  '
        'Markers show days with data; gaps indicate failures or no test run',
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
            sub = medians[(medians['series'] == series) & medians[col].notna()].sort_values('date')
            if sub.empty:
                continue
            ax.plot(
                sub['date'], sub[col],
                color=SERIES_COLORS[series],
                linewidth=1.6, alpha=0.85, zorder=3,
            )
            ax.scatter(
                sub['date'], sub[col],
                color=SERIES_COLORS[series],
                marker=SERIES_MARKERS[series],
                s=45, zorder=4, alpha=0.95,
                label=SERIES_DISPLAY[series],
            )
            # Annotate multi-run days with a small count label
            multi = sub[sub['n_runs'] > 1]
            for _, row in multi.iterrows():
                ax.annotate(
                    f'n={int(row["n_runs"])}',
                    xy=(row['date'], row[col]),
                    xytext=(5, 6), textcoords='offset points',
                    fontsize=6.5, color=SERIES_COLORS[series], alpha=0.8,
                )

        ax.set_ylabel(ylabel, fontsize=11)
        ax.set_title(title, fontsize=11, fontweight='semibold', loc='left', pad=4)
        ax.yaxis.grid(True, linestyle='--', alpha=0.45, color='#BBBBBB')
        ax.xaxis.grid(False)
        ax.set_axisbelow(True)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

    # Annotate key methodology events (after axes are drawn so ylim is valid)
    for ax in axes:
        ax.autoscale(axis='y')  # force ylim to be set
    fig.canvas.draw()  # needed so get_ylim() returns real values

    for ax in axes:
        _annotate_event(ax, '2026-03-23', 'Ookla: speedtest-cli → speedtest binary', color='#7D3C98')
        _annotate_event(ax, '2026-04-06', 'Columbia campus network', color='#1E8449')
        _annotate_event(ax, '2026-04-08', 'Verizon Fios location', color='#884EA0')

    # --- Series legend (first panel) ---
    handles_s, labels_s = axes[0].get_legend_handles_labels()
    # deduplicate
    seen = {}
    for h, l in zip(handles_s, labels_s):
        if l not in seen:
            seen[l] = h
    axes[0].legend(
        seen.values(), seen.keys(),
        title='Platform / Tool', title_fontsize=9,
        fontsize=9, loc='upper left', framealpha=0.92,
        edgecolor='#CCCCCC',
    )

    # --- Network-context legend (second panel) ---
    ctx_patches = [
        mpatches.Patch(facecolor=CONTEXT_COLORS[c], edgecolor='#AAAAAA', alpha=0.70, label=c)
        for c in CONTEXT_COLORS
    ]
    axes[1].legend(
        handles=ctx_patches,
        title='Network Context', title_fontsize=9,
        fontsize=8.5, loc='upper left', framealpha=0.92,
        edgecolor='#CCCCCC',
    )

    # --- X-axis ---
    axes[2].xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=0))
    axes[2].xaxis.set_minor_locator(mdates.DayLocator())
    axes[2].xaxis.set_major_formatter(mdates.DateFormatter('%b %-d'))
    fig.autofmt_xdate(rotation=30, ha='right')
    axes[2].set_xlabel('Date', fontsize=11)

    fig.tight_layout(rect=[0, 0, 1, 0.965], h_pad=0.6)
    return fig


if __name__ == '__main__':
    fig = make_figure()
    fig.savefig(OUTPUT_PATH, dpi=150, bbox_inches='tight')
    print(f'Saved: {OUTPUT_PATH}')
    plt.close(fig)
