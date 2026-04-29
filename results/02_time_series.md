# Chart 02 — Platform Performance Over Time

**File:** `results/02_time_series.png`
**Script:** `analysis/viz_time_series.py`

---

## What It Shows

Line charts of the **daily-median** download speed, upload speed, and latency for each platform series, plotted as connected lines with individual data-point markers. Gaps in the lines represent days with no valid measurement (test failure or no test run scheduled).

| Panel | Metric |
|---|---|
| Top | Download speed (Mbps) |
| Middle | Upload speed (Mbps) |
| Bottom | Latency / round-trip time (ms) |

Data spans **March 13 – April 13, 2026**.

---

## Why Daily Medians?

Some days contain multiple test runs from a single exploratory session (e.g., March 13 had 3 runs per platform; March 23 had up to 7 rapid back-to-back runs). Using raw measurements would make those dates appear artificially prominent relative to the automated single-run days in April. The daily median collapses each day to one representative value per series. Days with more than one run are annotated with a small `n=` label on their dot.

---

## Background Shading and Annotations

Background colour bands indicate the active network context (same key as Chart 01):

| Colour | Network Context | Dates |
|---|---|---|
| Pale yellow | Home – Miami (Comcast) | Mar 13–22 and Apr 1–5 |
| Pale blue | Home – NYC (Spectrum) | Mar 23–31, Apr 7, Apr 10–13 |
| Pale purple | Verizon Fios | Apr 8–9 |

Vertical dashed lines mark key methodology events:

- **Mar 23** — Ookla switches from `speedtest-cli` (Python) to the official `speedtest` binary. From this date onward, `ookla (speedtest-cli)` and `ookla (speedtest)` diverge into separate series.
- **Apr 8** — Tests run from a Verizon Fios connection (different ISP entirely from the home Spectrum/Comcast environment).

---

## Key Observations

- All three platforms track the same broad network-condition trends: a clear step-up in download speed at the Mar 23 transition to NYC/Spectrum, a dip when returning to Miami/Comcast on Apr 1, and a step-up again for Verizon Fios on Apr 8–9.

- **Netflix Fast.com** is consistently the highest or among the highest download readings at every point in time.

- **M-Lab latency** (bottom panel) runs substantially lower than both Ookla series across all network contexts. Ookla latency shows larger day-to-day variation, particularly in the Miami/Comcast period.

- **M-Lab upload** values have frequent gaps (9 runs in total returned no upload value), visible as breaks in the M-Lab line in the middle panel.

- The Mar 23 batch is labelled `n=7` (or similar) because of the exploratory multi-run session. Its median is plotted as a single point, preventing the dense session from dominating the trend visually.
