# Presentation Script
## Benchmarking Broadband: Analyzing the Variability in Public Internet Speed Tests
### Tans Rosen — ITEP — April 2026

---

**Total time: ~10 minutes**
Each `[SLIDE X]` marker indicates when to advance.

---

---

## [SLIDE 1 — Title]
*~20 seconds*

Hi everyone — I'm Tans Rosen. My ITEP project is called *Benchmarking Broadband: Analyzing the Variability in Public Internet Speed Tests.* The question driving all of this is deceptively simple: when you run different speed tests such as Ookla, M-Lab, and Netflix Fast.com on the same network at the same time, why do they report completely different speeds?

---

## [SLIDE 2 — Why Don't Speed Tests Agree?]
*~50 seconds*

Here's a concrete example. On March 27th, I tested my Spectrum home connection here in New York City. All three tools ran within about 30 seconds of each other — same physical connection, same moment in time. Netflix Fast.com reported **790 megabits per second**. Ookla came in at **585**. M-Lab measured only **302**.

That's a 488-megabit spread — 2.6 times from the lowest to the highest reading — on a single connection, in a single sitting.

My hypothesis going in was that this isn't random noise. It's structural. These tools have fundamentally different measurement architectures, and they're essentially answering different questions. The discrepancy is methodological, not network-based.

---

## [SLIDE 3 — Three Platforms, Three Architectures]
*~60 seconds*

Before the data, a quick look at why these tools might disagree.

**Ookla's speedtest** selects a server from a large third-party network — think ISP hosts, data centers, universities around the world. It uses multiple parallel TCP streams, and it's designed to give you the best-case throughput to the fastest available nearby server. It does not report buffer bloat.

**M-Lab's NDT7 protocol** is the opposite philosophy. It's a single TCP stream, run through M-Lab's own infrastructure — the same system the FCC's Measuring Broadband America program was built on. NDT7 measures available capacity under controlled, conservative conditions. Also no buffer bloat.

**Netflix Fast.com** connects to Netflix's actual content delivery network — literally the same servers your TV is streaming from — and measures throughput there. It uniquely reports **buffer bloat**: which is the additional latency the test itself adds to the connection while the download is running.

These three different designs are the starting explanation for the observed discrepancy.

---

## [SLIDE 4 — Experimental Design]
*~40 seconds*

For data collection, I built an automated pipeline using three CLI tools — the official `speedtest` binary from Ookla, `ndt7-client` for M-Lab, and `fast-cli` for Netflix. A macOS launchd agent triggered the tests on a consistent daily schedule.

Each run collected download speed, upload speed, and latency. Netflix additionally reported buffer bloat. Raw output went into JSON files per run, then everything was consolidated into a single CSV for analysis.

The data pipeline ran from March 13th to April 13th.

---

## [SLIDE 5 — 141 Attempted Runs · 88 Usable Measurements]
*~40 seconds*

Out of 141 attempted runs (including test runs), 88 produced usable measurements — a 37% failure rate. **Ookla had the worst reliability at 50%**, mainly from rate-limiting by Speedtest.net's servers — this happened repeatedly across mid-March. M-Lab was the most reliable at 71%, Netflix in between at 61%.

Those repeated rate limit errors were actually what prompted the **tool switch on March 23rd**: when `speedtest-cli`, the Python CLI wrapper, kept getting rate-limited, I switched to Ookla's official `speedtest` binary. These are two products from the same company, but they use different server-selection algorithms — and as we'll see in the data, they produce meaningfully different results. I treat them as separate series throughout the analysis.

---

## [SLIDE 6 — All 88 Measurements]
*~60 seconds*

Here's the complete dataset — all 88 individual successful measurements plotted chronologically. No aggregation; each dot is one speed test run. The background shading shows network context: gold for Miami/Comcast, blue for NYC/Spectrum, purple for Verizon Fios.

The top chart shows download speed, the middle is upload speed, and the bottom is latency. 

**Circles** are Ookla using the legacy `speedtest-cli`; **squares** are Ookla using the official `speedtest` binary; **triangles** are M-Lab NDT7; and **diamonds** are Netflix Fast.com. The two Ookla series appear in orange and brown respectively.

Three things stand out immediately:

**First** — Netflix Fast.com — the red diamonds — consistently plots higher than the others on download. They're usually at the top of each cluster.

**Second** — there's a clear step-up around March 23rd when I moved to the higher-bandwidth Spectrum NYC connection. All platforms see it.

**Third** — in the bottom panel, M-Lab latency sits systematically lower than Ookla's across every network context. That's consistent throughout the full study period.

---

## [SLIDE 7 — Platform Performance Over Time]
*~55 seconds*

The time series view collapses each day to a daily median to clean up the dense multi-run sessions on March 13th and 23rd. Without that aggregation, those days would visually dominate the chart.

The big-picture story is encouraging: all three platforms track the same broad trends. They all see the Miami/Comcast baseline, the NYC step-up, and the Miami return in early April. This tells you the tools aren't completely uncorrelated — they're responding to real network changes.

But the platform offsets are **persistent**. Netflix reads consistently high. M-Lab latency — bottom panel — stays low regardless of the network. And the Ookla tool switch on March 23rd is visible here: switching from the legacy Python CLI (`speedtest-cli`) to the official binary produced a jump in reported download speed. Same network, same day, different tool — different result.

---

## [SLIDE 8 — Performance Distributions by Platform]
*~65 seconds*

The distribution charts break this down statistically using box plots with individual measurements jittered over each box.

**Download — top left:** Netflix has both the highest median and the widest interquartile range. That wide box means Netflix is more sensitive to available bandwidth — it captures more of what's there. M-Lab's narrower box reflects its conservative, single-stream approach, which deliberately doesn't saturate the link.

