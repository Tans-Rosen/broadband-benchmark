"""
generate_all.py — Master script: render all charts and assemble a PDF report.

Usage
-----
    python analysis/generate_all.py          # from project root
    python generate_all.py                   # from analysis/ directory

Outputs (all under results/)
-----------------------------
    01_all_data_overview.png
    02_time_series.png
    03_distributions.png
    04_summary_stats.png
    05_discrepancy_analysis.png
    broadband_analysis.pdf   ← all five charts in one multi-page PDF
"""

import sys
import time
from pathlib import Path

# Make data_loader and viz_* importable whether we're run from project root
# or from the analysis/ directory.
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

from data_loader import RESULTS_DIR

# Import each visualization module
import viz_all_data
import viz_time_series
import viz_distributions
import viz_summary_stats
import viz_discrepancy

# ---------------------------------------------------------------------------
# Chart catalogue
# ---------------------------------------------------------------------------
CHARTS = [
    (viz_all_data,      '01_all_data_overview.png',    'Chart 01 — All Data Overview'),
    (viz_time_series,   '02_time_series.png',           'Chart 02 — Time Series'),
    (viz_distributions, '03_distributions.png',         'Chart 03 — Distributions'),
    (viz_summary_stats, '04_summary_stats.png',         'Chart 04 — Summary Statistics'),
    (viz_discrepancy,   '05_discrepancy_analysis.png',  'Chart 05 — Discrepancy Analysis'),
]

PDF_PATH = RESULTS_DIR / 'broadband_analysis.pdf'


def _title_page(pdf):
    """Insert a simple title page as the first page of the PDF."""
    fig, ax = plt.subplots(figsize=(11, 8.5))
    fig.patch.set_facecolor('#F0F4F8')
    ax.axis('off')

    ax.text(0.5, 0.78,
            'Broadband Benchmark Study',
            ha='center', va='center', fontsize=28, fontweight='bold',
            color='#1A3A5C', transform=ax.transAxes)

    ax.text(0.5, 0.65,
            'Cross-Platform Internet Speed Measurement Analysis',
            ha='center', va='center', fontsize=16, color='#2C5F8A',
            transform=ax.transAxes)

    ax.text(0.5, 0.52,
            'Data collected February 26 – April 12, 2026\n'
            'Platforms: Ookla (speedtest-cli & speedtest binary), M-Lab NDT7, Netflix Fast.com\n'
            'Location: Home (Miami / NYC), Columbia University, Verizon Fios',
            ha='center', va='center', fontsize=12, color='#444444',
            transform=ax.transAxes, linespacing=1.8)

    ax.text(0.5, 0.36,
            'Charts in this PDF\n'
            '  01  All Collected Measurements (88 individual data points)\n'
            '  02  Platform Performance Over Time (daily medians)\n'
            '  03  Performance Distributions (box plots)\n'
            '  04  Summary Statistics and Run Reliability\n'
            '  05  Platform Discrepancy Analysis',
            ha='center', va='center', fontsize=11, color='#333333',
            transform=ax.transAxes, linespacing=1.9,
            fontfamily='monospace')

    ax.text(0.5, 0.12,
            'See analysis/VISUALIZATION_NOTES.md for methodology and interpretation notes.',
            ha='center', va='center', fontsize=9.5, color='#888888',
            transform=ax.transAxes, style='italic')

    pdf.savefig(fig, bbox_inches='tight')
    plt.close(fig)


def main():
    t_start = time.time()
    print('\n=== Broadband Benchmark — Generating All Charts ===\n')

    figures = []
    for module, png_name, label in CHARTS:
        t0 = time.time()
        print(f'  Rendering {label}…', end='', flush=True)
        fig = module.make_figure()
        # Save individual PNG
        png_path = RESULTS_DIR / png_name
        fig.savefig(png_path, dpi=150, bbox_inches='tight')
        figures.append(fig)
        print(f'  ✓  {png_path.name}  ({time.time() - t0:.1f}s)')

    # Assemble PDF
    print(f'\n  Assembling PDF…', end='', flush=True)
    with PdfPages(PDF_PATH) as pdf:
        _title_page(pdf)
        for fig in figures:
            pdf.savefig(fig, bbox_inches='tight')

        # PDF metadata
        meta = pdf.infodict()
        meta['Title']   = 'Broadband Benchmark Study — Data Analysis'
        meta['Author']  = 'Broadband Benchmark Project'
        meta['Subject'] = 'Cross-platform internet speed measurement comparison'

    for fig in figures:
        plt.close(fig)

    print(f'  ✓  {PDF_PATH.name}')
    print(f'\nAll outputs saved to:  {RESULTS_DIR}')
    print(f'Total time: {time.time() - t_start:.1f}s\n')


if __name__ == '__main__':
    main()
