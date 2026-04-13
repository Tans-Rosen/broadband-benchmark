"""
Chart 05 – Platform Discrepancy Analysis
=========================================
This chart is the core of the research question: why do different platforms
report different speeds on the same network under the same conditions?

Panel layout (2 rows × 2 columns)
-----------------------------------
Top-left   Head-to-head: on days where all three platforms (Ookla, M-Lab,
           Netflix) each produced at least one valid measurement, plot the
           daily-median download speed for all three connected by a vertical
           line.  The spread of the three dots shows the within-day
           cross-platform discrepancy.

Top-right  Absolute discrepancy over time: for each of those matched days,
           plot (max – min) across platforms as a bar chart.  A large bar
           means the platforms disagreed by a wide margin that day.

Bottom-left  Ookla tool-version comparison: side-by-side box plots comparing
           download speed, upload speed, and latency between speedtest-cli
           (Python, v2.1.3) and the official speedtest binary (v1.2.0).
           These ran on overlapping dates (March 23) so the comparison
           shows whether the tool change itself affects results.

Bottom-right  Netflix buffer-bloat over time: Netflix Fast.com uniquely
           reports "buffer bloat" (additional latency under load) in ms.
           This metric is unavailable from Ookla and M-Lab and may partly
           explain Netflix's higher latency readings.

Output
------
results/05_discrepancy_analysis.png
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
    load_all_data, get_daily_medians,
    SERIES_ORDER, SERIES_COLORS, SERIES_MARKERS, SERIES_DISPLAY,
    CONTEXT_COLORS, RESULTS_DIR,
)

OUTPUT_PATH = RESULTS_DIR / '05_discrepancy_analysis.png'

rng = np.random.default_rng(42)


def _head_to_head(ax, medians):
    """
    Dot-and-line plot: one column per matched day, one dot per platform,
    connected vertically to show within-day spread.
    """
    # Identify days where Ookla (any tool), M-Lab, and Netflix all have a value
    present = medians[medians['download_mbps'].notna()].copy()
    present['base_platform'] = present['platform']

    by_date = present.groupby('date')['base_platform'].apply(set)
    triple_dates = sorted([
        d for d, platforms in by_date.items()
        if {'ookla', 'mlab', 'netflix_fast'}.issubset(platforms)
    ])

    if not triple_dates:
        ax.text(0.5, 0.5, 'No matched triple-platform days found',
                ha='center', va='center', transform=ax.transAxes)
        return

    x_pos = range(len(triple_dates))
    x_labels = [pd.Timestamp(d).strftime('%b %-d') for d in triple_dates]

    # Collect median per platform per day (merge both Ookla series)
    for xi, date in enumerate(triple_dates):
        day = present[present['date'] == date]

        # Ookla: use the median across both tool versions
        ookla_vals = day[day['platform'] == 'ookla']['download_mbps']
        mlab_vals  = day[day['platform'] == 'mlab']['download_mbps']
        nflx_vals  = day[day['platform'] == 'netflix_fast']['download_mbps']

        pts = {
            'Ookla':  ookla_vals.median(),
            'M-Lab':  mlab_vals.median(),
            'Netflix': nflx_vals.median(),
        }

        ys = [v for v in pts.values() if not np.isnan(v)]
        if len(ys) > 1:
            ax.plot([xi, xi], [min(ys), max(ys)],
                    color='#BBBBBB', linewidth=1.2, zorder=1)

        plot_cfg = [
            ('Ookla',  '#D35400', 'o'),
            ('M-Lab',  '#1A5276', '^'),
            ('Netflix','#E50914', 'D'),
        ]
        for label, color, marker in plot_cfg:
            val = pts.get(label, np.nan)
            if not np.isnan(val):
                ax.scatter(xi, val, color=color, marker=marker,
                           s=55, zorder=3, alpha=0.92)

    ax.set_xticks(list(x_pos))
    ax.set_xticklabels(x_labels, rotation=40, ha='right', fontsize=7.5)
    ax.set_ylabel('Download Speed (Mbps)', fontsize=10)
    ax.set_title(
        'Head-to-Head: All Three Platforms on the Same Day\n'
        'Daily median per platform; vertical line shows within-day range',
        fontsize=10, fontweight='semibold', loc='left', pad=4,
    )
    ax.yaxis.grid(True, linestyle='--', alpha=0.45, color='#BBBBBB')
    ax.set_axisbelow(True)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    # Legend
    legend_elements = [
        mpatches.Patch(facecolor='#D35400', label='Ookla (any tool)'),
        mpatches.Patch(facecolor='#1A5276', label='M-Lab (NDT7)'),
        mpatches.Patch(facecolor='#E50914', label='Netflix Fast.com'),
    ]
    ax.legend(handles=legend_elements, fontsize=8, loc='upper right',
              framealpha=0.92, edgecolor='#CCCCCC')


def _discrepancy_bars(ax, medians):
    """Bar chart: (max – min) download speed across platforms per matched day."""
    present = medians[medians['download_mbps'].notna()].copy()
    by_date = present.groupby('date')['platform'].apply(set)
    triple_dates = sorted([
        d for d, pf in by_date.items()
        if {'ookla', 'mlab', 'netflix_fast'}.issubset(pf)
    ])

    dates   = []
    ranges  = []
    contexts = []

    for date in triple_dates:
        day     = present[present['date'] == date]
        ookla_m = day[day['platform'] == 'ookla']['download_mbps'].median()
        mlab_m  = day[day['platform'] == 'mlab']['download_mbps'].median()
        nflx_m  = day[day['platform'] == 'netflix_fast']['download_mbps'].median()
        vals    = [v for v in [ookla_m, mlab_m, nflx_m] if not np.isnan(v)]
        if len(vals) >= 2:
            dates.append(date)
            ranges.append(max(vals) - min(vals))
            ctx = day['network_context'].iloc[0]
            contexts.append(ctx)

    x_pos = range(len(dates))
    bar_colors = [CONTEXT_COLORS.get(c, '#AAAAAA') for c in contexts]

    bars = ax.bar(x_pos, ranges, color=bar_colors, edgecolor='#888888',
                  linewidth=0.7, zorder=2, alpha=0.90)

    # Mean line
    if ranges:
        ax.axhline(np.mean(ranges), color='#555555', linestyle='--',
                   linewidth=1.2, label=f'Mean discrepancy: {np.mean(ranges):.0f} Mbps')

    ax.set_xticks(list(x_pos))
    ax.set_xticklabels(
        [pd.Timestamp(d).strftime('%b %-d') for d in dates],
        rotation=40, ha='right', fontsize=7.5,
    )
    ax.set_ylabel('Max – Min Download (Mbps)', fontsize=10)
    ax.set_title(
        'Cross-Platform Download Discrepancy Per Day\n'
        'Bar height = range between highest and lowest platform reading',
        fontsize=10, fontweight='semibold', loc='left', pad=4,
    )
    ax.yaxis.grid(True, linestyle='--', alpha=0.45, color='#BBBBBB')
    ax.set_axisbelow(True)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.legend(fontsize=8, framealpha=0.92)

    # Colour legend for contexts
    ctx_patches = [
        mpatches.Patch(facecolor=CONTEXT_COLORS[c], edgecolor='#888888',
                       alpha=0.80, label=c)
        for c in CONTEXT_COLORS
        if c in contexts
    ]
    if ctx_patches:
        ax.legend(handles=ctx_patches + [ax.get_legend_handles_labels()[0][-1]
                                          if ax.get_legend() else mpatches.Patch(alpha=0)],
                  labels=[p.get_label() for p in ctx_patches] +
                         [f'Mean: {np.mean(ranges):.0f} Mbps'],
                  fontsize=7.5, loc='upper right', framealpha=0.92)


def _ookla_tool_comparison(ax, df):
    """
    Box plots comparing speedtest-cli vs speedtest binary across three metrics.
    Only uses the raw (non-aggregated) data so we can see the within-series spread.
    """
    valid = df[df['download_mbps'].notna()]

    cli    = valid[valid['series'] == 'ookla (speedtest-cli)']
    binary = valid[valid['series'] == 'ookla (speedtest)']

    metrics = ['download_mbps', 'upload_mbps', 'latency_ms']
    labels  = ['Download\n(Mbps)', 'Upload\n(Mbps)', 'Latency\n(ms)']
    n_met   = len(metrics)

    positions_cli    = [1, 4, 7]
    positions_binary = [2, 5, 8]

    for pos_c, pos_b, met in zip(positions_cli, positions_binary, metrics):
        for pos, series, vals in [
            (pos_c, 'ookla (speedtest-cli)', cli[met].dropna()),
            (pos_b, 'ookla (speedtest)',      binary[met].dropna()),
        ]:
            if len(vals) == 0:
                continue
            bp = ax.boxplot(
                [vals], positions=[pos], widths=0.6,
                patch_artist=True,
                medianprops=dict(color='black', linewidth=1.8),
                whiskerprops=dict(linewidth=1.1),
                capprops=dict(linewidth=1.1),
                flierprops=dict(marker='x', markersize=5, alpha=0.5),
                zorder=2,
            )
            bp['boxes'][0].set_facecolor(SERIES_COLORS[series])
            bp['boxes'][0].set_alpha(0.50)
            bp['boxes'][0].set_linewidth(1.2)

            # Jitter strip
            jitter = rng.uniform(-0.22, 0.22, size=len(vals))
            ax.scatter(pos + jitter, vals.values,
                       color=SERIES_COLORS[series], s=22, alpha=0.70, zorder=3)

    # Metric group labels
    for group_x, label in zip([1.5, 4.5, 7.5], labels):
        ax.text(group_x, ax.get_ylim()[0] - (ax.get_ylim()[1] - ax.get_ylim()[0]) * 0.12,
                label, ha='center', fontsize=8.5, color='#333333')

    ax.set_xticks([])
    ax.set_ylabel('Value', fontsize=10)
    ax.set_title(
        'Ookla Tool Version Comparison\n'
        'speedtest-cli (legacy Python, n≤7) vs speedtest binary (official, n≤18)',
        fontsize=10, fontweight='semibold', loc='left', pad=4,
    )
    ax.yaxis.grid(True, linestyle='--', alpha=0.45, color='#BBBBBB')
    ax.set_axisbelow(True)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    # Dividers between metric groups
    for x in [3.0, 6.0]:
        ax.axvline(x, color='#DDDDDD', linewidth=1.0, linestyle='-')

    # Legend
    legend_elems = [
        mpatches.Patch(facecolor=SERIES_COLORS['ookla (speedtest-cli)'],
                       alpha=0.55, label=SERIES_DISPLAY['ookla (speedtest-cli)']),
        mpatches.Patch(facecolor=SERIES_COLORS['ookla (speedtest)'],
                       alpha=0.55, label=SERIES_DISPLAY['ookla (speedtest)']),
    ]
    ax.legend(handles=legend_elems, fontsize=8.5, loc='upper right',
              framealpha=0.92, edgecolor='#CCCCCC')

    # Bottom metric labels (after ylim is set)
    ax.set_xlim(0, 9)


def _buffer_bloat(ax, df):
    """
    Scatter plot of Netflix Fast.com buffer-bloat readings over time.
    Buffer bloat = additional latency measured while the download is in progress.
    Only Netflix reports this metric; it quantifies the impact of the test itself
    on measured latency, which may explain Netflix's systematically higher latency
    readings compared to M-Lab.
    """
    bb = df[
        (df['platform'] == 'netflix_fast') &
        df['buffer_bloat_ms'].notna()
    ].sort_values('timestamp')

    if bb.empty:
        ax.text(0.5, 0.5, 'No buffer bloat data', ha='center', va='center',
                transform=ax.transAxes)
        return

    ax.scatter(
        bb['timestamp'], bb['buffer_bloat_ms'],
        color=SERIES_COLORS['netflix_fast'], marker='D',
        s=55, alpha=0.85, zorder=3, label='Buffer bloat (Netflix only)',
    )
    ax.axhline(bb['buffer_bloat_ms'].mean(), color='#E50914', linestyle='--',
               linewidth=1.3, alpha=0.7,
               label=f'Mean: {bb["buffer_bloat_ms"].mean():.0f} ms')

    ax.set_ylabel('Buffer Bloat (ms)', fontsize=10)
    ax.set_title(
        'Netflix Fast.com — Buffer Bloat Over Time\n'
        'Additional latency under load (reported by Netflix only; n=28)',
        fontsize=10, fontweight='semibold', loc='left', pad=4,
    )
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=0))
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %-d'))
    plt.setp(ax.xaxis.get_majorticklabels(), rotation=30, ha='right', fontsize=8)
    ax.yaxis.grid(True, linestyle='--', alpha=0.45, color='#BBBBBB')
    ax.set_axisbelow(True)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.legend(fontsize=8.5, loc='upper right', framealpha=0.92)


def make_figure() -> plt.Figure:
    df_all  = load_all_data(success_only=True)
    medians = get_daily_medians(df_all)

    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.patch.set_facecolor('#FAFAFA')
    for ax in axes.flat:
        ax.set_facecolor('#FAFAFA')

    fig.suptitle(
        'Broadband Benchmark — Platform Discrepancy Analysis',
        fontsize=14, fontweight='bold', y=0.995,
    )
    fig.text(
        0.5, 0.975,
        'Investigating technical and methodological sources of inter-platform variation',
        ha='center', fontsize=10, color='#555555',
    )

    _head_to_head(axes[0, 0], medians)
    _discrepancy_bars(axes[0, 1], medians)
    _ookla_tool_comparison(axes[1, 0], df_all)
    _buffer_bloat(axes[1, 1], df_all)

    fig.tight_layout(rect=[0, 0, 1, 0.965], h_pad=2.5, w_pad=2.5)
    return fig


if __name__ == '__main__':
    fig = make_figure()
    fig.savefig(OUTPUT_PATH, dpi=150, bbox_inches='tight')
    print(f'Saved: {OUTPUT_PATH}')
    plt.close(fig)
