---
sidebar_label: "03 · Token bucket"
mdx:
  format: md
---

# Lesson 03 — A bucket that forgives short bursts

> **Chapter 07** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

PulseShop now allows 2 partner requests per second, counted in one-second windows. An honest partner complains. Its warehouse screen loads four things at once, twice a minute, and half of them are refused. That partner uses about 8 requests per minute. Another partner sends exactly 2 every second all day and is never refused. The limiter punishes the lighter user.

## 2. Why separate the burst from the average?

Think of arcade tokens. A machine drops one into your cup every half second, and the cup holds four. Each game costs one. If you wait a while, you can play four games in a row. If you play without pausing, you can play only as fast as tokens drop.

A single number answers two questions at once: how much may a caller use over time, and how much at one moment? Real traffic is uneven, because one opened page sends several requests together. If the short limit is strict enough to hold the average down, it blocks normal behaviour. If it is loose enough for a page load, it allows too much all day.

You want two numbers. One bounds the long-term rate. The other bounds the burst.

## 3. Tokens, capacity and refill

Imagine a bucket for each caller. It holds at most a fixed number of **tokens**, called its **capacity**. New tokens arrive at a steady **refill rate**. A request must pay with a token. If there are not enough, it is refused and takes nothing. A full bucket gains nothing, so the wait for the next token begins when a request spends from a full bucket.

- **Capacity** is the largest burst after a quiet period.
- **Refill rate** is the speed a busy caller settles down to.

These two give a firm bound. In any stretch of time, start included and end not, the tokens spent are at most the capacity plus what arrived in that stretch. For capacity `b` and rate `r` over `t` seconds, that is `b + r × t`. This is a ceiling that is never exceeded; because tokens are whole and the end of the stretch is left out, what a caller can actually reach may be lower. Check with arrival times. There is no boundary where the count jumps back, so nobody gains by waiting for the full minute.

Requests need not cost the same. A product lookup can cost 1 token and a full export 20. This **weighted cost** brings the limit closer to the real work. It needs an estimate before the work is done.

Nothing needs to drop tokens on a timer. When a request arrives, the limiter can work out how many tokens *would have* arrived since it last looked, add them up to the capacity, and then decide. An empty bucket left alone for an hour is simply full again.

## 4. Four tokens, one every 500 ms

**Illustrative trace.** Capacity is 4. One token arrives every 500 ms, so the long-term rate is 2 per second. The bucket starts full, and every request costs 1.

| Time (ms) | Request | Tokens before | Decision | Tokens after |
| ---: | --- | ---: | --- | ---: |
| 0 | four together | 4 | all four allowed | 0 |
| 0 | a fifth | 0 | refused, come back in 500 ms | 0 |
| 700 | one | 1 | allowed | 0 |
| 900 | one | 0 | refused, come back in 100 ms | 0 |
| 1,000 | one | 1 | allowed | 0 |
| 3,000 | none | 4 | full again | 4 |
| 3,200 | one | 4 | allowed, next token at 3,700 | 3 |

Look at 700 ms. One token arrived at 500 ms, and 200 ms of the next one had already passed. That progress is not lost. The next token arrives at 1,000 ms.

![Step chart of tokens over four seconds. Four requests empty the bucket at 0. A token arrives at 500 and is spent at 700. Another arrives at 1,000 and is spent at once. Then one token arrives every 500 milliseconds until the bucket is full at 3,000. One is spent at 3,200 and replaced at 3,700.](../figures/07-03-bucket.svg "Every step up is a token arriving. Every drop is a request paying. While the bucket is empty, a request is refused.")

At 3,200 ms the bucket had been full since 3,000. A full bucket collects no progress, so the 500 ms start at this request. The next token arrives at 3,700 and not at 3,500.

The warehouse screen from the incident now works. It spends 4 tokens at once and has them back after 2 seconds. A partner that sends 900 per second gets 4 at once and then 2 per second.

**Theoretical estimate.** Over one minute this bucket can never allow more than the ceiling of 4 + 2 × 60 = 124 requests. A limit of 120 per one-minute window has the same rate, yet it lets up to 240 pass within about two seconds around a boundary.

**Where the model breaks.** The bound is per caller. If 1,000 partners have full buckets when a sale starts, 4,000 requests may arrive in the same instant. Choose the capacity with the number of callers in mind.

Reading the table: "tokens before" counts whole tokens available at that moment. Between rows, tokens keep arriving at one per 500 ms until the bucket holds 4.

The two times that surprise people are 700 ms (part of the next token was already earned) and 3,200 ms (a full bucket had stopped earning).

## 5. Trade-offs and misconceptions

The token bucket stores a little more than a counter per key and needs careful time arithmetic.

A related rule is the **leaky bucket**. In its queue form, requests wait in line and leave at a constant speed. The work behind it sees an even flow, and the caller pays with waiting time. The request limit of the NGINX web server works this way. It can delay excess requests or refuse them, depending on its settings.

| Your need | Consider |
| --- | --- |
| A quota on an invoice, such as 10,000 per month | Fixed window |
| Screens that load several things together | Token bucket |
| A supplier that breaks above 5 calls per second | A queue that releases calls evenly |

- **A token bucket does not smooth traffic.** It permits the whole burst at once. Only a queue delays it.
- **It does not limit how many run together.** Two requests per second that each take 60 seconds become 120 in progress. That needs a separate **concurrency limit**.
- **Some costs never fit.** A request that costs more than the capacity can never succeed, so do not tell its caller to wait.

## 6. Knowledge Check

1. Capacity is 10 and one token arrives every 200 ms. At time 0 a caller spends all 10 tokens of a full bucket. When can its next request costing 3 succeed? How many tokens could it spend after that first burst and strictly before 4,000 ms?
2. A partner calls every 400 ms with capacity 1 and one token per 500 ms. Give the decisions for the first five calls, starting full at time 0.
3. Capacity is 20 and one token arrives every 100 ms. Search takes 5 ms of database time and export 1,000 ms. Both cost 1 token. How much database time can one caller start at once, and how would you change the costs?

## 7. Micro-exercise

Choose a capacity and a refill rate for the warehouse partner and for a price robot that reads 6,000 products once every night. State the worst burst from both together. Then say whether one pair of numbers could serve them both, and what you would give up.

## 8. Feedback and correction

Send your numbers and answers with `READY`. The instructor will pick a moment at which both callers are at their worst and ask what the database receives. Correct your numbers if you checked only the long-term rate.
