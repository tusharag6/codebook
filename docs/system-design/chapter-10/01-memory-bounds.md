---
mdx:
  format: md
---

# Lesson 01 — How can a cache with expiry run out of space?

> **Chapter 10** · **Phase 1** · **Estimated time**: 15 min

## 1. PulseShop incident

A search crawler starts visiting every PulseShop product in order. Each visit adds one public product card to a cache. The team set a one-minute TTL, yet memory pressure appears before the first minute ends. A popular card vanishes from the cache well before its deadline.

You have two reports to reconcile. One describes how long a copy is eligible for reuse. The other describes how many copies the machine can afford to keep.

## 2. Why a deadline cannot promise free space

The TTL from Chapter 09 limits the age of one copy. It does not limit how many other copies arrive while that one is still valid. If the cache accepts every fill, a short burst can use more memory than the machine has. An expired copy may even keep its space until something cleans it up.

So a cache needs a second rule, one about space. **Eviction** means throwing out a stored item to make room. An **admission policy** decides whether a new item gets in at all. A full cache can evict something, turn the new item away or answer with an error. Products differ, so look up what yours does. For a product card, a refused fill is no disaster. The shopper still gets the answer that came from the origin.

## 3. Work out what has to fit

An item that is in the cache now is a **resident**. It needs more room than its text. Count three parts:

- the **payload**, the useful value, such as the card text
- the key
- the **metadata**, facts for managing the copy, such as its deadline

Memory is often handed out in fixed chunks, so part of the last chunk can stay empty as well.

You can limit a cache in two ways. A **count limit** says “at most 3,000 cards”. It is simple, and it works when all items are about the same size. A **weight limit** gives every item a cost, usually its bytes, and limits the sum. It copes with different sizes, but it is only as good as the estimate behind it.

How big does the cache have to be? Not as big as the catalog. The **working set** is the group of items that are needed during some period, for example one minute. If shoppers keep returning to the same 200 products, a small cache serves them well, even with a million products in the database.

## 4. Budget a minute of first visits

**Theoretical estimate.** Use synthetic fixed sizes. One KiB is 1,024 bytes and one MiB is 1,024 KiB. Assume one empty process with a 16 MiB budget, including a 4 MiB reserve for activity outside the entries. Each distinct fill costs exactly 3 KiB for the value plus 1 KiB for its key and management. Ignore further waste and cleanup delays.

| Quantity | Calculation |
| --- | --- |
| Space available to entries | 12 × 1,024 = 12,288 KiB |
| Maximum resident count | 12,288 / 4 = 3,072 cards |
| New distinct cards per second | 80 |
| Time to consume that space at a steady rate | 3,072 / 80 = 38.4 s |
| Candidates over 60 s | 80 × 60 = 4,800 cards |

Imagine a smooth stream with the first arrival just after time zero. The next admission after 3,072 cards needs a decision even though the first deadline is still more than 20 s away. If the same 80 requests each second revisited just eight fixed cards, the number of new residents would differ sharply. Use the rate of distinct admissions when predicting growth.

![Line chart over one minute. 4,800 different cards arrive. The cache holds at most 3,072, and that limit is reached after 38.4 seconds.](../figures/10-01-fill.svg "Theoretical estimate. Where the lines part, every new card needs a decision, and no card is a minute old yet.")

Now one team adds photos to cards. A single new 12 KiB entry could displace three 4 KiB entries under a full byte budget. A one-for-one replacement would break that budget. If a candidate alone exceeds the entire budget, removing every resident still cannot make it fit.

## 5. Trade-offs and misconceptions

- **A limit on entries is not a limit on the process.** Network buffers, temporary copies and memory kept for later come on top. Find out what your product’s limit counts, and measure the whole process separately.
- **Many evictions can be harmless.** A crawler brings in thousands of cards that nobody wants again. Losing those costs nothing. Losing a bestseller does. Compare the misses of returning shoppers before and during the crawl.
- **Count two kinds of removal apart.** “Its time was up” and “we needed the room” call for different repairs.

## 6. Knowledge Check

1. If arrivals fell to 40 distinct cards per second, would the first minute require eviction? Show your units.
2. If each payload doubles while metadata stays fixed, how many whole cards fit?
3. Give two reasons process memory might stay high after the number of usable entries drops.

## 7. Micro-exercise

**Optional.** Sketch two ten-second streams of 100 lookups per second with a 50-entry limit and no expiry. Give them the same request count and different numbers of distinct names. Assume all misses are admitted. Mark the first forced eviction in each stream or explain why none occurs.

## 8. Feedback and correction

Send your calculations with `READY`, and both streams if you drew them. The instructor will check byte units, the scope of the reserve and the distinction between requests and admissions. Revisit any claim that a lifetime alone bounds memory without an arrival bound.
