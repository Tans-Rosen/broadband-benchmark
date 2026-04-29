"""
Chart 00 – Motivation: Same Day, Same Network, Three Very Different Results
===========================================================================
A bar chart showing March 27, 2026, where all three platforms measured the
same Spectrum NYC connection within ~30 seconds of each other but reported
dramatically different download speeds.

Used in the presentation introduction to motivate the research question.

Output
------
results/00_motivation.png
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from data_loader import (
    load_all_data,
    SERIES_COLORS,
    RESULTS_DIR,
)

OUTPUT_PATH = RESULTS_DIR / '00_motivation.png'

EXAMPLE_DATE = '2026-03-27'

# For March 27 Ookla used the official speedtest binary (switch was Mar 23)
PLATFORM_CFG = [
    ('ookla',        'ookla (speedtest)',  'Ookla\n(speedtest)'),
    ('mlab',         'mlab',              'M-Lab\n(NDT7)'),
    ('netflix_fast', 'netflix_fast',      'Netflix\n(Fast.com)'),
]


def make_figure() -> plt.Figure:
    df = load_all_data(success_only=True)
    day = df[df['date'].dt.strftime('%Y-%m-%d') == EXAMPLE_DATE].copy()

    platforms   = [p for p, _, _ in PLATFORM_CFG]
    series_keys = [s for _, s, _ in PLATFORM_CFG]
    x_labels    = [l for _, _, l in PLATFORM_CFG]
    colors      = [SERIES_COLORS[s] for s in series_keys]

    values = []
    for p in platforms:
        vals = day[day['platform'] == p]['download_mbps'].dropna()
        values.append(float(vals.median()) if len(vals) > 0 else np.nan)

    fig, ax = plt.subplots(figsize=(9, 6.5))
    fig.patch.set_facecolor('#FAFAFA')
    ax.set_facecolor('#FAFAFA')

    x = np.arange(len(platforms))
    bars = ax.bar(
        x, values, width=0.52,
        color=colors, alpha=0.88,
        edgecolor='white', linewidth=2,
        zorder=2,
    )

    # Value labels above each bar
    for v, b, color in zip(values, bars, colors):
        if not np.isnan(v):
            ax.text(
                b.get_x() + b.get_width() / 2,
                v + 11,
                f'{v:.0f} Mbps',
                ha='center', va='bottom',
                fontsize=18, fontweight='bold',
                color=color,
            )

    # Double-headed arrow showing the spread
    valid = [v for v in values if not np.isnan(v)]
    max_v, min_v = max(valid), min(valid)
    spread = max_v - min_v
    arrow_x = 2.42   # just right of the last bar
    mid_y   = (max_v + min_v) / 2

    ax.annotate(
        '',
        xy=(arrow_x, max_v), xytext=(arrow_x, min_v),
        arrowprops=dict(arrowstyle='<->', color='#555555', lw=2.0),
    )
    ax.text(
        arrow_x + 0.09, mid_y,
        f'{spread:.0f} Mbps\ngap',
        va='center', fontsize=12.5, color='#444444',
        fontweight='bold',
    )

    ax.set_xticks(x)
    ax.set_xticklabels(x_labels, fontsize=15, fontweight='semibold')
    ax.set_ylabel('Download Speed (Mbps)', fontsize=12)
    ax.set_ylim(0, max_v * 1.30)
    ax.set_xlim(-0.55, 2.9)
    ax.yaxis.grid(True, linestyle='--', alpha=0.4, color='#CCCCCC')
    ax.set_axisbelow(True)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.tick_params(axis='x', bottom=False)

    ax.set_title(
        'March 27, 2026  —  Same Spectrum NYC Connection, ~30-Second Window',
        fontsize=13, fontweight='bold', pad=14,
    )
    fig.text(
        0.5, 0.012,
        'All three platforms tested the same physical connection within seconds of each other.',
        ha='center', fontsize=10, color='#666666', style='italic',
    )

    fig.tight_layout(rect=[0, 0.04, 1, 1])
    return fig


if __name__ == '__main__':
    fig = make_figure()
    fig.savefig(OUTPUT_PATH, dpi=150, bbox_inches='tight')
    print(f'Saved: {OUTPUT_PATH}')
    plt.close(fig)
