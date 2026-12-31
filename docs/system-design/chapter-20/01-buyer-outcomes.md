---
sidebar_label: "01 · Buyer outcomes"
mdx:
  format: md
---

# Lesson 01 — Did the buyer get an answer?

> **Chapter 20** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

A shopper shows you a screenshot of a spinning Buy button. The order service reports a successful write in 80 ms. The merchant says the store missed a promise. All three statements could be true. Before checking another server graph, write down what the promise covers and who can observe it.

A **write** is a change saved to storage, here the new order. "In 80 ms" describes one step inside the servers. The buyer's spinner includes everything before and after that step: the network, other services and the page drawing the result.

## 2. Why count a purchase once?

As you saw in Chapter 08, one purchase can create three HTTP requests when a reply gets lost. A graph that counts each request measures work done by the servers. A buyer waiting for one receipt experiences one delay. If you count only requests that reach checkout, a failure of the address lookup can even make a terrible afternoon look perfect.

Imagine the address lookup fails, so buyers never get as far as pressing Buy. No checkout request is made and no checkout request fails. A graph of failed checkouts shows zero while the shop sells nothing.

![One journey from the click to the receipt contains three requests. Two replies were lost and the third succeeded.](../figures/20-01-journey.svg "The server counts three. The buyer counts one, and it is as long as the blue bar.")

Start with a **buyer journey**, the sequence from a deliberate action to a useful result. For this Lesson one journey starts when the buyer submits a valid cart and ends when the page shows a correct decision or runs out of time. Give the journey a stable identifier that survives automatic retries. Keep a separate identifier for each request so that you can investigate the cost of getting that decision.

For example, journey `j-81` contains requests `q-1`, `q-2` and `q-3`. Searching for `j-81` tells you what the buyer went through. Searching for `q-2` tells you what one server did.

The two views answer different questions, so keep both. A rise in requests with a flat number of journeys means that each buyer now costs the servers more work, often because of retries, even if every buyer still gets a receipt.

## 3. Separate the measure, the target and the agreement

A **service credit** is money taken off the merchant's next bill. A **merchant** here is a business that uses PulseShop's **API**, the interface that programs call, to sell things, and an **API response** is one reply from that interface.

| Term | Question it answers | PulseShop example |
| --- | --- | --- |
| **Service level indicator (SLI)** | What do we measure? | The share of buyer journeys that end well |
| **Service level objective (SLO)** | How good must it be, over which period? | At least 99.5% over the last 28 complete days |
| **Service level agreement (SLA)** | What did we promise somebody, and what happens if we fail? | A merchant gets a service credit below 99% successful API responses in a calendar month |

Compare driving. The speedometer reading is the indicator. The speed you decide to stay under is the objective. The rule with a fine attached is the agreement. An objective is usually stricter than the agreement, so that the team notices trouble before money is owed.

An SLI is a fraction, so both of its numbers need a rule. The **denominator** counts all journeys that qualify. The **numerator** counts those among them that went well. For this sale, PulseShop decided:

- **Qualifies:** a real submission from a supported browser or mobile app. Marked staff tests do not.
- **Went well:** the correct final decision is on the screen within 2,000 ms of the click. Exactly 2,000 ms still counts.
- A real card decline, shown in time, went well. A decline invented during a payment outage did not.
- A confirmation went well only if exactly one matching order exists.

These are decisions about the product, not laws. A team that wants to count completed sales would choose differently.

Each rule closes a loophole. Without the rule about real card declines, a payment outage that declined everybody would score as perfect, because every buyer got a quick answer. Without the rule about exactly one order, creating two orders for one click would count as a success.

An SLO also needs a rule for the edges of its period. A journey belongs to the day on which it started, in a named time zone. Wait for late journeys and late reports before you judge a day.

Suppose a buyer submits at 23:59:59 and the page shows the result at 00:00:01. The journey counts for the first day. If the report of it arrives an hour later, the figure for that first day changes, so a figure published at midnight is only provisional.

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

**Where the two numbers come from.** Add the eligible column: `0 + 470 + 14 + 3 + 2 + 1 = 490`. Add the good column: `470 + 14 = 484`. The ten staff tests are in neither, because a test is not a buyer.

**Reading the three failing rows.** The buyers at 2,001 ms did get a correct answer, but 1 ms after the rule's limit. The two with no decision had none by the time limit. The duplicated purchase produced a quick receipt and is still wrong. They total `3 + 2 + 1 = 6`, and `490 − 6 = 484`.

## 5. Trade-offs and misconceptions

- **The browser sees the most and may go silent.** It can time a click and a display on one clock. It can also close before it sends its report. Then you know about a start and not about its end.
- **Unknown is a third result.** With 99 good journeys and one unknown, the true number is 99 or 100. Counting it as bad is the careful choice. Leaving it out can hide exactly the failures you are looking for. A start that never reached you is worse, because you do not even know that it is missing.
- **Why the true number is 99 or 100.** The hundredth journey was either good or bad, and nothing you hold says which. Report the range, or say which way you counted it.
- **Look from a second place.** Compare the browser’s counts with the server’s records. Add a **synthetic probe**, a test that behaves like a shopper at regular times. It finds a broken page even when buyers cannot report it. Keep probes out of the real counts.
- **Do not average percentages.** One region has 100 journeys and another has 10,000. Add the good ones, add the qualifying ones, and then divide. Keep the figures of each region as well.

Here is why. Region one has 99 good of 100, which is 99%. Region two has 9,990 good of 10,000, which is 99.9%. The plain average of the two percentages is 99.45%. The true figure is `10,089 ÷ 10,100`, about 99.89%.

## 6. Knowledge Check

1. A buyer sees a correct decline at exactly 2,000 ms after two attempts. What are the journey, good outcome and HTTP attempt counts?
2. A merchant submits the five-minute sample as proof of a credit. Which two differences in the agreement make that evidence insufficient?
3. If the browser sends reports only after a successful display, which missing evidence matters most?

## 7. Micro-exercise

Write a one-sentence objective for viewing an order receipt. Give two eligible examples and one justified exclusion. Mark where you would observe a start and a correct display, then say what happens if the tab closes.

## 8. Feedback and correction

Send your rule, examples and answers with READY. The instructor will try one missing response and one duplicate against your definition. Resolve any disagreement about who or what the denominator counts before Lesson 02.
