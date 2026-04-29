# Chart 01 — All Collected Measurements

**File:** `results/01_all_data_overview.png`
**Script:** `analysis/viz_all_data.py`

---

## What It Shows

Every individual successful measurement plotted as a scatter point against its collection timestamp. No aggregation — each dot is exactly one speed test run. Three stacked panels cover the three core metrics:

| Panel | Metric |
|---|---|
| Top | Download speed (Mbps) |
| Middle | Upload speed (Mbps) |
| Bottom | Latency / round-trip time (ms) |

The measurement count shown in the subtitle is computed dynamically from the loaded dataset. Data spans **March 13 – April 13, 2026**.

Early standalone tests from February 26 (too few for meaningful comparison) and the single Columbia University day (April 6) are excluded from all charts.

---

## How to Read It

Background shading identifies the active network context inferred from ISP and server metadata in each day's test results:

| Colour | Network Context | Dates |
|---|---|---|
| Pale yellow | Home – Miami (Comcast) | Mar 13–22 and Apr 1–5 |
| Pale blue | Home – NYC (Spectrum) | Mar 23–31, Apr 7, Apr 10–13 |
| Pale purple | Verizon Fios | Apr 8–9 |

Each platform/tool series uses a consistent colour and marker shape across every chart in this project:

| Marker | Series |
|---|---|
| Orange circle | Ookla (speedtest-cli 2.1.3, legacy Python CLI) |
| Dark red square | Ookla (speedtest binary 1.2.0, official binary) |
| Blue triangle | M-Lab (NDT7) |
| Red diamond | Netflix Fast.com |

Dense clusters of points on a single date (notably March 13 and March 23) reflect days where multiple back-to-back test runs were executed manually before the automated daily schedule was fully established.

---

## Key Observations

- The **Miami/Comcast period** (Mar 13–22) shows lower and more variable download readings across all platforms compared to the NYC/Spectrum period.

- The **Mar 23 batch** shows some of the highest individual readings in the entire dataset — Netflix reached 950–1200 Mbps on that day, coinciding with the switch to a faster Spectrum NYC connection and the switch from the Python speedtest-cli to the official Ookla binary.

- **Netflix Fast.com** consistently produces the highest download speed readings. Its points cluster near the top of the download panel throughout the study.

- **M-Lab latency** readings (bottom panel) are systematically lower than Ookla's, and Ookla's latency shows substantially more spread, suggesting server selection and test methodology affect this metric significantly.

- **Upload speeds** (middle panel) are relatively consistent across platforms and network contexts, mostly clustering in the 30–45 Mbps range, with a notable jump during the Verizon Fios period (Apr 8–9).
