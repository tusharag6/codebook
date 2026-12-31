---
sidebar_label: "02 · Tail latency"
mdx:
  format: md
---

# Lesson 02 — Which shoppers did the average hide?

> **Chapter 01** · Phase 1 · **Estimated time**: 20 min

## 1. Two checkout releases tie

Two releases of the checkout service each show a 60 ms mean response time. One causes support calls. You can inspect ten successful responses for each release, timed from server receipt to final response byte. The examples are **synthetic fixtures**, invented inputs for reasoning.

| Release | Latencies in milliseconds |
| --- | --- |
| A | Ten responses of 60 ms |
| B | Nine responses of 20 ms and one of 420 ms |

The arithmetic mean adds all durations and divides by the count. Each row totals 600 ms. A shopper who waited 420 ms did not experience the mean.

![Dot chart of ten responses for each release. Release A has ten dots at 60 milliseconds. Release B has nine dots at 20 and one far away at 420. A dashed line marks the mean of both, 60.](../figures/01-02-same-mean.svg "Each dot is one response. Both rows have the same mean, and nobody in Release B waited 60 ms.")

## 2. Ask who falls below a threshold

A **distribution** tells us how often different values occur. The **tail** is the region of unusually slow observations. A **percentile** answers a coverage question. For example, which latency covers at least 95 percent of these observations? We write this as **p95**. The same idea gives a typical value at **p50** and a more extreme threshold at **p99**.

Those percentages refer to requests in the selected population. Frequent visitors contribute many requests each. A request percentile cannot by itself tell you what fraction of unique shoppers had a bad experience.

## 3. Choose a convention before comparing results

This Track uses **nearest rank** for positive percentages. Think of observations ordered from shortest to longest, with the first position numbered 1. Choose the earliest position covering the requested fraction. If the count required is fractional, move up to a whole observation. Duplicate values each count as separate observations.

For 10 observations, 95% requires coverage of 9.5 observations, so the tenth position decides. In B, p50 is 20 ms while both p95 and p99 are 420 ms. With ten observations those two high percentiles can only pick the maximum. It would take more evidence to estimate the long-run tail.

Some software interpolates, meaning it blends adjacent values. With two samples of 10 and 90 ms, a common interpolated median is 50 ms while our p50 is the lower observation. Label the method, count, time window, operation and measurement boundary before comparing dashboards. See [R's sample quantile definitions](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/quantile.html).

## 4. One slow request can change the story

**Illustrative trace.** During one minute, worker A served 100 requests at 10 ms each. Worker B served one request at 900 ms. Each worker's p95 equals its only observed duration. Averaging those two p95 values gives 455 ms.

Pool the underlying observations. Covering 95% of 101 requests requires 96 observations. The first 100 are all 10 ms. The combined p95 is 10 ms. Even weighting the two summaries by request count gives `(100 × 10 + 1 × 900) / 101`, about 18.8 ms, which is also wrong. Percentiles discard information about the rest of the distribution.

![Bar chart. Worker A p95 is 10 milliseconds over 100 requests. Worker B p95 is 900 over one request. Averaging gives 455. The p95 of all 101 requests together is 10.](../figures/01-02-pooled.svg "Averaging two percentiles invents a number that no group of shoppers saw.")

With high traffic, retaining every observation may be expensive. A **histogram** counts observations in ranges, called buckets. Compatible bucket counts can be added over the same window, though where each observation fell inside a broad bucket remains uncertain. A percentile estimated from buckets may differ from the exact sample result. See [Prometheus on aggregation](https://prometheus.io/docs/practices/histograms/).

## 5. Watch for disappearing errors

Suppose requests above 500 ms now time out. A timeout means a caller stops waiting at a limit. Dropping these requests from a chart can make p99 look better while more customers fail to buy. Keep success latency, failure latency, offered traffic and failure counts visible together. A caller's 500 ms timeout tells you what the caller waited. The server might still have work in progress.

A second trap occurs when a test client waits for each response before sending the next request. During a stall it submits fewer requests, hiding waits that customers arriving independently would have experienced. Record how arrivals were generated.

## 6. Knowledge Check

1. Release B has a lower p50 than A but the same mean. Which shoppers could still object to choosing B?
2. With exactly 20 observations and one uniquely slow result, which of p95 and p99 includes that result under nearest rank? Explain the positions.
3. Why would keeping only each worker's p95 make a fleet-wide p95 unreliable, even if the request counts were available?
4. A deployment reduces successful p99 from 800 to 200 ms while timeouts rise from 1% to 12%. What must you check before calling it faster?

## 7. Micro-exercise

Use the invented sample `[90, 2, 2, 12, 200, 9]`. Take three minutes to mark one-based positions for p50 and p95 by hand. Add another 200 ms observation. Explain which threshold changes and why.

## 8. Feedback and correction

Submit both sample traces. We will check rank, ties and the interpretation of timeouts separately. Repair the first mistaken step before `READY`.
