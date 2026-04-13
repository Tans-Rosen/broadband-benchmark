# Broadband Benchmark Project

## Project Overview

Investigating why major internet speed test platforms report different results on the same network under identical conditions. The goal is to determine whether discrepancies stem from true network variation or artifacts of each platform's methodology (server selection, threading, routing, etc.).

## Platforms Being Tested

- Ookla (Speedtest.net)
- M-Lab (Measurement Lab)
- Netflix Fast.com

### Platforms Considered and Dropped

| Platform | Reason dropped |
|---|---|
| **FCC Measuring Broadband America** | Program ended August 2023. Required enrolled Whitebox hardware; no CLI or public API exists. New data collection is impossible. M-Lab NDT is the closest methodological equivalent (the FCC built its infrastructure on M-Lab). |
| **Google Speed Test** | No official API or CLI. Headless browser automation is blocked by Google's bot detection (CAPTCHA). Non-headless automation is fragile and risks IP rate-limiting mid-collection, making results unreliable for a rigorous study. |

## Metrics Collected

- Download speed (Mbps)
- Upload speed (Mbps)
- Latency (ms)

## Test Locations

1. Home apartment
2. Columbia campus Wi-Fi
3. Coffee shop

## Test Schedule

- Frequency: Once daily per location
- Duration: March 27 – April 13 (data collection complete; tests paused April 13)
- Tests run via automated scripts at consistent times
- **Status: PAUSED** — launchd agent unloaded April 13. To resume: `launchctl load ~/Library/LaunchAgents/com.broadband-benchmark.daily.plist`

## Analysis Plan

- Statistical comparison: mean, variance, range per platform
- Visualizations: box plots, time series, bar charts
- Hypothesis: discrepancies are methodological, not network-based

### [Milestone 4 — Data Analysis and Visualization — Complete]
- Analysis scripts and charts completed April 13, 2026
- See `analysis/VISUALIZATION_NOTES.md` for full methodology and interpretation
- Run `python analysis/generate_all.py` to regenerate all outputs

## Project Timeline

| Milestone | Description |
|-----------|-------------|
| 1 | Tool setup and environment configuration |
| 2 | Automated data collection scripts |
| 3 | Initial data collection run |
| 4 | Data analysis and visualization |
| 5 | Interpretation and write-up |
| 6 | Final submission (by April 30) |

## Known Risks & Mitigations

- **API rate limits** — Use documented CLI clients, space out requests
- **Platform behavior changes** — Pin versions, log tool metadata
- **CLI access restrictions** — Test access early, have fallback methods

---

## Design & Implementation Decisions

> This section is updated as the project evolves.

### [Initial Setup]
- Project uses automated scripts to run speed tests across 3 platforms (Ookla, M-Lab, Netflix Fast.com)
- FCC MBA and Google Speed Test dropped during Milestone 1 — see "Platforms Considered and Dropped" above
- Data stored locally and versioned; format TBD (likely CSV or JSON)
- Scripts to be run on a consistent schedule (cron job or similar)

### [Data Collection — Paused April 13, 2026]
- Data collection ran from March 27 – April 13 across home location
- Automated tests paused intentionally — sufficient data collected for analysis
- Infrastructure intact: scripts, plist, and all raw data untouched
- To resume: `launchctl load ~/Library/LaunchAgents/com.broadband-benchmark.daily.plist`

### [Milestone 1 — Tool Setup]
- Homebrew is broken on macOS 26.2 (version unrecognized); used direct binary installs
- Go 1.26.0 installed to `~/go-install/go/` (arm64); GOPATH set to `~/go-workspace/`
- **Ookla**: using `speedtest-cli` 2.1.3 (Python/pip) — command: `speedtest-cli`
- **M-Lab**: using `ndt7-client` v0.10.1 (Go binary) — binary at `~/go-workspace/bin/ndt7-client`
- Scripting language: **Python** (integrates with pandas/matplotlib for analysis)
- Data format: **JSON** (flexible, supports nested metadata: server info, timestamps, tool versions)

### [Milestone 4 — Analysis and Visualization]
- **Total usable measurements**: 88 (85 from `all_runs.csv` + 3 standalone Feb 26 JSON files)
- **Ookla tool version split**: `speedtest-cli` 2.1.3 (Mar 13–23, n=8) and official `speedtest` binary 1.2.0 (Mar 23–Apr 12, n=18) — treated as separate series throughout analysis because tool switch may affect results
- **Network contexts**: ISP metadata reveals 4 distinct physical environments despite all rows being labelled `location=home`:
  - Home – Miami (Comcast): Mar 13–22, Apr 1–5
  - Home – NYC (Spectrum): Feb 26, Mar 23–31, Apr 7, 10–13
  - Columbia University: Apr 6
  - Verizon Fios: Apr 8–9
- **Multi-run days** (Mar 13, Mar 23) aggregated to daily median in time-series chart
- **Dependencies**: Python 3, pandas ≥ 2.0, matplotlib ≥ 3.8, numpy

---

## File Structure

```
broadband-benchmark/
├── CLAUDE.md                          # This file — design decisions and project context
│
├── data/
│   ├── all_runs.csv                   # Consolidated log of all 141 test runs (Mar 13 – Apr 13)
│   ├── ookla_2026-02-26T222122Z.json  # Early standalone test (Feb 26)
│   ├── mlab_2026-02-26T222158Z.json   # Early standalone test (Feb 26)
│   ├── netflix_fast_2026-02-26T225000Z.json  # Early standalone test (Feb 26)
│   └── raw/
│       └── YYYY-MM-DD/                # Per-day JSON outputs from each platform
│
├── scripts/
│   ├── collect_ookla.py               # Ookla data collection
│   ├── collect_mlab.py                # M-Lab data collection
│   ├── collect_netflix.py             # Netflix Fast.com data collection
│   └── run_daily.py                   # Orchestrates all three collectors
│
├── analysis/
│   ├── data_loader.py                 # Shared data loading, cleaning, style constants
│   ├── viz_all_data.py                # Chart 01: all 88 individual measurements
│   ├── viz_time_series.py             # Chart 02: daily-median time series
│   ├── viz_distributions.py           # Chart 03: box plots by platform and context
│   ├── viz_summary_stats.py           # Chart 04: mean bars, success rate, stats table
│   ├── viz_discrepancy.py             # Chart 05: head-to-head, tool split, buffer bloat
│   ├── generate_all.py                # Master script: renders all PNGs + assembles PDF
│   └── VISUALIZATION_NOTES.md        # Chart-by-chart methodology and interpretation
│
└── results/
    ├── 01_all_data_overview.png       # All 88 measurements, individual scatter
    ├── 02_time_series.png             # Daily-median time series, all platforms
    ├── 03_distributions.png           # Box plots
    ├── 04_summary_stats.png           # Summary statistics and reliability
    ├── 05_discrepancy_analysis.png    # Platform discrepancy deep-dive
    └── broadband_analysis.pdf         # All five charts in one multi-page PDF
```
