---
sidebar_label: "02 · Prefix sums and hashmap"
mdx:
  format: md
---

# Lesson 02 — Prefix Sums & Subarray Sum Hashmap

> **Chapter 01** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A ledger contains deposits and refunds. Adding each possible interval from scratch repeats the same work. Picture a balance at every gap between entries. Subtracting two balances cancels everything before the first gap.

**Micro-exercise · 5 minutes** — Mark all gaps in 4,-4,4,0. Circle pairs of distinct gaps with the same balance. What information would a set lose?

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

For a **contiguous subarray** (neighbouring elements), a negative value can bring an excessive sum back down. Shrinking as soon as the sum is too high can discard a valid start. Fixed-length windows still work because their boundaries depend on length.

- `sum(l..r) = pref[r+1] - pref[l]`.
- Want `sum(l..r) == k`? Count how many earlier prefixes equal `curPref - k`.
- **Seed `freq[0] = 1`** so subarrays starting at index `0` are counted.

![Array 2, -1, 3, 2, -2 with prefix sums 0, 2, 1, 4, 6, 4 highlighting subarray 3, 2 summing to 5.](../figures/01-02-prefix-hashmap.svg "At pref = 6, looking up 6 - 5 = 1 finds the earlier prefix before [3, 2].")

*Cross-link: For 1D/2D static range queries and difference arrays in timed contests, see [CP Chapter 05 — Prefix Sums](../../cp/chapter-05/01-prefix-sums.md).*

## Common Traps

- Forgetting `freq[0] = 1` misses every subarray starting at index `0`.
- Storing `pref` as `int` can overflow when `N <= 10^5` and `|x| <= 10^9`.
- Using `freq[pref - k]` directly creates missing entries with zero counts. This can increase memory use without changing the count.

## Knowledge Check

1. For **Longest** Subarray with Sum K (with negatives), should you overwrite `firstIdx[pref]` or keep the earliest index?
2. Give a counterexample to shrinking whenever the sum exceeds the target. Why does it leave fixed-length windows unaffected?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
