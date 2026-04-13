"""
Shared data loading, cleaning, and style constants for broadband benchmark analysis.

Key public functions
--------------------
load_all_data(success_only)   – Full dataset (CSV + 3 standalone Feb 26 JSONs)
get_daily_medians(df)         – Per-(date, series) medians for time-series charts
get_context_date_ranges()     – Ordered list of (start, end, context) bands for shading

Key public constants
--------------------
SERIES_ORDER, SERIES_COLORS, SERIES_MARKERS, SERIES_DISPLAY
CONTEXT_COLORS
RESULTS_DIR
"""

import json
import pandas as pd
import numpy as np
from pathlib import Path

DATA_DIR    = Path(__file__).parent.parent / 'data'
RESULTS_DIR = Path(__file__).parent.parent / 'results'
RESULTS_DIR.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# Network-context lookup
# ---------------------------------------------------------------------------
# The ISP field is only populated for Ookla rows.  For each calendar date,
# the context is determined from:
#   1. The ISP field in that day's Ookla row(s), when available.
#   2. The server-location field in M-Lab / Netflix rows (secondary signal).
#   3. Inference from adjacent confirmed dates when all platforms failed.
#
# Three distinct physical network environments appear in the data:
#   • Home – Miami (Comcast)  Mar 13-22 and Apr 1-5
#   • Home – NYC (Spectrum)   Feb 26, Mar 23-31, Apr 7, Apr 10-13
#   • Columbia University     Apr 6
#   • Verizon Fios            Apr 8-9

DATE_TO_CONTEXT: dict[str, str] = {
    # Feb 26 early-test JSON files (standalone; not in CSV)
    '2026-02-26': 'Home – NYC (Spectrum)',    # ISP=Spectrum; server=New York (MIRHosting)

    # March 13-22: Comcast Cable, Miami servers
    '2026-03-13': 'Home – Miami (Comcast)',   # ISP=Comcast Cable; servers: Miami ServerPronto, KamaTera
    '2026-03-14': 'Home – Miami (Comcast)',   # ISP=Comcast Cable; server: Miami Angola Cables
    '2026-03-15': 'Home – Miami (Comcast)',   # ISP=Comcast Cable; server: Miami KamaTera
    '2026-03-16': 'Home – Miami (Comcast)',   # Ookla 403 error; inferred from surrounding days
    '2026-03-17': 'Home – Miami (Comcast)',   # ISP=Comcast Cable; server: Miami Opticaltel
    '2026-03-18': 'Home – Miami (Comcast)',   # Ookla failed; M-Lab used mia02 server
    '2026-03-19': 'Home – Miami (Comcast)',   # All platforms failed (internet outage); inferred
    '2026-03-20': 'Home – Miami (Comcast)',   # Ookla failed; inferred (M-Lab lga routing unreliable)
    '2026-03-21': 'Home – Miami (Comcast)',   # All failed; inferred
    '2026-03-22': 'Home – Miami (Comcast)',   # All failed; inferred

    # March 23 onward: Spectrum, New York servers
    '2026-03-23': 'Home – NYC (Spectrum)',    # ISP=Spectrum; servers: Spectrum NYC, Albany, WebNX NY
    '2026-03-24': 'Home – NYC (Spectrum)',    # ISP=Spectrum; server: Spectrum New York, NY
    '2026-03-25': 'Home – NYC (Spectrum)',    # All failed (outage); inferred from surrounding days
    '2026-03-26': 'Home – NYC (Spectrum)',    # ISP=Spectrum; server: Spectrum New York, NY
    '2026-03-27': 'Home – NYC (Spectrum)',    # ISP=Spectrum; server: Spectrum New York, NY
    '2026-03-28': 'Home – NYC (Spectrum)',    # Ookla failed; Netflix reported "New York, US"
    '2026-03-29': 'Home – NYC (Spectrum)',    # All failed; inferred
    '2026-03-30': 'Home – NYC (Spectrum)',    # ISP=Spectrum; server: Spectrum New York, NY
    '2026-03-31': 'Home – NYC (Spectrum)',    # All failed; inferred

    # April 1-5: back to Comcast Cable, Miami/Florida servers
    '2026-04-01': 'Home – Miami (Comcast)',   # ISP=Comcast Cable; server: ReliableSite Miami, FL
    '2026-04-02': 'Home – Miami (Comcast)',   # Ookla failed; Netflix reported "Miami, US"
    '2026-04-03': 'Home – Miami (Comcast)',   # ISP=Comcast Cable; server: Hotwire Fision Boca Raton, FL
    '2026-04-04': 'Home – Miami (Comcast)',   # ISP=Comcast Cable; server: Comcast Miami, FL
    '2026-04-05': 'Home – Miami (Comcast)',   # All failed; inferred from surrounding days

    # April 6-13: varied locations
    '2026-04-06': 'Columbia University',      # ISP=Columbia University; server: Elcrodigital NYC
    '2026-04-07': 'Home – NYC (Spectrum)',    # ISP=Spectrum; server: Elcrodigital New York City, NY
    '2026-04-08': 'Verizon Fios',            # ISP=Verizon Fios; server: Contabo Orangeburg, NY
    '2026-04-09': 'Verizon Fios',            # ISP=Verizon Fios; server: Optimum Online Hicksville, NY
    '2026-04-10': 'Home – NYC (Spectrum)',    # ISP=Spectrum; server: Spectrum New York, NY
    '2026-04-11': 'Home – NYC (Spectrum)',    # Ookla failed; M-Lab used lga08 server
    '2026-04-12': 'Home – NYC (Spectrum)',    # ISP=Spectrum; server: OceanHost New York, NY
    '2026-04-13': 'Home – NYC (Spectrum)',    # All failed; inferred
}

