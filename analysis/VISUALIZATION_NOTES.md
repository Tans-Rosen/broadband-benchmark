# Broadband Benchmark — Visualization Notes

This document explains what each chart shows, how the data was prepared,
and what to look for when interpreting the results.  See also the inline
docstrings in each `viz_*.py` file for code-level detail.

---

## Data Overview

### Sources
| Source | Rows | Period |
|--------|------|--------|
| `data/all_runs.csv` | 141 total, 85 successful | Mar 13 – Apr 13, 2026 |
| `data/ookla_2026-02-26T222122Z.json` | 1 (successful) | Feb 26, 2026 |
| `data/mlab_2026-02-26T222158Z.json` | 1 (successful) | Feb 26, 2026 |
| `data/netflix_fast_2026-02-26T225000Z.json` | 1 (successful) | Feb 26, 2026 |
| **Total usable measurements** | **88** | **Feb 26 – Apr 12, 2026** |

The three standalone Feb 26 JSON files are early-test runs predating the
automated pipeline.  They are included in all charts that claim to show
"all data."

### Series Labels
Because Ookla was used with two different tools that may produce different
results, Ookla is split into two series throughout all charts:

| Series key | Tool | Version | Dates used | n |
|---|---|---|---|---|
| `ookla (speedtest-cli)` | Python CLI | 2.1.3 | Feb 26, Mar 13–23 | 8 |
| `ookla (speedtest)` | Official binary | 1.2.0 | Mar 23 – Apr 12 | 18 |
| `mlab` | ndt7-client | v0.10.1 | Feb 26 – Apr 12 | 33 |
| `netflix_fast` | fast-cli | 5.2.0 | Feb 26 – Apr 12 | 29 |

### Network Context
All rows in the CSV are labelled `location = home`, but ISP and
server-location metadata reveal four distinct physical network environments:

| Network Context | Period(s) | ISP | Evidence |
|---|---|---|---|
| **Home – Miami (Comcast)** | Mar 13–22, Apr 1–5 | Comcast Cable | Ookla ISP field; Miami server names |
| **Home – NYC (Spectrum)** | Feb 26, Mar 23–31, Apr 7, 10–13 | Spectrum | Ookla ISP field; NYC/Albany server names |
| **Columbia University** | Apr 6 | Columbia University | Ookla ISP field |
| **Verizon Fios** | Apr 8–9 | Verizon Fios | Ookla ISP field |

For dates where Ookla failed, context is inferred from:
1. M-Lab server city codes (`mia` = Miami; `lga` = LaGuardia / NYC)
2. Netflix Fast.com server location strings
3. Adjacent confirmed dates when all platforms failed

Background shading in Charts 01–02 uses these context labels.

### Failed Runs
56 of 141 attempted runs (40 %) produced no measurement.  Common failure modes:

| Error type | Typical dates | Platforms affected |
|---|---|---|
| HTTP 403 / rate-limit | Mar 16, 18, 20, 23 | Ookla |
| DNS resolution failure | Mar 19, 21–22, 25, 29, 31; Apr 5 | All three (internet outage) |
| Chrome/Puppeteer crash | Mar 16, 18, 20 | Netflix (fast-cli) |
| M-Lab server unreachable | Various | M-Lab |
| Empty response | Mar 28–29; Apr 2, 8, 11 | Ookla |

Success rates by platform: see **Chart 04**.

---

## Charts

---

### Chart 01 — All Collected Measurements
**File:** `results/01_all_data_overview.png`
**Script:** `analysis/viz_all_data.py`

**What it shows:**  
Every individual successful measurement plotted as a scatter point against
its collection timestamp.  No aggregation — each dot is one speed test run.
Three stacked panels cover download speed, upload speed, and latency.

**How to read it:**
- Background shading identifies the active network context (see legend, top panel).
- The ~15-day blank gap between Feb 26 and Mar 13 reflects a period of no data collection.
- Dense clusters (notably Mar 13 and Mar 23) show days with multiple back-to-back runs.

