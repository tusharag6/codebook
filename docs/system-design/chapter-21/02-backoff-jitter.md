---
sidebar_label: "02 · Backoff jitter"
mdx:
  format: md
---

# Lesson 02 — Who else will try at the same instant?

> **Chapter 21** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

The PulseShop catalogue briefly refuses traffic. A hundred phones receive the same error at almost the same instant. Each phone is allowed only one extra read. The service team wants to know how many calls could arrive in any one millisecond when the phones try again.

A **catalogue** read asks for product information and changes nothing, so repeating it is safe for the data. The question here is only what the repeats do to the load.

## 2. Why limit the crowd as well as each caller?

One retry looks cheap from the phone. The service sees all the phones together. A **retry storm** happens when extra attempts create enough load to cause still more failures and retries. A server with a growing queue can continue working on outdated requests even after the original problem has cleared.

A **queue** is a line of requests waiting to be handled. "Outdated" means that the phone which sent a request has already given up, so the answer will be thrown away.

Count where retries happen, too. In Chapters 08 and 19 three layers with three attempts each turned one click into as many as 27 calls. That number is an upper bound. It needs every attempt to reach the next layer, every caller to wait long enough and every failure to count as repeatable. If only one layer repeats, the bound is 3. This Lesson looks at that one layer and at the moment it chooses.

**Why 27.** The first layer makes 3 attempts. Each of them makes the next layer try 3 times, which is 9. Each of those makes the third layer try 3 times: `3 × 3 × 3 = 27`.

## 3. Choose a delay window and a stopping rule

**Wait longer each time.** Waiting before another attempt is called **backoff**. **Exponential backoff** multiplies the wait after each failure, often by two. A **cap** stops the growth. With a start of 20 ms and a cap of 80 ms, the limits are 20, 40, 80 and 80 ms. The first request does not wait.

With a start of 20 ms: retry 1 waits up to 20, retry 2 up to `20 × 2 = 40`, retry 3 up to `40 × 2 = 80`, and retry 4 would be 160 but the cap holds it at 80.

In other words, the limit before retry number *n* is the smaller of the cap and `start × 2ⁿ⁻¹`. The waits grow quickly so that a short fault is retried soon and a long one is not hammered.

**Do not all wait the same.** **Jitter** makes the wait random. With full jitter, each caller picks any value from zero to the current limit. Take whole milliseconds from 0 to 4, which is five choices, and ten callers. On average two callers pick each value. That is an average over many repetitions. In a single run one value may get five callers and another none.

Think of a crowd that all finds a door locked. If everyone tries again after exactly ten seconds, the same crush happens again. If each person waits a random time, the arrivals tend to spread out.

**Measure from the right moment.** The wait starts when the attempt has failed, not when it began. An attempt that fails after 15 ms and then waits 6 ms starts again at 21 ms.

**Know when to stop.** You need three limits:

- a maximum number of attempts. The first call counts, so “three attempts” means two retries
- a total deadline
- a list of failures that may be repeated at all

These limits protect one caller. The service sees all callers together. A large crowd in which everyone behaves can still use up its capacity. So some systems add a common limit, for example 20 retries per second for the whole service.

A common form of such a shared limit is a **retry budget**: retries are allowed only up to a set share of ordinary traffic. Even when everything is failing, the retries then add no more than that share of extra load.

## 4. Read a retry schedule in milliseconds

**Theoretical estimate.** Follow one read with synthetic durations and predetermined waits. Its deadline is 95 ms after the click. Use at most four attempts. A start exactly at the deadline is too late for this example.

| Attempt | Start | Failure observed | Current delay limit | Chosen wait |
| --- | ---: | ---: | ---: | ---: |
| 1 | 0 ms | 12 ms | 20 ms | 8 ms |
| 2 | 20 ms | 35 ms | 40 ms | 30 ms |
| 3 | 65 ms | 75 ms | 80 ms | 20 ms |

The proposed next start is 95 ms. The caller has an unused attempt, but no time for it. An HTTP client that simply limited each delay to 80 ms would miss this constraint. A timer can also resume later than requested. Check actual elapsed time before assuming a previously feasible attempt still fits.

Why is 95 too late? The deadline is the last moment at which the buyer can use a result. An attempt that starts at that moment would still need time to run and reply.

**Reading the table.** Each start is the previous failure plus the chosen wait: `12 + 8 = 20`, `35 + 30 = 65` and `75 + 20 = 95`. Each chosen wait is no larger than the limit in its row.

![Three failed attempts at 0 to 12, 20 to 35 and 65 to 75 milliseconds, with waits between them. The wait after the third ends at 95, which is the deadline.](../figures/21-02-schedule.svg "Theoretical estimate. One attempt is still allowed, but the last wait ends exactly on the deadline.")

Now consider the server’s view. Suppose it can accept five new calls in a millisecond with no waiting. A slot containing nine arrivals must defer or refuse at least four of them. A count of complete calls over a whole second cannot reveal which individual slots overflowed.

A **slot** here is one millisecond of time. Nine calls in the same slot are a problem even if the whole second holds only a few hundred, just as a doorway can be jammed in a building that is mostly empty.

## 5. Trade-offs and misconceptions

- **Zero is a possible wait.** With full jitter some callers try again at once. A minimum wait gives the service more rest and costs the buyer more time.
- **The service may tell you when.** If a reply says “come back in 30 seconds”, do that, as far as your deadline allows. Your own random rule does not permit an earlier attempt.
- **Random can fail to be random.** If many phones use the same random sequence, they stay together. If a timer wakes only every ten milliseconds, different waits end at the same moment.
- **Better timing is not more capacity.** If the demand stays above what the service can do, you need fewer calls, cheaper answers or more machines.

A quick way to check a retry rule is to ask what happens when the service is completely down for one minute. Count the calls that all your buyers together would send in that minute. If it is many times the normal number, the rule makes the outage worse.

For tests, let the caller pass in the random numbers and the clock. This is called **injected randomness**. The same failure then happens each time you run the test, and nobody has to wait.

## 6. Knowledge Check

1. If two layers each allow two retries after the first call, what is the maximum number of final calls and what assumptions make it reachable?
2. How would the last proposed start change if attempt 2 took 10 ms longer?
3. A timer wakes at multiples of 10 ms. Starting together at 0 ms, when could waits of 3, 7 and 11 ms first finish?

## 7. Micro-exercise

Use a 12 ms base, a 30 ms cap and three synthetic failures lasting 4 ms each. Choose three legal waits. Draw all proposed starts against a 50 ms deadline and mark the first decision that runs out of time, if any.

## 8. Feedback and correction

Send your trace and answers with READY. The instructor will check whether the first attempt was counted, where each wait begins and why a deadline can prevent an otherwise permitted retry.
