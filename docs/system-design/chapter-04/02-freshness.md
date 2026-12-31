---
sidebar_label: "02 · Freshness"
mdx:
  format: md
---

# Lesson 02 — How long may a copy be reused?

> **Chapter 04** · **Phase 1 (Learn-First Gate)** · **Estimated time**: 35 min

## 1. PulseShop incident

PulseShop sets a one-minute limit on its sizing chart so that edits appear quickly. A shopper opens the chart again 15 seconds after an edit and still sees the old one, on an ordinary visit that does not force a check. A colleague in another country sees the new one. Nobody broke the limit. Where did the time go?

## 2. Why storage and freshness are separate

A cached copy is a photograph of the chart at one moment. The chart can change afterwards, and the photograph does not.

So every copy raises a question: how old may it be and still be shown? Compare milk in a fridge: owning the carton is one thing, being within its date is another.

A cache needs two different permissions. One lets it **store** a response. The other lets it **reuse** that stored copy for a later request. Having a copy on disk does not mean that the cache may hand it out.

Reuse depends on **age**: the number of seconds since the origin produced or confirmed the response. A **fresh** copy is younger than its allowed lifetime. A **stale** copy has reached or passed it. A stale copy is not automatically deleted, and Lesson 03 covers what a cache can still do with one.

If a response says nothing about its lifetime, that does not mean “never reuse.” A cache may guess a lifetime, which is called **heuristic freshness**, and a CDN may apply a default of its own. So state the policy you want on every response.

## 3. Two caches, two lifetimes

A **private cache** belongs to one user, typically inside the browser. A **shared cache**, such as a CDN edge, serves many users. The origin can give each a different rule in the same response.

```http
HTTP/1.1 200 OK
Cache-Control: public, max-age=15, s-maxage=60
Age: 12
```

These are **headers**, the `Name: value` lines of an HTTP message (Chapter 02, Lesson 04). Assume an ordinary successful public `GET` (a request to read) and caches that follow the standard.

- `Cache-Control` carries the caching instructions, separated by commas.
- `public` says that a shared cache may store the response. Use it only for content that anyone may see.
- `max-age=15` sets a lifetime of 15 seconds. The browser uses this value.
- `s-maxage=60` replaces `max-age` for shared caches only. The edge uses 60. Once this copy is stale, the edge must check with the origin before reusing it.
- `Age: 12` was added by a cache on the path. It estimates that 12 seconds have already passed since the origin produced or confirmed this response.

Real caches also use `Date`, the time the origin produced the response, to work out age. This Lesson uses `Age` only.

The age is the part people forget. A lifetime starts when the origin produces the response, not when your browser receives it. Each cache must subtract the time that has already been used.

### The one rule to remember

```text
seconds of freshness left = lifetime − age
```

If the result is zero or less, the copy is stale. The lifetime depends on **which cache is asking**. The age is a property of the copy.

## 4. Follow one copy through both caches

**Theoretical example.** Assume that clocks agree and transfers take no time. The origin produces the chart at second 0, and an edge stores it immediately.

| Second | What happens | Age | Browser may reuse until | Edge may reuse until |
| ---: | --- | ---: | ---: | ---: |
| 0 | The edge stores the chart | 0 | — | 60 |
| 5 | The chart is edited at the origin | — | — | 60 |
| 12 | A shopper's browser gets the copy from the edge | 12 | 15 | 60 |
| 14 | The same shopper opens the chart again | 14 | 15 | 60 |
| 20 | The shopper opens it again | 20 | expired at 15 | 60 |

Read it one row at a time.

- **Second 0:** the edge has a brand-new copy. It may reuse it until second 60.
- **Second 5:** the origin's chart changes. The edge is not told. Nothing pushes changes to caches.
- **Second 12:** the edge sends its copy to a browser, with `Age: 12`.

At second 12 the browser receives a copy with only 15 − 12 = **3 seconds** left. At second 14 it answers from its own disk without contacting anyone.

At second 20 the browser's copy is stale, so it contacts the edge. The edge's copy is still fresh, so the edge answers with it. The shopper again sees the chart from before the edit. Both caches followed their rules.

![The chart changes at the origin at second 5. The edge holds the old chart and may reuse it until second 60. The browser receives its copy at second 12, may reuse it until 15, and asks the edge again at 20.](../figures/04-02-two-lifetimes.svg "The browser’s copy arrives already 12 seconds old, so only the narrow orange box is left. At second 20 the edge hands out the old chart again.")

### Where the time went

The "one-minute limit" means nobody gets a copy older than about a minute. It never meant "everyone sees the edit at once". A reload at 20 seconds, which is 15 after the edit, can still be well inside the minute. The colleague in another country used a different edge, which held no old copy.

The oldest thing an online shopper can see in this model is a copy just under 60 seconds old, because no hop is allowed to restart the clock. If the browser wrongly gave each copy a new 15 seconds on arrival, the worst case would become 60 + 15 = 75.

## 5. Trade-offs and misconceptions

- **“A short lifetime makes updates instant.”** It bounds how old a copy can get. Somebody can still receive a copy that is almost that old.
- **“`max-age` counts from when I downloaded it.”** It counts from the origin. A copy can arrive already stale.
- **“The browser follows `s-maxage`.”** Only shared caches use it.
- **“A longer lifetime is only a performance setting.”** It is also a promise to show content that old. For a sizing chart, a minute is harmless. For a price at the moment of payment, it may not be.
- **“The edge is one cache.”** It is many sites, each with its own copies. Two shoppers in different countries can see different versions at the same second, which is what happened in the incident.

### The price of a short lifetime

A shorter lifetime sends more requests to the origin. With one popular chart, one edge site and a steady flow of requests, a 60-second lifetime means about one refill a minute. A 5-second lifetime means about twelve. Choose the longest age that is acceptable for this content, then check that the origin can carry the refills.

## 6. Knowledge Check

1. A response arrives with `Age: 18`, `max-age=20` and `s-maxage=45`. How many seconds of freshness remain in a browser, and how many in another shared cache that receives the same response?
2. In the table, a second shopper with an empty browser cache asks the same edge at second 59 and reloads at second 61. Which cache may answer each request, and who must be contacted at second 61?
3. A teammate wants edits visible within 30 seconds and proposes `max-age=30, s-maxage=30`. Is the promise kept if each cache respects `Age`? What breaks if a browser wrongly treats an old response as age zero when it receives it?

## 7. Micro-exercise

Use the `Cache-Control` settings from section 3: the origin creates the response at second 0, the edge stores it at once with age zero and three shoppers with empty caches receive it at seconds 3, 14 and 40. For each one, write how long the browser may reuse the copy. Then choose lifetimes for the store's opening hours page and for its list of today's offers, and give one sentence of reasoning for each.

## 8. Feedback and correction

Send your answers and `READY`. If any cache in your answer starts a full new lifetime because bytes crossed the network, recompute it from the age it received. Evidence for this Lesson