# ---------------------------------------------------------------------------
# Shared visual style constants
# ---------------------------------------------------------------------------

# Canonical ordering for all charts
SERIES_ORDER: list[str] = [
    'ookla (speedtest-cli)',
    'ookla (speedtest)',
    'mlab',
    'netflix_fast',
]

# Human-readable labels
SERIES_DISPLAY: dict[str, str] = {
    'ookla (speedtest-cli)': 'Ookla (speedtest-cli)',
    'ookla (speedtest)':     'Ookla (speedtest)',
    'mlab':                  'M-Lab (NDT7)',
    'netflix_fast':          'Netflix Fast.com',
}

# One colour per series — consistent across every chart
SERIES_COLORS: dict[str, str] = {
    'ookla (speedtest-cli)': '#E67E22',  # warm orange   (legacy Python CLI)
    'ookla (speedtest)':     '#922B21',  # dark red       (official binary)
    'mlab':                  '#1A5276',  # steel blue
    'netflix_fast':          '#E50914',  # Netflix red
}

SERIES_MARKERS: dict[str, str] = {
    'ookla (speedtest-cli)': 'o',
    'ookla (speedtest)':     's',
    'mlab':                  '^',
    'netflix_fast':          'D',
}

# Background shading for network-context bands
CONTEXT_COLORS: dict[str, str] = {
    'Home – Miami (Comcast)': '#FFF9C4',  # pale yellow
    'Home – NYC (Spectrum)':  '#E3F2FD',  # pale blue
    'Columbia University':    '#E8F5E9',  # pale green
    'Verizon Fios':           '#F3E5F5',  # pale purple
}

# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def _load_feb26_jsons() -> pd.DataFrame:
    """Load the 3 standalone JSON test files from Feb 26, 2026."""
    filenames = [
        'ookla_2026-02-26T222122Z.json',
        'mlab_2026-02-26T222158Z.json',
        'netflix_fast_2026-02-26T225000Z.json',
    ]
    rows = []
    for fname in filenames:
        with open(DATA_DIR / fname) as fh:
            d = json.load(fh)

        server = d.get('server') or {}
        if isinstance(server, dict):
            locs = server.get('locations')
            server_name = ', '.join(locs) if locs else server.get('name')
        else:
            server_name = None

        rows.append({
            'timestamp':       pd.to_datetime(d['timestamp']),
            'date':            pd.Timestamp('2026-02-26'),
            'location':        'home',
            'platform':        d['platform'],
            'download_mbps':   d.get('download_mbps'),
            'upload_mbps':     d.get('upload_mbps'),
            'latency_ms':      d.get('latency_ms'),
            'buffer_bloat_ms': d.get('buffer_bloat_ms'),
            'server_name':     server_name,
            'isp':             d.get('client_isp'),
            'tool':            d.get('tool'),
            'tool_version':    d.get('tool_version'),
            'run_success':     True,
            'error_msg':       None,
        })
    return pd.DataFrame(rows)


