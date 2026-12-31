---
sidebar_label: "03 · Validation and staleness"
mdx:
  format: md
---

# Lesson 03 — What happens when a copy gets old?

> **Chapter 04** · **Phase 1 (Learn-First Gate)** · **Estimated time**: 35 min

## 1. PulseShop incident

A public sizing chart rarely changes. Every 60 seconds an edge asks the origin about it, yet the origin often sends no chart bytes back. Shoppers still see a full chart. Then the origin goes down for five minutes. Some pages keep working and others show an error. How can all of that be correct?

## 2. Why a stale copy still has value

Lesson 02 gave each stored copy an age and a lifetime. When the age reaches the lifetime, the copy is stale. The easy answer is to throw it away and download it again. That wastes a transfer whenever nothing changed, which for a sizing chart is almost always.

It is like a friend asking "has the menu changed since Tuesday?". Answering "no" is much quicker than reading out the whole menu again.

Two questions are left. Can the cache confirm the old copy cheaply? And if it cannot reach the origin to ask, may it use the old copy anyway?

## 3. Asking “has this changed?”

### A label for each version

An **entity tag**, sent in the `ETag` header, is a label the origin attaches to one version of a response, such as `"chart-8"`. When the content changes, the label changes. The cache only compares labels and never reads meaning into them (the label is **opaque**). It does not have to be a time or a checksum (a short number computed from the file's bytes).

### The conversation

**Validation** is asking the origin whether a stored copy still applies.

1. The first time, the origin answers `200 OK` with the body and `ETag: "chart-8"`. The cache stores both.
2. The copy becomes stale.
3. The cache asks again and adds `If-None-Match: "chart-8"`. In words: "send it only if it is no longer this version".
4. **Unchanged:** the origin answers **`304 Not Modified`**, with updated headers and no body. The cache keeps its stored body, updates the stored headers and works out a new lifetime.
5. **Changed:** the origin answers `200` with the new body and a new label.

Four instructions in `Cache-Control` decide when this must happen. Their names are easy to confuse.

| Response directive | What it means |
| --- | --- |
| `no-cache` | You may store it. Validate before **every** reuse. |
| `no-store` | Do not store it at all. Copies stored earlier are not erased. |
| `private` | A shared cache must not store it. One user's browser may. |
| `must-revalidate` | Reuse it freely while fresh. Once stale, validate first, even during an outage. |

### The same four, as situations

- A news front page that must never be shown unchecked: `no-cache`. Each view still costs a trip to ask, but often a tiny `304` instead of the whole page.
- A bank statement that should not be written to any cache: `no-store`.
- Your own order history, fine to keep in your browser but never in a shared edge: `private`.
- A file that may be reused while fresh but must never be shown expired: `must-revalidate`.

## 4. Follow the chart through validation

At age 60, an ordinary shopper request reaches an edge that holds the chart.

![The shopper asks the edge for the size chart. The edge asks the origin with If-None-Match chart-8. The origin answers 304 Not Modified with updated headers and no chart body. The edge returns 200 OK with the chart body from its own storage.](../figures/04-03-validation.svg "The origin only confirms the label and sends updated headers. The chart itself never leaves the edge.")

Two separate conversations happen here. The edge talks to the origin ("still chart-8?"). The shopper talks to the edge ("give me the chart"). Each has its own status code.

**Theoretical estimate.** Take a chart of 40 kB, a `304` of 0.3 kB and an edge-to-origin round trip of 80 ms. Ignore server work and the time needed to push the bytes down the line.

```text
full download   40 kB
validation      0.3 kB
saved           40 − 0.3 = 39.7 kB
```

Validation saves about 39.7 kB. Both ways still cost one 80 ms round trip. In this model sending bytes takes no time, so they finish together; on a slow link the smaller answer would also finish sooner. A fresh copy would have saved both.

The shopper receives `200`, not `304`, because the shopper never sent a label. A browser that holds the same version can send its own conditional request and receive a `304` itself.

## 5. Trade-offs and misconceptions

### When the origin is down

If the origin cannot answer, a cache may serve a stale copy only when the rules allow it. Two optional instructions give limited permission.

| Extension | What it permits | Price |
| --- | --- | --- |
| `stale-while-revalidate=30` | For up to 30 seconds after expiry, answer from the old copy while refreshing it in the background. | Some shoppers see old content while the origin is healthy. |
| `stale-if-error=600` | For up to 600 seconds after expiry, answer from the old copy if the origin fails. | The page stays up but may be wrong. |

For the first extension, a timeline with `max-age=60, stale-while-revalidate=30`:

| Age of the copy | What the cache does |
| --- | --- |
| Under 60 s | Fresh. Answer from the copy. |
| 60 to 90 s | Answer from the old copy at once, and ask the origin in the background. |
| Over 90 s | The permission is over. Ask the origin first, then answer. |

That explains the incident. Pages with `stale-if-error` kept working. Pages with `must-revalidate` could not, by design.

- **“`no-cache` means do not cache.”** It allows storage and requires a check. `no-store` is the one that forbids storage.
- **“A zero lifetime deletes the copy.”** The copy can stay in storage and be validated later.
- **“An `s-maxage` response can be served stale if the origin is down.”** A shared cache must validate it successfully first, as with `must-revalidate`.
- **“Every CDN follows the same rules.”** Support for the two extensions differs, and a provider setting can take priority. Check yours.

A stale sizing chart is usually harmless. Before you grant either permission, ask what a stale price or stock count would cost.

## 6. Knowledge Check

1. Why could the edge record a `304` while a first-time visitor records a `200` for the same request?
2. A team wants to keep the bytes locally but confirm them before every reuse. Which directive fits, and what cost remains on each request?
3. The origin is down for four minutes. One response has `max-age=60, stale-if-error=600` and another has `max-age=60, must-revalidate`. Both copies were stored just before the outage began. What does a shopper get for each at minute three, assuming the cache supports the extension?

## 7. Micro-exercise

Sketch three requests for the chart at an edge: one while the copy is fresh, one when it is stale and the label still matches, and one when it is stale and the origin has a new version. For each, mark which link carries the chart body and how many round trips the edge makes to the origin.

## 8. Feedback and correction

Send the three sketches and `READY`; the instructor will ask you to justify each arrow using the request, the response status and what each cache knew at that moment. Evidence for this Lesson