**Download by context — top right:** This panel breaks the same download data out by network context, showing mean ± 1 standard deviation for each platform across Miami/Comcast, NYC/Spectrum, and Verizon Fios separately. The NYC/Spectrum period produces the highest readings across all platforms — and also the largest absolute spread between them, because on a fast connection each platform's methodology extracts a different fraction of the available bandwidth.

**Upload — bottom left:** This is the most interesting result here. All platforms agree closely — 34 to 37 Mbps across the board. Upload methodology diverges less because you're pushing from your own machine to a fixed endpoint; there's less room for server selection to distort the result. Upload is the most stable metric in this study.

**Latency — bottom right:** M-Lab is clearly lowest, typically 5 to 14 milliseconds. Ookla shows the widest variance — sometimes over 100ms — driven by its variable server selection.

---

## [SLIDE 9 — Summary Statistics and Run Reliability]
*~45 seconds*

Putting numbers to it: **Netflix's mean download is 536 Mbps**, but with a 382 Mbps standard deviation. High ceiling, high variability. **M-Lab's mean is 321 Mbps** — about 40% lower — with tighter variance. The **Ookla official binary averaged 470 Mbps**. And the legacy Python CLI, `speedtest-cli`, averaged only **199 Mbps** — same platform, two different client binaries, more than a 2x difference in reported mean.

The success-rate chart at the bottom left confirms the reliability numbers — Ookla at 50%, Netflix at 61%, M-Lab best at 71%.

---

## [SLIDE 10 — Platform Discrepancy Analysis]
*~65 seconds*

This is the core analysis chart, directly addressing the research question.

**Top left — head-to-head:** Each column is a day where all three platforms succeeded. The dots connected by a vertical line show within-day disagreement. On high-bandwidth days, those lines are long. The platforms rarely agree.

**Top right — absolute discrepancy:** Bar height is max minus min across the three platforms on each matched day. The mean cross-platform spread is **313 Mbps**. The maximum observed was **873 Mbps** — on a single day, the platforms were nearly 900 Mbps apart. That dashed mean line cuts through what should, by any reasonable expectation, be close agreement.

**Bottom left — Ookla tool version comparison:** The speedtest-cli versus the official binary. The binary selects higher-throughput servers more aggressively and produces consistently higher, tighter readings. This is a methodological artifact from within the same company's own product line.

**Bottom right — Netflix buffer bloat:** Netflix uniquely reports this — the latency added by the test itself as it saturates the link. The mean is around 40–50 milliseconds. This is why Netflix reports higher latency than M-Lab: the test load is inflating the measurement. M-Lab's single-stream approach doesn't saturate the link, so it measures a lower latency.

---

## [SLIDE 11 — Key Findings]
*~45 seconds*

Five findings:

**One** — disagreement is large, persistent, and systematic. A 313 Mbps mean spread isn't noise — it's a structural property of how these tools work.

**Two** — the discrepancy is methodological, not network-based. All three platforms responded to the same underlying network events while maintaining consistent platform-level offsets.

**Three** — server selection is Ookla's dominant source of variance. On March 14th, Ookla connected to an Angola Cables server and reported 52 Mbps on a connection that Netflix measured at 190 Mbps.

**Four** — upload is the most reliable cross-platform metric. It's the one case where the methodological differences essentially cancel out.

**Five** — tool version matters, even within a single platform. Switching from `speedtest-cli` to the official `speedtest` binary nearly doubled the reported mean on the same network.

---

## [SLIDE 12 — Conclusion]
*~25 seconds*

So why don't speed tests agree? Because they're not measuring the same thing.

Ookla answers: *what's the best-case throughput to a nearby server?* M-Lab answers: *what's your available capacity under fair conditions?* Netflix answers: *how fast can you actually stream from Netflix's CDN?*

None of them is wrong — they're different instruments designed for different questions. Understanding which one to use matters: for consumer claims or ISP accountability, Ookla sets the upper bound. For regulatory policy or network neutrality analysis, M-Lab's controlled methodology is more appropriate. For actual streaming quality, Netflix Fast.com is the most representative.

Thank you.

---

---

## Timing Reference

| Slide | Content | Target time |
|-------|---------|-------------|
| 1 | Title | ~0:20 |
| 2 | The Question | ~1:10 |
| 3 | Methodology | ~2:10 |
| 4 | Experimental Design | ~2:50 |
| 5 | Data & Challenges | ~3:25 |
| 6 | Chart 01 — All Data | ~4:25 |
| 7 | Chart 02 — Time Series | ~5:20 |
| 8 | Chart 03 — Distributions | ~6:25 |
| 9 | Chart 04 — Summary Stats | ~7:00 |
| 10 | Chart 05 — Discrepancy | ~8:05 |
| 11 | Key Findings | ~8:50 |
| 12 | Conclusion | ~9:15 |
| Q&A buffer | — | ~0:45 |

---

## Key Numbers to Have Memorized

- **88** usable measurements from **141** attempted runs (37% failure rate)
- Success rates: Ookla **50%**, Netflix **61%**, M-Lab **71%**
- Mean download: Netflix **536 Mbps** (SD 382), Ookla binary **470 Mbps** (SD 336), M-Lab **321 Mbps** (SD 239)
- Mean cross-platform spread: **313 Mbps** | Max: **873 Mbps**
- March 27 example: Netflix **790**, Ookla **585**, M-Lab **302** → **488 Mbps gap**
- Mean Netflix buffer bloat: **~40–50 ms**
- speedtest-cli mean: **199 Mbps** vs. speedtest binary mean: **470 Mbps**
