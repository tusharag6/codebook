---
sidebar_label: "02 · Retrying without a stampede"
mdx:
  format: md
---

# Lesson 02 — Trying again without a stampede

> **Chapter 08** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

The payment service pauses for 5 seconds. Every checkout that fails is tried again at once, and again. When the service comes back, it receives nine times its normal traffic and falls over. It pauses for 20 minutes this time. The first fault was small. The retries made the outage.

## 2. Why are retries dangerous if they are harmless one by one?

Imagine a phone line that drops for a moment at a ticket office. Everyone redials at once, so the line is jammed again, so everyone redials at once. Each caller behaves reasonably. Together they keep the line down.

Assume for this Lesson that repeating a request does no damage to the data. It still costs work. A retry is extra load, and it arrives when the receiver is weakest. It is also synchronised, because everybody who failed together tries again together. Good retry behaviour must therefore answer three questions: whether, when and how often.

## 3. Whether, when, how often

**Whether.** Retry when the same request might succeed later. A timeout, a refused connection or a 503 qualifies. A 422 for a wrong quantity does not, because the answer will not change. A 429 qualifies after the stated wait.

**When.** **Exponential backoff** multiplies the planned pause by a fixed factor after each failure, usually up to a ceiling. With a base of 200 ms the pauses are 200, 400, 800 ms and so on, up to a ceiling. The pauses alone still keep callers in step. Adding randomness is called **jitter**. A simple form picks a random pause between zero and the current value:

```text
failure 1   random between 0 and 200 ms    for example 130 ms
failure 2   random between 0 and 400 ms    for example  45 ms
failure 3   random between 0 and 800 ms    for example 610 ms
```

**How often.** Stop after a few attempts or when the caller's **deadline** is reached, the moment after which the answer is useless. A buyer who left after 15 seconds does not benefit from an attempt at second 40.

### Why doubling, and why random

**Doubling** backs off quickly: if the service is still down after a short pause, wait noticeably longer. A **ceiling** (for example 2 s) stops the pause growing without end.

**Randomness** separates callers who failed at the same instant. Without it, all of them wait exactly 200 ms and arrive together again.

```text
pause range for failure n = 0 up to (200 ms × 2^(n−1)), never above the ceiling
```

`2^(n−1)` means 2 multiplied by itself `n−1` times: 1, 2, 4, 8.

## 4. Two ways load multiplies

**Theoretical estimate, spread.** 300 checkouts fail in the same instant. They all retry once, one second later at the latest.

| Pause | Requests per 100 ms |
| --- | ---: |
| Exactly 1 second for all | 300 in one of them |
| Random between 0 and 1 second | About 30 on average, nearer 40 in the busiest |

The number of retries is the same. Only the shape differs.

![Two charts of 300 retries over one second. Without jitter all 300 fall in a single 100 millisecond slot. With a random pause each slot gets about 30, and the busiest about 40.](../figures/08-02-spread.svg "Theoretical estimate, 300 retries in slots of 100 ms. Both charts hold the same number of requests. The jittered slots are one possible draw.")

**Theoretical estimate, layers.** Retries at several levels multiply. The app, PulseShop's server and its payment library each make up to 3 attempts.

```text
app           3 attempts
  server      3 attempts for each   ->  9
    library   3 attempts for each   -> 27 calls to the payment service
```

One tap can become 27 calls, and only while the service is failing. Nobody wrote the number 27 anywhere. Three reasonable people each wrote a 3.

![A tree of attempts. One tap becomes 3 attempts by the app, 9 by the server and 27 calls from the payment library.](../figures/08-02-layers.svg "Each level tries 3 times. The bottom row is what the failing payment service receives for one tap: 27 calls.")

The repair is to retry at one level, usually the one that knows the deadline. The other levels report the failure upwards.

**Where the model breaks.** "About 30" assumes that the callers choose their pauses independently. Restarting 300 apps with the same fixed random seed would bring them back in step. (A **seed** is the starting value of a random number generator: same seed, same "random" numbers.) The estimate also ignores new checkouts, which continue to arrive during the pause.

## 5. Trade-offs and misconceptions

Long pauses protect the service and annoy the buyer. In front of a person, two quick attempts and an honest message are often better than one minute of silence. For a nightly job, minutes of patience cost nothing.

Limit the total as well. A **retry budget** allows retries only up to a share of normal traffic, for example 10%. When most requests fail, almost no retries are sent. That is the right moment to stop, because the fault is clearly not a single lost message.

| Failure | Does a retry help? |
| --- | --- |
| One lost message in thousands | Yes, and it is cheap |
| Service overloaded | Only if retries are few and spread out |
| Bug that fails for this input | Never |
| Outage of 20 minutes | Not within this buyer's deadline |

- **"Exponential backoff solves it" is half true.** Without jitter the crowd returns together, only later each time.
- **Backoff delays load and does not remove it.** If callers keep arriving faster than the service can work, only refusing helps. That is Chapter 07.
- **The library may retry already.** Check the default settings before you add your own loop.
- **A retry after "unknown" may repeat an effect.** Everything above reduces load. It does not prevent the double charge from Lesson 01. For that the receiver has to recognise the repeat, which is the next Lesson.

## 6. Knowledge Check

1. A request passes through four levels, and each makes up to 2 attempts. How many calls can reach the last service? What is the number if only the first level retries?
2. The payment service handles 100 calls per second and normally receives 80. During a fault each call is attempted 3 times. What arrives per second, and why might the service not recover even after the fault is gone?
3. A buyer's deadline is 10 seconds. Every attempt times out after 4 seconds without a reply, and the first two random pauses are 300 ms and 800 ms. Start an attempt only if its full 4 seconds fit. How many attempts fit, and what can you truthfully tell the buyer?

## 7. Micro-exercise

Write the retry rule for PulseShop's checkout when it calls the payment service. State which results are retried, the time limit per attempt, the pauses, the largest number of attempts and the overall deadline. Then calculate the longest time a buyer can wait and the most calls one tap can cause.

## 8. Feedback and correction

Send your rule and answers with `READY`. The instructor will switch the payment service off for 5 seconds with 300 buyers waiting and ask what arrives in the first second afterwards. Correct the rule if your answer considers only one buyer.
