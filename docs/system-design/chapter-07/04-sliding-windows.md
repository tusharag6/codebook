---
sidebar_label: "04 · Sliding windows"
mdx:
  format: md
---

# Lesson 04 — How much history to remember

> **Chapter 07** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

PulseShop texts a login code to buyers. Each text costs money, so an account gets at most 5 per hour. A fraudster orders 5 at 13:59 and 5 more at 14:00. The rule in the security policy says "never more than 5 in any 60 minutes". The limiter counts by the clock hour, and the auditor is not amused.

## 2. Why does a limiter need the past?

A fixed window is like a shop that tallies sales by calendar day. Ask "how many in the last 24 hours?" at noon, and yesterday's tally cannot answer: it does not say when in the day the sales happened.

The policy speaks about the last 60 minutes, seen from each request. A fixed window has already thrown away what happened before the full hour. To answer the auditor's question, you have to remember more. The interesting question is how much more, because the memory is multiplied by the number of callers.

## 3. Every time stamp, or two counts

A **sliding log** stores the time of every counted request. To decide, drop every stored time that is one window old or older, and count the rest. A request made at 13:59 stops counting at exactly 14:59.

```text
limit 5 per 60 min, request at 14:00
stored: 13:59 13:59 13:59 13:59 13:59     all younger than 60 min
count = 5, refused, first free place at 14:59
```

It is exact and has no boundary to exploit. Memory grows with the limit, since a busy caller has one entry per allowed request.

A **sliding counter** keeps only two numbers: the count of the previous fixed window and the count of the current one. It assumes that the previous requests were spread evenly. Then it takes the share of the previous window that still overlaps the last full window of time.

```text
limit 20 per 10 s        previous window: 16      current window: 6
                         current window is 4 s old, so 6 of 10 s still overlap
estimate = 16 x 0.6 + 6 = 15.6      15.6 + 1 is not above 20, so the next request passes
```

### The sliding counter, one step at a time

1. The window is 10 s. The current window started 4 s ago.
2. "The last 10 seconds" therefore contains those 4 s, plus the final `10 − 4 = 6` s of the previous window.
3. Share of the previous window still inside: `6 ÷ 10 = 0.6`.
4. Assume the previous 16 requests were evenly spread, so `16 × 0.6 = 9.6` of them count.
5. Add the current 6: `9.6 + 6 = 15.6`.

Step 4 is the guess. Everything else is exact.

## 4. When the estimate is wrong

The evenly spread requests are an assumption. Keep the numbers from above and move the 16.

| When the 16 really came | Of them in the last 10 s | True count | Estimate |
| --- | ---: | ---: | ---: |
| All in the first second of their window | 0 | 6 | 15.6 |
| Evenly spread | about 10 | about 16 | 15.6 |
| All in the last second of their window | 16 | 22 | 15.6 |

The same two numbers stand for all three rows. In the last row the caller is already above the limit, yet the limiter lets four more through at this instant. The estimate then stands at 19.6 and the true count at 26. In the first row it may refuse too early.

![Three timelines with 16 requests in the previous window and 6 in the current one. If the 16 came at the start, 6 fall in the last ten seconds. If they were spread evenly, about 16 do. If they came at the end, 22 do. The sliding counter estimates 15.6 for all three.](../figures/07-04-estimate.svg "Orange dots fall inside the last 10 seconds. The sliding counter cannot tell these rows apart, because it only kept the totals 16 and 6.")

What do you get for the error? Memory.

**Theoretical estimate** for 100,000 active callers with a limit of 100, at 8 bytes per stored number:

| Method | Numbers per caller | Raw data |
| --- | ---: | ---: |
| Fixed window | 1 | 0.8 MB |
| Sliding counter | 2 | 1.6 MB |
| Sliding log, full | 100 | 80 MB |

Real stores add keys, pointers and expiry data, often more than the numbers themselves. A fixed window must also know which window its count belongs to. Take the ratios from this table and not the sizes.

**Where the model breaks.** For a limit of 5, the log needs at most 5 entries per account. The expensive method is then cheap. The table changes completely with the limit, so work it out for your own case.

## 5. Trade-offs and misconceptions

| Question | Fixed window | Sliding counter | Sliding log | Token bucket |
| --- | --- | --- | --- | --- |
| Most in one window's length | 2 × limit | Can be far over it when requests cluster | The limit | Capacity plus refill |
| Memory per key | One count | Two counts | Up to the limit | Tokens and a time |
| Easy to state as a promise | Yes | No | Yes | Partly |

Use the exact method where somebody checks the promise: paid messages, password attempts, legal limits. Use an estimate where the limit is there for fairness. No partner is harmed if 21 requests pass instead of 20.

- **"Sliding" does not mean exact.** The log is exact on one machine. The counter estimates.
- **The log is not free to read.** Dropping and counting entries costs work on each request, which matters most for the caller that sends the most.
- **What you store decides who suffers.** Some systems also log refused requests. A caller that never stops trying then stays blocked. That may be right for an attack and cruel for a buggy phone app.
- **More exact counting does not choose a better limit.** If 5 texts are too many, counting them precisely does not save money.

## 6. Knowledge Check

1. The limit is 30 per minute. The previous window has 24, the current one has 10, and 15 seconds of it have passed. What does the sliding counter estimate? What are the lowest and highest true counts it could stand for?
2. PulseShop has 2 million accounts and at most 5 texts per hour for each. Estimate the raw size of a full sliding log at 8 bytes per time stamp. Would you use the counter instead? Give your reason.
3. An app retries every second after a refusal. Compare what happens to it with a log that stores refused requests and a log that does not.

## 7. Micro-exercise

Choose a method for each of these limits: login texts, 5 per hour; product search, 300 per minute for each visitor; partner exports, 10 per day. Estimate the memory per key. For one of them, write the sentence a customer would read, and check that your method really keeps it.

## 8. Feedback and correction

Send your choices and answers with `READY`. The instructor will place requests at the worst possible moments and test your sentence against them. Change the sentence or the method if one of the two does not hold.