def _build_series(platform: str, tool) -> str:
    """Return the series key.  Ookla is split by tool version."""
    if platform == 'ookla' and isinstance(tool, str):
        return f'ookla ({tool})'
    return platform


def _add_derived_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    date_strs = df['date'].dt.strftime('%Y-%m-%d')
    df['network_context'] = date_strs.map(DATE_TO_CONTEXT)
    df['series'] = df.apply(lambda r: _build_series(r['platform'], r['tool']), axis=1)
    return df


def load_all_data(success_only: bool = False) -> pd.DataFrame:
    """
    Return the complete dataset: all CSV rows plus the 3 Feb 26 JSON files.

    Added columns
    -------------
    network_context  Derived location label (ISP + date evidence; see DATE_TO_CONTEXT).
    series           Platform + tool label.  Ookla is split by tool version:
                       'ookla (speedtest-cli)'  — Python CLI v2.1.3
                       'ookla (speedtest)'      — Official binary v1.2.0

    Parameters
    ----------
    success_only : bool
        When True, returns only rows where run_success is True and
        download_mbps is non-null (i.e. valid measured values only).
    """
    csv_df = pd.read_csv(DATA_DIR / 'all_runs.csv')
    csv_df['timestamp'] = pd.to_datetime(csv_df['timestamp'], format='mixed', utc=True)
    csv_df['date']      = pd.to_datetime(csv_df['date'])

    feb26_df = _load_feb26_jsons()
    df = pd.concat([feb26_df, csv_df], ignore_index=True)
    df = _add_derived_columns(df)
    df = df.sort_values('timestamp').reset_index(drop=True)

    if success_only:
        mask = (df['run_success'] == True) & df['download_mbps'].notna()
        df = df[mask].copy()

    return df


# ---------------------------------------------------------------------------
# Aggregation helpers
# ---------------------------------------------------------------------------

def get_daily_medians(df: pd.DataFrame) -> pd.DataFrame:
    """
    Collapse to one row per (date, series) using the median of each metric.

    Why: March 23 contained ~7 rapid back-to-back runs per platform during
    an exploratory setup session.  Taking the daily median ensures that dense
    test sessions don't distort trend charts or summary statistics.

    Input should be the full load_all_data() frame (or success_only=True).
    """
    valid = df[(df['run_success'] == True) & df['download_mbps'].notna()].copy()

    grouped = (
        valid
        .groupby(['date', 'series', 'network_context', 'platform', 'tool'],
                 dropna=False)
        .agg(
            download_mbps   = ('download_mbps',   'median'),
            upload_mbps     = ('upload_mbps',     'median'),
            latency_ms      = ('latency_ms',      'median'),
            buffer_bloat_ms = ('buffer_bloat_ms', 'median'),
            n_runs          = ('download_mbps',   'count'),
        )
        .reset_index()
    )
    return grouped.sort_values(['date', 'series']).reset_index(drop=True)


def get_context_date_ranges() -> list[tuple]:
    """
    Return a list of (start_date, end_date, context_label) Timestamps.

    Consecutive calendar dates with the same context are merged into one band.
    A gap of two or more days between entries breaks the band even when context
    would otherwise be the same (e.g. the 15-day gap between Feb 26 and Mar 13).
    """
    all_dates = sorted(DATE_TO_CONTEXT.keys())
    if not all_dates:
        return []

    ranges: list[tuple] = []
    start = all_dates[0]
    ctx   = DATE_TO_CONTEXT[start]

    for i in range(1, len(all_dates)):
        d_prev  = pd.Timestamp(all_dates[i - 1])
        d_curr  = pd.Timestamp(all_dates[i])
        c_curr  = DATE_TO_CONTEXT[all_dates[i]]
        consecutive = (d_curr - d_prev).days == 1

        if c_curr != ctx or not consecutive:
            ranges.append((pd.Timestamp(start), d_prev, ctx))
            start = all_dates[i]
            ctx   = c_curr

    ranges.append((pd.Timestamp(start), pd.Timestamp(all_dates[-1]), ctx))
    return ranges
