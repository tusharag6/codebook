---
sidebar_label: "04 · Partition median two arrays"
mdx:
  format: md
---

# Lesson 04 — Partition Cut: Median of Two Sorted Arrays

> **Chapter 02** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

Two sorted feeds need a middle reading without copying every reading. Imagine cutting each feed so the combined left side holds exactly half. Correct counts alone can still put a large value on the wrong side.

**Micro-exercise · 5 minutes** — For [1,7] and [2,3,5,8], draw two different pairs of cuts with three readings on the left. Check both borders.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Merging two sorted arrays takes `O(N + M)`. To find the **median** (or **k-th smallest**) in `O(log min(N, M))`, binary search **how many elements `i` to take from the shorter array `A`** into the left half.

- Total elements in left half: `half = (n + m + 1) / 2`.
- Taking `i` from `A` forces taking `j = half - i` from `B`.
- The numbers immediately before the cuts are `l1` in A and `l2` in B. The first numbers after them are `r1` and `r2` respectively.
- **Valid cut invariant**: `max(l1, l2) <= min(r1, r2)` — since `A` and `B` are already sorted, this reduces to `l1 <= r2 && l2 <= r1`.
- Use `INT_MIN` / `INT_MAX` sentinels when a cut sits at index `0` or the array's end.

![Two sorted arrays A and B with vertical partition cut creating left halves l1, l2 and right halves r1, r2.](../figures/02-04-median-partition.svg "Cut is valid exactly when l1 is at most r2 and l2 is at most r1.")

## Common Traps

- Searching on the **longer** array can make `j = half - i` negative or exceed `b.size()`. Always swap so `a.size() <= b.size()`.
- Computing `(std::max(l1, l2) + std::min(r1, r2)) / 2.0` in `int` before casting to `double` overflows near `INT_MAX`.
- For **K-th Element of Two Sorted Arrays**, clamp `l = max(0, k - m)` and `r = min(k, n)` so `j = k - i` stays in `[0, m]`.

## Knowledge Check

1. On `A = [1, 3]`, `B = [2, 4, 5]`, what is `half`? If `i = 1`, what are `j, l1, r1, l2, r2`?
2. Why do we check `l1 > r2` to move `r = i - 1` instead of `l = i + 1`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