**Key observations:**
- The Feb 26 point (leftmost, NYC Spectrum context) sits mid-range for all platforms.
- The Miami/Comcast period (Mar 13–22) shows lower and more variable Ookla readings than the NYC period.
- The Mar 23 batch contains the highest individual readings in the dataset (Netflix: 950–1200 Mbps; M-Lab: 778 Mbps; Ookla: 942 Mbps) — these were during the Spectrum NYC period with a fast home connection.
- Netflix Fast.com consistently reports higher download speeds than M-Lab and often higher than Ookla.

---

### Chart 02 — Platform Performance Over Time
**File:** `results/02_time_series.png`
**Script:** `analysis/viz_time_series.py`

**What it shows:**  
Line charts of the **daily median** download speed, upload speed, and
latency for each platform series.  Days with no valid data appear as gaps.

**Why daily medians?**  
March 13 (3 runs per platform) and March 23 (up to 7 rapid back-to-back runs
per platform) are treated as a single data point per series per day.
Without this aggregation, those dates would appear artificially prominent
relative to the automated daily runs in the Apr 1–12 period.
Multi-run days are annotated with `n=` labels on each dot.

**Vertical annotations:**
- **Mar 23** — Ookla switches from `speedtest-cli` to the official `speedtest` binary.
  This appears as the first `ookla (speedtest)` dot on the time series.
- **Apr 6** — Tests from Columbia University campus network (different ISP entirely).
- **Apr 8** — Tests from a Verizon Fios connection.

**Key observations:**
- All three platforms track the same broad trends: the Mar 23 NYC-Spectrum period shows a
  clear step-up from the Miami-Comcast baseline; the Apr 1–5 Miami return shows a dip.
- Netflix Fast.com is consistently the highest or among the highest download readings.
- M-Lab latency is systematically lower than Ookla latency across all network contexts.
- M-Lab upload values are frequently missing (9 runs reported only download).

---

### Chart 03 — Performance Distributions by Platform
**File:** `results/03_distributions.png`
**Script:** `analysis/viz_distributions.py`

**What it shows:**  
Box plots (IQR, median, whiskers at 1.5×IQR) with individual measurements
jittered over each box.

**Panel breakdown:**

| Panel | Metric | Faceted by |
|---|---|---|
| Top-left | Download speed | All contexts combined |
| Top-right | Download speed | Network context (mean ± 1 SD grouped bars) |
| Bottom-left | Upload speed | All contexts combined |
| Bottom-right | Latency | All contexts combined |

**Key observations:**
- **Download (top-left):** Netflix Fast.com shows the widest spread and highest median;
  M-Lab shows the next-widest spread; both Ookla series cluster lower.
- **Download by context (top-right):** The NYC-Spectrum period produces consistently
  higher readings across all platforms.  The Columbia University and Verizon Fios
  samples are small (1–2 days) and should be interpreted cautiously.
- **Upload (bottom-left):** Upload speeds are highly similar across all four series,
  clustering in the 30–40 Mbps range for most measurements.  The Apr 8–9 Verizon Fios
  period is a notable exception (60–150 Mbps upload for Ookla and M-Lab).
- **Latency (bottom-right):** M-Lab consistently reports the lowest latency
  (~5–14 ms); Ookla the highest (~8–112 ms with larger variance).

---

### Chart 04 — Summary Statistics and Run Reliability
**File:** `results/04_summary_stats.png`
**Script:** `analysis/viz_summary_stats.py`

**What it shows:**  
Top row: horizontal bar charts of **mean ± 1 SD** for download speed,
upload speed, and latency per series.

Bottom row:
- **Success rate** bar chart — proportion of attempted runs that returned a
  usable measurement, broken down by platform (all Ookla tools combined).
- **Download speed statistics table** — mean, median, standard deviation,
  minimum, maximum, and sample size for each series.

**Key observations:**
- Netflix Fast.com has the highest mean download (536 Mbps) but also the
  widest standard deviation (382 Mbps), indicating high variability.
- M-Lab mean download (321 Mbps) is roughly 40 % lower than Netflix.
- Ookla (speedtest binary) mean download (394 Mbps) falls between the two.
- All platforms show similar mean upload speeds (~34–37 Mbps) except in
  the Verizon Fios period, which has elevated upload.
