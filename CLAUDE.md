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
- Duration: 7 days (March 5 – April 30)
- Tests run via automated scripts at consistent times

## Analysis Plan

- Statistical comparison: mean, variance, range per platform
- Visualizations: box plots, time series, bar charts
- Hypothesis: discrepancies are methodological, not network-based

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

### [Milestone 1 — Tool Setup]
- Homebrew is broken on macOS 26.2 (version unrecognized); used direct binary installs
- Go 1.26.0 installed to `~/go-install/go/` (arm64); GOPATH set to `~/go-workspace/`
- **Ookla**: using `speedtest-cli` 2.1.3 (Python/pip) — command: `speedtest-cli`
- **M-Lab**: using `ndt7-client` v0.10.1 (Go binary) — binary at `~/go-workspace/bin/ndt7-client`
- Scripting language: **Python** (integrates with pandas/matplotlib for analysis)
- Data format: **JSON** (flexible, supports nested metadata: server info, timestamps, tool versions)

---

## File Structure

> To be filled in as the project is built out.

```
broadband-benchmark/
├── CLAUDE.md           # This file — design decisions and project context
├── data/               # Raw collected data
├── scripts/            # Automation scripts per platform
├── analysis/           # Analysis and visualization code
└── results/            # Final outputs and charts
```
