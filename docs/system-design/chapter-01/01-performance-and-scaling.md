---
sidebar_label: "01 · Performance and scaling"
mdx:
  format: md
---

# Lesson 01 — Can PulseShop handle twice the traffic?

> **Chapter 01** · Phase 1 · **Estimated time**: 15 min

## 1. The sale starts at noon

The first hundred shoppers say the site feels quick. At noon, the orders graph climbs and support fills with complaints about slow product pages. One engineer proposes a larger machine. Another wants two copies of the app.

Before choosing, write down what the shoppers experienced and what the orders graph actually counted. Could both reports be accurate?

## 2. Count finished work and waiting separately

A **request** is a single ask, such as fetching one product. **Latency** is elapsed time from a defined start to a defined finish. **Throughput** is completed work per unit of time. A shopper can send many requests to place one order. A failed request can complete quickly while producing no order at all.

Define the measurement boundary first. A stopwatch on the server excludes the trip to and from the shopper. A stopwatch in the browser can include that trip. Say whether it stops when the first data arrives, the response completes or the page is usable.

## 3. Keep a ledger of the work

**Offered load** counts arrivals per second. **Concurrency** counts work in progress at an instant, including waiting requests if that is your chosen boundary. A **queue** holds work waiting for a turn. **Saturation** means a resource is near or at its usable limit. An example is a fully occupied set of database connections.

Imagine one worker processing one request at a time. For this illustration, each request takes exactly 40 ms of work. Ignore network time and scheduling overhead. Three requests arrive close together.

| Request | Arrival | Starts work | Finishes | Time seen by caller |
| --- | ---: | ---: | ---: | ---: |
| A | 0 ms | 0 ms | 40 ms | 40 ms |
| B | 10 ms | 40 ms | 80 ms | 70 ms |
| C | 20 ms | 80 ms | 120 ms | 100 ms |

The worker stays just as fast. C spends 60 ms waiting before the same 40 ms of service. **Theoretical estimate.** Under a continuous backlog and these exact assumptions, the worker finishes 25 requests per second. At 30 arrivals per second, five more requests accumulate each second until something limits the queue or arrivals change.

![Three requests share one worker. A works from 0 to 40 milliseconds. B arrives at 10, waits 30, then works until 80. C arrives at 20, waits 60, then works until 120.](../figures/01-01-queue.svg "Every blue bar has the same length. Only the waiting grows, and the caller feels both.")

## 4. Test a scaling claim

**Performance** describes a result at a specified workload. **Scalability** asks how that result changes as workload and resources change. To compare systems, fix the same mix of work and the same acceptable waiting time and error rate. Measure the highest sustained load meeting both targets, with no growing queue.

**Illustrative data only.** Imagine a controlled test of the same catalog reads.

| Arrangement | Sustainable successful reads/s | What changed |
| --- | ---: | --- |
| One small machine | 100 | Baseline |
| One larger machine | 155 | More processing capacity per machine |
| Two small machines | 170 | More copies of the app |

Making one machine bigger is **vertical scaling**. Adding more instances is **horizontal scaling**. Doubling small machines here buys 1.7 times the useful throughput. Compared with perfect doubling, that is 85% efficiency. This does not tell us which option costs less. Bottlenecks such as a shared database, uneven work or coordination could explain the gap. Evidence from that resource is needed to choose among them.

![Bar chart of sustainable reads per second. One small machine 100, one larger machine 155, two small machines 170. Perfect doubling would be 200.](../figures/01-01-scaling.svg "Illustrative data, reads per second. Two machines give 1.7 times the work of one. The gap up to the dashed bar is what sharing something costs.")

## 5. The missing cart problem

A **stateless application instance** can serve the next request without depending on a particular earlier instance's private memory. A process can still use temporary memory while preparing a response. If a cart survives only in one process, sending the next request to another copy can make it appear empty. A restart can lose it altogether.

Moving shared state somewhere durable introduces another resource whose limits matter. A bigger machine may be simpler when one process is genuinely limited by memory. Adding copies may help independent work but can overwhelm a shared dependency. Diagnose the occupied resource and the growing wait before recommending either.

See [Vogels on scalability](https://www.allthingsdistributed.com/2006/03/a_word_on_scalability.html) and [Google SRE on monitoring](https://sre.google/sre-book/monitoring-distributed-systems/).

## 6. Knowledge Check

1. A worker completes 25 requests each second. Can one request still take 300 ms? Explain with an arrival pattern.
2. A dashboard shows 100 responses per second, 30 of them failures. Which rate would you use to discuss successful orders, and what other information is missing?
3. Two app copies process the same number of requests as one while the database stays fully busy. What would you measure before adding a third copy?
4. A cart disappears only when the next request lands on another instance. Which assumption failed, and how could you demonstrate it?

## 7. Micro-exercise

In three minutes, extend the trace with D arriving at 45 ms. Report its wait and total latency. Then propose one change that could shorten the wait without changing any request's 40 ms service time. State what must be independent for your idea to work.

## 8. Feedback and correction

Submit the trace and answers. We will compare the waiting and service intervals, then check whether the scaling claim uses comparable work. Correct any mismatch before `READY`.
