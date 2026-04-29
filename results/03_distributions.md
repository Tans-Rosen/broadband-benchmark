# Chart 03 — Performance Distributions by Platform

**File:** `results/03_distributions.png`
**Script:** `analysis/viz_distributions.py`

---

## What It Shows

Box plots of each metric per platform/tool series, with individual measurement points jittered over each box for full transparency. This chart reveals the spread, skew, and outliers in each platform's measurements beyond what a simple mean captures.

**Layout: 2 rows × 2 columns**

| Position | Content |
|---|---|
| Top-left | Download speed — all network contexts combined |
| Top-right | Download speed — grouped by network context (mean ± 1 SD bars) |
| Bottom-left | Upload speed — all contexts combined |
| Bottom-right | Latency — all contexts combined |

---

## How to Read the Box Plots

Each box covers the **interquartile range** (Q1 to Q3, i.e. the middle 50% of values). The horizontal line inside the box is the **median**. Whiskers extend to **1.5 × IQR** beyond Q1/Q3. Points beyond the whiskers are shown as `x` markers (outliers). Individual measurements are also jittered horizontally over each box so the full distribution shape is visible. Sample size (`n`) is annotated below each box.

---

## Panel Details

**Top-left — Download speed, all contexts combined**
Shows the overall distribution of download speed for each series regardless of which network was active. This is the most direct answer to "how fast does each tool typically measure?" across the whole study.

**Top-right — Download speed by network context**
Bars show the mean download speed per series, grouped by active network context, with error bars at ±1 standard deviation. Only contexts with at least 2 measurements are shown. This panel reveals whether platform differences are consistent across different network environments or vary by ISP/location.

**Bottom-left — Upload speed, all contexts combined**
Same box-plot format as top-left but for upload speed. Note: M-Lab is missing upload values for 9 of its runs, so its sample size here is smaller.

**Bottom-right — Latency, all contexts combined**
Latency measurements (round-trip time in ms) for each series. Lower values indicate more responsive connections. M-Lab and Ookla use different measurement approaches for latency, which contributes to systematic differences visible here.

---

## Key Observations

- **Download (top-left):** Netflix Fast.com shows the widest spread and highest median; M-Lab is next; both Ookla series cluster lower. The speedtest binary produces higher and more consistent download readings than the legacy speedtest-cli.

- **Download by context (top-right):** The NYC/Spectrum period produces the highest readings across all platforms. The Verizon Fios context (Apr 8–9) shows very high values but covers only two days; interpret with caution. Miami/Comcast readings are consistently lower for all platforms.

- **Upload (bottom-left):** Upload speeds are similar across platforms in the 30–45 Mbps range for most of the study. The Verizon Fios period produced notably higher upload values for Ookla and M-Lab.

- **Latency (bottom-right):** M-Lab consistently reports the lowest latency. Ookla has the highest median and the widest variance, likely reflecting its server-selection strategy, which does not always pick the geographically nearest server. Netflix reports intermediate latency values but its "latency" metric is influenced by buffer bloat during the test (see Chart 05).
