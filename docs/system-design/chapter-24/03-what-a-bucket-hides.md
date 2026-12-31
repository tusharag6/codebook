---
sidebar_label: "03 · What a bucket hides"
mdx:
  format: md
---

# Lesson 03 — What a bucket hides

> **Chapter 24** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

The dashboard says the 95th percentile of checkout time is 550 ms and the target is 800 ms. Everything looks fine. Support has twenty complaints about waits of several seconds. The dashboard takes the 95th percentile from each app server and shows the average.

The **95th percentile** is a time such that 95 of every 100 checkouts took that long or less. A **dashboard** is a screen of charts. **App server** means one of the machines that run the application.

## 2. Why not store every duration?

Chapter 01 defined a percentile by sorting every value and picking one by its rank. To do that for a day you need every duration of the day. At 2,000 requests per second that is 172,800,000 numbers, for one page.

A counter cannot help either. Total time divided by total requests gives only the mean, and Chapter 01 showed how a mean hides slow requests. You need something between "keep everything" and "keep one number".

For example, nine requests of 100 ms and one of 5,000 ms have a mean of 590 ms. No request took anything near that.

## 3. Count values into ranges

A **histogram** counts how many values fell into each of a few fixed ranges. A range is a **bucket**, and its upper end is its **bound**. The last bucket catches everything above the highest bound.

Sorting exam papers into piles marked by score range is the same idea. You can count each pile quickly, and you can no longer tell the exact score of a paper from the pile it is in.

```text
bounds in ms:   100      250      500      1000
values:         40, 90, 130, 480, 2300

bucket          up to 100   up to 250   up to 500   up to 1000   above
count                   2           1           1            0       1
```

Each bucket is a box with a label. "Up to 250" receives every value above 100 and no larger than 250. Only the number of values in each box is kept, and the values themselves are thrown away.

OpenTelemetry stores one count per bucket like this. A classic histogram in Prometheus stores running totals instead, here 2, 3, 4, 4 and 5.

**Running total** means each number includes the buckets before it: 2, then `2 + 1 = 3`, then `3 + 1 = 4`, then 4 again, then `4 + 1 = 5`.

A thousand million values need the same five numbers. The price is precision. After counting, 130 is only "somewhere above 100, up to 250". So a percentile from a histogram is a range. The third of the five values above lies between 100 and 250 ms, and nothing more is known.

Many tools still print a single number. They assume that values are spread evenly inside a bucket and pick a point. The Prometheus guide describes a case in which nearly every request takes about 220 ms. With a bucket from 200 to 300 ms the tool reports a 95th percentile of 295 ms. The chart is not broken. The bucket cannot say more.

Histograms have one more strength. Two of them with the same bounds can be added, bucket by bucket, and the result is exactly the histogram of all the values together. Percentiles have no such property.

**Assumptions and limits.** The result is only as fine as the bucket it lands in. In the last bucket there is no upper limit at all. Bounds are chosen before the traffic arrives, so they are a guess about which answers you will need.

## 4. Two servers, one truth

**Theoretical example with synthetic data.** Server A handles most checkouts. Server B has a failing disk.

| Bucket in ms | up to 100 | up to 250 | up to 500 | up to 1000 | above | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 860 | 25 | 10 | 5 | 0 | 900 |
| B | 0 | 0 | 0 | 10 | 90 | 100 |
| A + B | 860 | 25 | 10 | 15 | 90 | 1,000 |

Take the 95th percentile of all 1,000 checkouts. Its rank is 950. Rank 950 means position 950 when the 1,000 times are in order from fastest to slowest. Add up the last row from the left.

```text
up to 100    860
up to 250    885
up to 500    895
up to 1000   910
above       1000   <- reaches rank 950
```

So the true value is somewhere above 1,000 ms. The target of 800 ms was missed. This histogram cannot say by how much.

**Why 950.** 95% of 1,000 is `0.95 × 1,000 = 950`.

![Histogram of 1,000 checkouts from two servers. Server A has 860 in the first bucket and almost nothing above 500 milliseconds. Server B has 10 between 500 and 1,000 and 90 above 1,000.](../figures/24-03-buckets.svg "Theoretical example. Blue is server A, orange is server B. The slowest 5% are 50 checkouts, and the last bucket holds 90.")

Now try it the dashboard's way. On A, rank 855 falls in the first bucket. PulseShop's tool prints the bucket's bound, 100 ms. On B, rank 95 falls in the last bucket, where the tool can only print the highest bound, 1,000 ms. The average is 550 ms, comfortably under the target. It describes neither server, and it hid B completely.

The two ranks come from the same rule: `0.95 × 900 = 855` for server A and `0.95 × 100 = 95` for server B. The average of the two results is `(100 + 1,000) ÷ 2 = 550` ms.

One more bound would answer the target question directly. Put it at 800 ms. Then "how many finished within 800 ms" is an exact count, whatever the other bounds are.

## 5. Trade-offs and misconceptions

- **"More buckets, better numbers."** In a classic Prometheus histogram each bucket is a time series for every label combination. Ten bounds give 13 series, because the bucket above all bounds, the sum and the count are stored too. The 180 combinations of the last Lesson become 180 × 13 = 2,340 series on each copy of the app.
- **"The 99th percentile was exactly 1,000 ms for an hour."** A flat line at your highest bound usually means that the value is above it and the tool has nothing larger to print.
- **Averaging percentiles is always wrong in principle.** It may land close when all servers have similar traffic and speed. You find out that they did not on the day it matters.
- **Changing bounds breaks history.** Old and new counts cannot be added together, because they counted different ranges.
- **Newer designs adapt.** Datadog's DDSketch and similar sketches choose bucket sizes that keep the relative error small, for example within 1%, and can still be added. They cost more buckets and need support from your tools.

## 6. Knowledge Check

1. Using the combined row, find the range that holds the 91st percentile. Can you say whether 91% of checkouts met the 800 ms target?
2. A tool prints 847 ms for a percentile that lies in the bucket from 500 to 1,000 ms. Which of the three digits do you trust? Explain.
3. Two servers use the bounds 100 and 500, and 100 and 400. Which questions about both together can still be answered exactly?
4. Someone proposes weighting each server's percentile by its number of requests before averaging. Use servers A and B to test whether that repairs the dashboard.

## 7. Micro-exercise

Choose five bounds for the time a pizza delivery takes when the promise is 40 minutes, explain the purpose of each bound, and write one question that your histogram can never answer.

## 8. Feedback and correction

Send your bounds and answers with `READY`. The instructor will check that the promise has its own bound and give you one delivery time to place.
