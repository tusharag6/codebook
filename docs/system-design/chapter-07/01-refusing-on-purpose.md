---
sidebar_label: "01 · Refusing on purpose"
mdx:
  format: md
---

# Lesson 01 — Refusing on purpose

> **Chapter 07** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

A partner ships a bug. Its stock checker starts 900 requests a second without waiting for earlier answers, so many run at once. PulseShop has one shared pool of 20 database connections, and the partner's queries fill it. Buyers wait at checkout behind a machine that ignores every reply. Two more app servers change nothing, because the pool is still full.

## 2. Why refuse a request you could serve?

A nightclub with a doorman is a fair picture. The room holds only so many. Letting everyone in makes it unusable for all, so the doorman turns some away. A polite "come back in ten minutes" is better than a crush.

You saw in Chapter 03 how a full pool makes everybody wait. Capacity is shared, so one caller's extra traffic becomes another caller's waiting time. A **rate limiter** decides, before the expensive work starts, whether a caller has used up its allowance for now. It gives up some work on purpose to protect the rest.

It serves three needs, and each wants a different number:

- **Fairness.** One caller cannot take everybody's share.
- **Protection.** Total work stays below what the database can carry.
- **Abuse.** Guessing passwords or copying the whole catalogue becomes slow.

## 3. Whose allowance is spent?

Every limiter needs a **key**, the value that says whose allowance a request uses. If the key is `partner-17`, all requests of partner 17 share one allowance, whichever machine they come from.

| Key | Works for | Goes wrong when |
| --- | --- | --- |
| API key or account | Known partners and signed-in buyers | The caller has not signed in yet |
| Network address (IP) | Visitors you cannot identify | An office or a mobile network puts thousands of people behind one address |
| Account being signed in to | Password guessing against one person | Somebody blocks that person by failing on purpose |

A **proxy** is a server in front of yours that passes requests on (Chapter 05).

Never take the key from text the caller can freely write. The header `X-Forwarded-For` lists the addresses a request passed through:

```text
X-Forwarded-For: 10.9.8.7, 203.0.113.50
                 ^ written by the caller, may be a lie
                           ^ added by PulseShop's own proxy
```

A caller that invents a new first address for every request looks like a new visitor each time. Use only the part added by a proxy you run. First check that the connection itself came from a proxy you trust; if it did not, ignore the header completely. If it did, read from the right, skip addresses that belong to your own proxies, and take the first one that does not.

The refusal is part of the contract. HTTP has status **429 Too Many Requests** for it, and `Retry-After` can say how many seconds to wait:

```text
429 Too Many Requests
Retry-After: 3
```

If you leave the wait out, callers guess, and many guess zero.

In the example header, `10.9.8.7` is whatever the caller chose to write. `203.0.113.50` is what your own proxy saw on the connection and appended. Only the second can be believed, because you control who wrote it.

## 4. The pool, with and without a limit

**Theoretical estimate.** One query holds a connection for 25 ms. Twenty connections can then finish at most 20 ÷ 0.025 = 800 queries per second. Buyers need 150. The rest is invented traffic.

| | Partner sends | Of that, reaches the pool | Buyers send | Total work | Pool |
| --- | ---: | ---: | ---: | ---: | --- |
| No limit | 900/s | 900/s | 150/s | 1,050/s | Over 800. The queue grows by at least 250 each second. |
| 50/s per partner | 900/s | 50/s | 150/s | 200/s | A quarter in use |

The 850 refused requests still cost something. The server has to receive each one, find its key and check the allowance. That is cheap next to a 25 ms query, but it is not free.

![Bar chart of queries reaching the pool each second. Without a limit, 150 from buyers and 900 from the partner add up to 1,050, over the pool's 800. With a limit of 50 per partner the total is 200.](../figures/07-01-pool.svg "Theoretical estimate. Blue is buyers, orange is the partner. The limit cuts only the orange part.")

**Where the model breaks.** The limit is per partner. If 40 partners each send 50 per second, the total is 2,000 per second, and every one of them is within its allowance. A per-caller limit does not cap the sum. Refusing work because the whole service is near its capacity is called **load shedding**. It looks at the server's state now, while a rate limit looks at what one caller did. A busy service often needs both.

Where 800 comes from, one step at a time:

```text
one connection:   1 s ÷ 0.025 s  = 40 queries per second
20 connections:   20 × 40        = 800 queries per second
```

With no limit, 1,050 arrive each second and only 800 can leave, so once the pool is full at least 250 more wait every second (assuming none give up or are refused). A queue that grows every second never gets shorter until the traffic drops.

## 5. Trade-offs and misconceptions

A low limit protects better and hurts honest callers sooner. A high limit is comfortable until the day several callers use it. The right number comes from the resource you protect, divided among the callers you expect, with room to spare.

Where the check happens matters as well. At the proxy, a refusal costs almost nothing, but the proxy knows only addresses and headers. Inside the application you know the account and the kind of work, and you have already spent some effort. Many services do both, with a coarse limit in front and a precise one behind it.

- **A limit is not authentication.** It slows a caller down. It never decides whether that caller may see the data.
- **A refusal is not a server failure.** Count 429 apart from 500, or an alarm will ring each time the limiter does its job.
- **Limits age.** A number that was generous last year may block your best partner today. Record who chose it and which measurement it came from.
- **A new limit can surprise you.** Run it first in a mode that only records who would have been refused.
- **Some work should go last.** Refuse catalogue exports before you refuse payments. That needs a decision about importance, made before the incident.

## 6. Knowledge Check

1. Queries become slower during a sale and hold a connection for 40 ms. How many partners can use their full 50 requests per second while buyers still get their 150?
2. PulseShop limits sign-in attempts by network address only. Name one innocent group that gets blocked and one attack that gets through.
3. A partner receives 429 and answers with an immediate retry, forever. What does your limiter still pay, and what could you do about it at a different place?

## 7. Micro-exercise

Choose a key and a limit per second for three PulseShop operations: searching products, signing in and creating orders through the partner API. For each, name the resource you protect and one legitimate caller your number could hurt. Then write the full response a refused partner receives.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will act as one of the callers you might hurt and ask for an exception. Correct the key or the number if your only reply is that everybody gets the same limit.
