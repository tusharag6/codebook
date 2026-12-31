---
sidebar_label: "05 · 2D matrix and peak search"
mdx:
  format: md
---

# Lesson 05 — 2D Matrix & Peak Element Search

> **Chapter 02** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A sensor panel is ordered across each row. Reading it as one list is safe only if row boundaries preserve order. Finding a local high point asks a different question from finding a named reading.

**Micro-exercise · 5 minutes** — Compare rows [1,9] and [2,10]. Write the flattened order. Then mark cells larger than their horizontal and vertical neighbours.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Not every binary search runs on a single flat sorted array:

- **Globally sorted matrix** (each row's first element > previous row's last): treat as a virtual 1D array of length `R * C` using `row = mid / C`, `col = mid % C` → `O(log(R * C))`.
- **Row-and-col sorted matrix** (not globally sorted): start at the **top-right corner** `(0, C - 1)`. Larger goes down (`++r`), smaller goes left (`--c`) → `O(R + C)`.
- **Peak Element** (unsorted array, adjacent elements unequal): compare `nums[mid]` with `nums[mid + 1]`. Rising slope (`nums[mid] < nums[mid + 1]`) guarantees a peak to the **right** (`l = mid + 1`); falling slope guarantees a peak at or to the **left** (`r = mid`).

![Two panels comparing flattened 1D index mapping on a 3 by 4 matrix and rising slope elimination for peak element.](../figures/02-05-matrix-peak-search.svg "On a peak search, always climb the uphill side because the boundary drops to negative infinity.")

## Common Traps

- Using `row = mid / R` instead of `mid / C` breaks every non-square matrix. Always divide and modulo by the **number of columns `C`**.
- Writing `while (l <= r)` in `findPeakElement` causes an out-of-bounds read at `nums[mid + 1]` when `mid == n - 1`.
- Starting staircase search at top-left `(0, 0)` fails because both down and right increase the value. Start at top-right or bottom-left.

## Knowledge Check

1. In a `3 x 5` matrix, what `(row, col)` does flattened index `mid = 11` map to?
2. Why is it impossible for `l = mid + 1` to step out of bounds inside `while (l < r)` in `findPeakElement`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
