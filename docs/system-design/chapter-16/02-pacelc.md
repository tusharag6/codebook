---
sidebar_label: "02 · PACELC"
mdx:
  format: md
---

# Lesson 02 — What does a healthy network still cost?

> **Chapter 16** · **Phase 1** · **Estimated time**: 20 min

## 1. PulseShop incident

Yesterday’s split is over. PulseShop’s two regions are exchanging every message again. A new release checks a distant copy before displaying the current pickup desk. Support now hears that the lookup takes too long on every visit. There are no errors, dropped messages or failed machines.

The team quotes CAP to defend the extra delay. You need a more specific explanation. Which message is the caller waiting for, and what knowledge does the reply provide?

CAP cannot be the explanation, because it speaks only about times when messages are being lost, and none are.

## 2. Why the ordinary case needs another question

**Latency** is the elapsed time between two events you name, here the caller starting a request and receiving its answer. A functioning network still takes time to move information. If a result depends on a remote decision, the request may have to wait for a message to travel out and another to return.

Information cannot arrive instantly. A distant building adds travel time even when nothing is broken.

Daniel Abadi proposed **PACELC** to separate the questions. Read the letters as two clauses.

Read aloud: **if** there is a Partition, choose Availability or Consistency; **Else**, choose Latency or Consistency.

- **P, A or C.** During a partition, what happens to availability and consistency for this operation?
- **E, L or C.** Else, during ordinary communication, how do latency and consistency affect each other?

The second clause is a way to examine design choices. It supplies no fixed penalty for a stronger guarantee. You need a concrete path, a workload and a definition of the answer a caller is allowed to receive.

## 3. Locate the wait on the request path

Imagine one region has authority to order all desk changes. A nearby copy receives those changes later. A new read on the nearby copy could be quick but miss a change the distant region just confirmed. Asking the current authority directly avoids that particular delay in visibility under our single-leader assumptions. It spends network time on the read.

Another policy might delay acknowledging each change until the nearby site has applied it. Some future reads could then use local data. Before promising real-time order, also examine reads during that wait, movement between sites, authority changes and which copies a caller can reach. Waiting for one copy cannot establish the state of every other copy.

A **round trip** is the journey of a message to a destination and a response back. Separate network time from processing. A **critical path** is the chain of dependencies that determines when a request can finish. Sequential waits on that path add up. When two independent calls start together and both results are required, the slower finish determines the wait. Do not add the overlapping part twice.

## 4. Spend a 75 ms lookup budget

**Theoretical estimate.** Synthetic fixed durations for one lookup. The full caller budget is 75 ms, and finishing at exactly 75 ms counts as meeting it. Travel to the application and back takes 18 ms in total. Application work takes 5 ms. A local database call takes 4 ms including transport. A distant call requires a 54 ms network round trip plus 6 ms of database work. There is no waiting for a free connection.

| Path | Calculation | Total |
| --- | --- | ---: |
| Nearby copy alone | 18 + 5 + 4 | 27 ms |
| Distant authority alone | 18 + 5 + 54 + 6 | 83 ms |
| Try nearby, then ask distant authority | 18 + 5 + 4 + 54 + 6 | 87 ms |

**The terms in each sum.** 18 is travel between the caller and the application, 5 is the application's own work, 4 is a nearby database call, 54 is the long round trip and 6 is the distant database's work.

Suppose a recent desk change is still travelling to the nearby copy. The shortest path can give the previous desk. If the contract requires the latest completed change, the 27 ms response alone does not demonstrate success. The distant path misses the stated budget by 8 ms under these assumptions.

![Stacked bars of one lookup. The nearby copy takes 27 milliseconds. The distant authority takes 83. Trying nearby first and then distant takes 87. The budget is 75.](../figures/16-02-budget.svg "Theoretical estimate. Travel 18 ms, application 5 ms, nearby call 4 ms, distant round trip 54 ms, distant database 6 ms. Nearly all the difference is one long journey.")

Now suppose two independent calls start together after application work. Waiting for both takes 60 ms for those calls, because the shorter one finishes inside that interval. Total time remains 83 ms. This shortcut cannot apply if the first result determines what the second request should ask.

## 5. Trade-offs and misconceptions

- **Fast is only good if the answer is allowed.** Yesterday’s sales total may be fine for a chart. It is not fine for a desk that has just been changed. Write down how old an answer may be, and at which moment you measure.
- **A strong guarantee has no fixed price.** The price depends on the distance, the workload and the design. Spanner, Google’s distributed database, offers historical reads and ways to make strong reads faster in chosen regions. A strong read there includes every change completed before it starts.
- **An example is not a measurement.** The table uses fixed numbers. Real calls vary, and the slow ones matter most. Measure time and freshness together, once in normal operation and once with the link cut on purpose.

**Making the trade visible.** For each operation write two numbers: how long the caller may wait, and how old the answer may be. If no path meets both, the requirements conflict, and somebody has to decide which to relax.

## 6. Knowledge Check

1. The connection stays healthy but its round trip doubles. Which PACELC question should you investigate and what changes in the distant-only total?
2. If the distant round trip falls to 42 ms, which paths meet the budget on this timeline?
3. A lookup needs a destination number available only in the first response. How would that change a proposed 83 ms two-call budget?

## 7. Micro-exercise

Give a sales chart and a desk lookup separate freshness requirements. Draw one ordinary path for each, mark the longest dependent chain in milliseconds and then describe what the caller sees when the distant site stops answering.

## 8. Feedback and correction

Submit the two paths and your answers with `READY`. The instructor checks that each latency calculation buys the promised information and that the partition policy is stated separately. Correct any arithmetic that counts overlapping waits twice.
