---
mdx:
  format: md
---

# Lesson 01 — Did the buyer get an answer?

> **Chapter 20** · **Phase 1** · **Estimated time**: 20 min

## 1. PulseShop incident

A shopper shows you a screenshot of a spinning Buy button. The order service reports a successful write in 80 ms. The merchant says the store missed a promise. All three statements could be true. Before checking another server graph, write down what the promise covers and who can observe it.

## 2. Why count a purchase once?

As you saw in Chapter 08, one purchase can create three HTTP requests when a reply gets lost. A graph that counts each request measures work done by the servers. A buyer waiting for one receipt experiences one delay. If you count only requests that reach checkout, a failure of the address lookup can even make a terrible afternoon look perfect.

![One journey from the click to the receipt contains three requests. Two replies were lost and the third succeeded.](../figures/20-01-journey.svg "The server counts three. The buyer counts one, and it is as long as the blue bar.")

Start with a **buyer journey**, the sequence from a deliberate action to a useful result. For this Lesson one journey starts when the buyer submits a valid cart and ends when the page shows a correct decision or runs out of time. Give the journey a stable identifier that survives automatic retries. Keep a separate identifier for each request so that you can investigate the cost of getting that decision.

## 3. Separate the measure, the target and the agreement

| Term | Question it answers | PulseShop example |
| --- | --- | --- |
| **Service level indicator (SLI)** | What do we measure? | The share of buyer journeys that end well |
| **Service level objective (SLO)** | How good must it be, over which period? | At least 99.5% over the last 28 complete days |
| **Service level agreement (SLA)** | What did we promise somebody, and what happens if we fail? | A merchant gets a service credit below 99% successful API responses in a calendar month |

An SLI is a fraction, so both of its numbers need a rule. The **denominator** counts all journeys that qualify. The **numerator** counts those among them that went well. For this sale, PulseShop decided:

- **Qualifies:** a real submission from a supported browser or mobile app. Marked staff tests do not.
- **Went well:** the correct final decision is on the screen within 2,000 ms of the click. Exactly 2,000 ms still counts.
- A real card decline, shown in time, went well. A decline invented during a payment outage did not.
- A confirmation went well only if exactly one matching order exists.

These are decisions about the product, not laws. A team that wants to count completed sales would choose differently.

An SLO also needs a rule for the edges of its period. A journey belongs to the day on which it started, in a named time zone. Wait for late journeys and late reports before you judge a day.

Look at the table again. The merchant’s SLA counts API responses in a calendar month. The SLO counts buyer journeys over 28 days. One can pass while the other fails.

## 4. Reconcile five hundred clicks

**Theoretical estimate from synthetic records.** Assume an independent record of all 500 starts from one five-minute slice, complete reports of what appeared on screen and a reliable comparison with the actual orders. Each row contains different journeys.

| Evidence | Starts | Eligible | Good |
| --- | ---: | ---: | ---: |
| Marked staff tests | 10 | 0 | 0 |
| Correct receipts in time | 470 | 470 | 470 |
| Genuine declines in time | 14 | 14 | 14 |
| Correct decisions at 2,001 ms | 3 | 3 | 0 |
| No decision before the limit | 2 | 2 | 0 |
| Receipt for a duplicated purchase | 1 | 1 | 0 |

The sample gives 484 / 490, about 98.78%. One of the 470 successes needed two requests. Its second request adds no journey. This slice falls below the target percentage. It covers only five minutes, so it cannot settle the 28-day objective. The duplicate also needs immediate investigation even if the whole window eventually passes.

## 5. Trade-offs and misconceptions

- **The browser sees the most and may go silent.** It can time a click and a display on one clock. It can also close before it sends its report. Then you know about a start and not about its end.
- **Unknown is a third result.** With 99 good journeys and one unknown, the true number is 99 or 100. Counting it as bad is the careful choice. Leaving it out can hide exactly the failures you are looking for. A start that never reached you is worse, because you do not even know that it is missing.
- **Look from a second place.** Compare the browser’s counts with the server’s records. Add a **synthetic probe**, a test that behaves like a shopper at regular times. It finds a broken page even when buyers cannot report it. Keep probes out of the real counts.
- **Do not average percentages.** One region has 100 journeys and another has 10,000. Add the good ones, add the qualifying ones, and then divide. Keep the figures of each region as well.

## 6. Knowledge Check

1. A buyer sees a correct decline at exactly 2,000 ms after two attempts. What are the journey, good outcome and HTTP attempt counts?
2. A merchant submits the five-minute sample as proof of a credit. Which two differences in the agreement make that evidence insufficient?
3. If the browser sends reports only after a successful display, which missing evidence matters most?

## 7. Micro-exercise

Write a one-sentence objective for viewing an order receipt. Give two eligible examples and one justified exclusion. Mark where you would observe a start and a correct display, then say what happens if the tab closes.

## 8. Feedback and correction

Send your rule, examples and answers with READY. The instructor will try one missing response and one duplicate against your definition. Resolve any disagreement about who or what the denominator counts before Lesson 02.
