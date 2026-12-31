---
sidebar_label: "01 · Binary search and bounds"
mdx:
  format: md
---

# Lesson 01 — Binary Search & Bounds Invariant

> **Chapter 02** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A sorted price board has several entries at the discount threshold. Finding any one match leaves the first eligible price unknown. Draw the gaps, including both outer gaps, before choosing a range convention.

**Micro-exercise · 5 minutes** — Trace a threshold of 5 on [], [5], [4,5,5]. Mark the remaining candidates after every comparison.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Whenever a search space is **sorted** (or splits cleanly into `false` followed by `true`), discard half the remaining candidates on every probe to get `O(log N)`.

- **Exact match (`[l, r]`)**: loop `while (l <= r)`. Search space is empty when `l > r`.
- **First position `>= target` (`lower_bound`, `[l, r)`)**: initialize `l = 0, r = n`. Loop `while (l < r)`. If `nums[mid] >= target`, keep `mid` (`r = mid`); else discard `mid` (`l = mid + 1`). When the loop ends, `l == r` is the exact insertion index.

![Sorted array 2, 4, 4, 7, 9 showing half-open l and r narrowing to first index greater than or equal to 4.](../figures/02-01-bs-bounds.svg "Keeping r = mid never discards the first valid index, so l converges to 1.")

## Common Traps

- Computing `(l + r) / 2` in 32-bit `int` overflows when `l + r > INT_MAX` — use `l + (r - l) / 2` (or `long long`).
- Initializing `r = n - 1` for `lower_bound` makes it impossible to return `n` when every element is smaller than `target`.
- Writing `r = mid - 1` when `nums[mid] >= target` skips the exact answer if `mid` was the first occurrence.

## Knowledge Check

1. On `nums = [2, 4, 4, 7, 9]`, what index does `lowerBound(nums, 4)` return? What about `lowerBound(nums, 10)`?
2. How do you compute the number of occurrences of `x` in a sorted `vector` using `std::lower_bound` and `std::upper_bound`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