- M-Lab reports the lowest mean latency (9.8 ms) vs Netflix (15.3 ms)
  and Ookla (26.7 ms for the binary, but with high variance).
- Ookla had the lowest success rate (~50 %) primarily due to HTTP 403
  rate-limiting errors and internet-outage periods.  Netflix was the
  most reliable (~63 %), M-Lab second (~67 %).

---

### Chart 05 — Platform Discrepancy Analysis
**File:** `results/05_discrepancy_analysis.png`
**Script:** `analysis/viz_discrepancy.py`

**What it shows:**  
This is the primary chart for the research question: *why do platforms
report different values under the same conditions?*

**Panel breakdown:**

**Top-left — Head-to-head:**  
On each day where Ookla, M-Lab, and Netflix all produced at least one
valid measurement, the three daily-median values are plotted as dots in
a single column with a vertical bar connecting them.  The length of the
bar shows within-day cross-platform disagreement.

**Top-right — Absolute discrepancy over time:**  
For the same matched days, a bar chart shows (max − min) across the three
platforms.  Taller bars = larger disagreement.  Bars are colour-coded by
network context.  A dashed line shows the mean discrepancy.

**Bottom-left — Ookla tool version comparison:**  
Side-by-side box plots compare `speedtest-cli` (Python, v2.1.3; n ≤ 8) and
the official `speedtest` binary (v1.2.0; n ≤ 18) across three metrics:
download, upload, and latency.  Because the two tools overlapped on a single
day (March 23), this comparison is informative but the sample sizes are small.

**Bottom-right — Netflix buffer bloat:**  
Netflix Fast.com uniquely reports "buffer bloat" — the additional latency
observed while the download test is running (measured in milliseconds).
This metric is unavailable from Ookla and M-Lab.  Buffer bloat quantifies
how much the speed test itself degrades the connection, which may partly
explain why Netflix reports higher latency values than M-Lab despite
measuring on the same physical connection.

**Key observations:**

1. **Discrepancy is large and consistent.**  The mean cross-platform download
   spread is in the hundreds of Mbps on well-connected days.  Netflix
   typically reads the highest, M-Lab often reads in the middle, and Ookla
   can land anywhere depending on which server it selects.

2. **Server selection drives Ookla variability.**  On days when Ookla connects
   to a distant or congested server (e.g., Miami Angola Cables on Mar 14:
   51 Mbps vs Netflix's 190 Mbps), the discrepancy is extreme.

3. **The Ookla tool switch (Mar 23) is visible.**  The `speedtest-cli`
   reading on Mar 23 (581 Mbps) was substantially lower than the `speedtest`
   binary median (833 Mbps) on the same day.  The binary more aggressively
   selects high-throughput servers.

4. **Buffer bloat partially explains Netflix latency.**  Netflix's mean
   buffer bloat is ~48 ms, meaning the upload/download test itself adds
   48 ms to the round-trip measurement.  M-Lab uses a single-stream TCP
   test that is more conservative about saturating the link, leading to
   lower measured latency.

5. **Context matters more than platform.**  On the Miami/Comcast days
   (lower throughput), all platforms agree more closely.  On NYC/Spectrum
   days (high throughput), the absolute spread grows because platforms
   use the available bandwidth differently.

---

## Methodology Notes

### Aggregation
- Daily medians are used in Chart 02 (time series).  All other charts use
  raw individual measurements.
- The March 23 batch session (up to 7 runs per platform in a single
  afternoon) collapses to a single median point in Chart 02, preventing it
  from dominating the visual trend.

### Metric coverage
| Metric | Ookla | M-Lab | Netflix |
|---|---|---|---|
| Download | ✓ | ✓ | ✓ |
| Upload | ✓ | Partial (9 missing) | ✓ |
| Latency | ✓ | ✓ | ✓ |
| Buffer bloat | ✗ | ✗ | ✓ |

### Reproducibility
To regenerate all charts from the raw data:
```bash
cd /path/to/broadband-benchmark
python analysis/generate_all.py
```

Output goes to `results/`.  Re-running overwrites existing files.
