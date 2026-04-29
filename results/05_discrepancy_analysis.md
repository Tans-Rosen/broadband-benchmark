# Chart 05 — Platform Discrepancy Analysis

**File:** `results/05_discrepancy_analysis.png`
**Script:** `analysis/viz_discrepancy.py`

---

## What It Shows

This is the primary chart for the core research question: *why do different speed test platforms report different values when run on the same network under the same conditions?*

**Layout: 2 rows × 2 columns**

| Position | Content |
|---|---|
| Top-left | Head-to-head comparison on matched triple-platform days |
| Top-right | Absolute cross-platform discrepancy over time |
| Bottom-left | Ookla tool version comparison (speedtest-cli vs speedtest binary) |
| Bottom-right | Netflix Fast.com buffer bloat over time |

---

## Panel Details

### Top-left — Head-to-Head

For every day where Ookla, M-Lab, and Netflix all produced at least one valid measurement, the three daily-median download speeds are plotted as dots in a single vertical column. A vertical line connects the three dots, and its length shows the within-day disagreement between platforms. Each date is one column on the x-axis. This is the most direct visualisation of how much the platforms diverge on identical days.

### Top-right — Absolute Discrepancy Over Time

For the same matched days as the head-to-head panel, each bar shows the absolute spread: **(highest platform reading) − (lowest platform reading)** in Mbps. A taller bar means the platforms disagreed by a wider margin on that day. Bars are colour-coded by network context (pale yellow = Miami/Comcast, pale blue = NYC/Spectrum, pale purple = Verizon Fios). A dashed horizontal line shows the mean discrepancy across all matched days.

### Bottom-left — Ookla Tool Version Comparison

Side-by-side box plots with jitter strips compare the two Ookla tools across three metrics: download speed, upload speed, and latency. The legacy Python `speedtest-cli` (v2.1.3) is shown in orange; the official `speedtest` binary (v1.2.0) is in dark red. Metric groups are separated by vertical dividers. Sample sizes are small (`speedtest-cli`: n ≤ 8; `speedtest` binary: n ≤ 18), so interpret differences as directional rather than statistically definitive.

### Bottom-right — Netflix Buffer Bloat

Netflix Fast.com uniquely reports "buffer bloat" — the additional latency observed while the download is in progress (measured in ms). This metric is not available from Ookla or M-Lab. Buffer bloat quantifies how much the test itself saturates the connection, which inflates the latency reading Netflix reports. A dashed line shows the mean buffer bloat across all Netflix runs.

---

## Key Observations

1. **Discrepancy is large and consistent.** On high-throughput days (NYC/Spectrum, Verizon Fios), the cross-platform spread is often in the hundreds of Mbps. Netflix typically reads the highest, M-Lab often reads in the middle, and Ookla varies depending on which server it selects.

2. **Server selection is a major driver of Ookla variability.** On days when Ookla connects to a distant or congested server (e.g., a Miami server during the Comcast period), its reported download can be far below what Netflix and M-Lab report on the same day. The official speedtest binary selects higher-throughput servers more aggressively than the Python CLI, which partly explains the gap between the two Ookla series.

3. **The Mar 23 tool switch is visible in the head-to-head panel.** The speedtest-cli reading on Mar 23 was substantially lower than the speedtest binary reading on the same day. After Mar 23, only the binary series appears, and Ookla's readings become more competitive with Netflix.

4. **Buffer bloat partially explains Netflix's higher latency.** The mean buffer bloat is approximately 40–50 ms, meaning the test itself adds that much latency to Netflix's measurement. M-Lab uses a more conservative single-stream TCP test that is less likely to fully saturate the link, resulting in its characteristically lower latency readings.

5. **Network context matters more than platform for absolute speeds.** On Miami/Comcast days (lower throughput), all platforms agree more closely because there is less bandwidth to "find." On NYC/Spectrum days (higher throughput), platforms diverge more because they use available bandwidth differently — Netflix's multi-stream, browser-based approach captures more of the available capacity than M-Lab's conservative NDT7 protocol.
