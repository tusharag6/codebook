---
sidebar_label: "02 · Counting without drowning"
mdx:
  format: md
---

# Lesson 02 — Count without drowning

> **Chapter 24** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

An engineer wants to find failed orders quickly and adds the order number to the checkout counter. It works well for two days. During the evening sale the metrics server runs out of memory and restarts in a loop. PulseShop now has a sale, a problem and no charts.

A counter is a number that the program adds to each time something happens. The **metrics server** is a separate program that collects such numbers from the app and draws charts from them.

## 2. Why not count log lines?

You could answer "how many checkouts failed per minute" by searching the logs. At 2,000 requests per second that search reads millions of lines for every chart, every time it refreshes.

A metric does the sum in advance. The program keeps a running total in memory. Every 15 seconds a metrics server collects that one number, however many requests were behind it. The saving is large, and it has a price. Once events are added together, you can only split them by the labels you chose beforehand.

It is the difference between a turnstile's counter and a list of every person who walked through it. The counter is tiny and fast to read, and it cannot tell you who they were.

## 3. A series for every combination

A **counter** is a number that only goes up while the program runs. It starts at zero again when the program restarts. You rarely look at the total. You look at the **rate**, which is the increase divided by the time it took.

Here is one copy of the app, read once per minute.

| Time | Total failed | Increase | Rate |
| --- | ---: | ---: | ---: |
| 10:00 | 1,200 | | |
| 10:01 | 1,500 | 300 | 5 per second |
| 10:02 | 40 | at least 40 | at least 0.7 per second |

Between 10:00 and 10:01 the total grew by `1,500 − 1,200 = 300`, and `300 ÷ 60 s = 5` per second.

The total cannot really have dropped. The program restarted. Tools that read counters recognise this and count from zero again. The failures between 10:01 and the restart were never collected.

A rate alone does not show whether 5 per second is serious. Divide it by the rate of all checkouts. At 250 checkouts per second, 5 failures are 2%.

So most useful failure charts show a **ratio**: failed checkouts divided by all checkouts, over the same stretch of time.

A **label** is a named part of a metric that lets you split it.

```text
checkouts_total{outcome="ok",     region="eu"}   48,210
checkouts_total{outcome="failed", region="eu"}      113
checkouts_total{outcome="ok",     region="us"}   20,077
```

Each distinct combination of label values is stored separately and is called a **time series**. The number of combinations is the metric's **cardinality**. Adding a label multiplies it. Adding a label with unlimited values multiplies it without limit.

Picture a spreadsheet with one row for each combination. A column with 2 possible values doubles the number of rows. A column with 100,000 possible values multiplies it by 100,000.

So a label needs a short list of values that you know in advance. A visitor must not be able to create new ones. Text from outside that is not on the list can be counted under one shared value such as `other`.

Good labels: route, outcome, region. Bad labels: order number, user ID, email address, full search text.

**Assumptions and limits.** Multiplying the list sizes gives the largest possible number. Combinations that never happen cost nothing. In many systems each running copy of the app also adds its own set, because the collector labels every number with the copy it came from.

A **collector** is the program that fetches the numbers from each copy, here the metrics server.

## 4. Do the multiplication first

**Theoretical estimate.** PulseShop has 20 copies of the app. Assume each series needs about 4 KB in the metrics server. Sizes are decimal, so 1 MB is 1,000 KB. The real figure depends on the product.

| Labels | Combinations per copy | × 20 copies | Memory at 4 KB |
| --- | ---: | ---: | ---: |
| route (12), status group (5, such as `2xx` and `5xx`) | 60 | 1,200 | 4.8 MB |
| + region (3) | 180 | 3,600 | 14.4 MB |
| + browser version (200) | 36,000 | 720,000 | 2,880 MB |

**Reading a row.** 12 routes times 5 status groups is 60 combinations. Twenty copies of the app make `60 × 20 = 1,200` series, and `1,200 × 4 KB = 4,800 KB`, which is 4.8 MB.

One harmless-looking label turned 14 MB into almost 3 GB.

Note what multiplied what: `14.4 MB × 200 = 2,880 MB`. The new label did not add 200 series. It made 200 versions of every series that was already there.

![Bar chart of metrics memory. Route and status need 4.8 megabytes, with region 14.4, with browser version 2,880.](../figures/24-02-series.svg "Theoretical estimate. The first two bars are really there. Each label multiplies everything before it.")

The order number is a different kind of problem. PulseShop takes 40,000 orders per day, and each creates a series that will never be updated again. That is 40,000 new series per day, or 160 MB, for a single metric. The sale brought 600,000 orders in one evening. At the same assumption that is 2,400 MB.

The calculation is `40,000 series × 4 KB = 160,000 KB`, which is 160 MB.

## 5. Trade-offs and misconceptions

- **"More labels give more insight."** Ask what you would do differently for each value. If the answer is nothing, leave it out of the metric.
- **The order number still belongs somewhere.** Put it in the log line. The metric tells you that failures rose at 21:04. The logs from 21:04 tell you which orders.
- **"`other` hides information."** It does. It also keeps the metrics server alive. If `other` grows, that is a signal to look at the logs and perhaps extend the list.
- **Not everything is a counter.** A **gauge** is a number that goes up and down, such as connections in use. Its value matters directly. A short peak between two collections is never seen.
- **Prometheus gives a rule of thumb.** Prometheus is a widely used open metrics server. Its guide suggests keeping most metrics below about ten label combinations and thinking hard before going above a hundred.

## 6. Knowledge Check

1. A counter has the labels `outcome` (4 values) and `payment method` (6 values) on 10 copies of the app. Give the largest possible number of series. Then explain why the real number may be smaller.
2. A teammate labels a counter with the page path taken directly from the request. Explain how one visitor with a script could harm your monitoring, and how you would keep the useful part.
3. Two dashboards show the same counter. One shows the total, the other the rate. Which one would show a problem that began five minutes ago, and why?
4. An hourly chart shows zero failures. Name two situations in which that number is wrong.

## 7. Micro-exercise

Design one counter for a library's book returns with at most three labels, list every allowed value, calculate the largest number of combinations and name one tempting label that you refused.

## 8. Feedback and correction

Send your counter and answers with `READY`. The instructor will ask what you would do differently for each label value and challenge any label that has no answer.
