# Chart 04 — Summary Statistics and Run Reliability

**File:** `results/04_summary_stats.png`
**Script:** `analysis/viz_summary_stats.py`

---

## What It Shows

A two-row panel providing a statistical summary of the entire dataset and an honest accounting of how reliable each platform's data collection was.

**Top row — Mean metric per series with ±1 SD error bars:**

| Panel | Metric |
|---|---|
| Left | Mean download speed (Mbps) |
| Centre | Mean upload speed (Mbps) |
| Right | Mean latency (ms) |

**Bottom row:**

| Panel | Content |
|---|---|
| Left | Test run reliability: % of all attempted runs that returned a valid measurement, with failure count labelled |
| Right | Download speed statistics table: mean, median, standard deviation, minimum, maximum, and sample size per series |

Statistics are computed from all individual successful measurements — no daily-median aggregation — so that the numbers reflect the actual sample the researcher collected.

---

## How to Read It

The **horizontal bar charts** in the top row place each series on the y-axis and the metric value on the x-axis. The error bars (±1 SD) show spread: a long bar indicates the platform's readings were highly variable; a short bar indicates consistency. The numeric value is annotated at the tip of each bar.

The **success-rate chart** (bottom-left) groups both Ookla tool versions together under "Ookla (all tools)" since reliability is a property of the platform, not the specific CLI version. A 100% reference line is shown; no platform reaches it. The failure count next to each bar shows how many attempted runs produced no usable measurement.

The **statistics table** (bottom-right) provides the full numeric summary for download speed only, as it is the primary metric of interest. All four series are listed with colour-tinted platform name cells matching the chart colour scheme.

---

## Key Observations

- **Netflix Fast.com** has the highest mean download speed but also the widest standard deviation, indicating high run-to-run variability.

- **M-Lab's mean download** is substantially lower than Netflix's — typically around 40% lower — despite testing on the same physical connection on the same day in many cases. This discrepancy is the central finding of the study.

- Both Ookla series fall between M-Lab and Netflix for mean download. The **official speedtest binary** produces higher and tighter results than the legacy speedtest-cli.

- **Upload speed means** are similar across all platforms (approximately 34–40 Mbps for most of the study period), suggesting upload methodology diverges less than download methodology.

- **M-Lab reports the lowest mean latency**, followed by Netflix, then Ookla. Ookla's latency standard deviation is the largest of any platform, driven by its variable server selection.

- **Ookla had the lowest success rate** across the study (~50% across all tools), primarily due to HTTP 403 rate-limiting errors and several multi-day internet outage periods. Netflix and M-Lab were more reliable but also had meaningful failure rates due to the same outage periods.
