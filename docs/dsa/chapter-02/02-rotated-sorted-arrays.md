---
sidebar_label: "02 · Rotated sorted arrays"
mdx:
  format: md
---

# Lesson 02 — Rotated Sorted Arrays

> **Chapter 02** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A sorted shelf was cut once and the pieces swapped. A comparison with the middle alone no longer tells you which side could hold the target. Look for a region whose order you can still trust.

**Micro-exercise · 5 minutes** — Mark the ordered region of 8,10,1,3,5. Repeat with 2,2,2,1,2 and explain the ambiguity.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

With distinct values, rotating a sorted array at an interior pivot breaks global order, **but at least one half around `mid` is always strictly sorted**.

- **Core invariant**:
  - If `nums[l] <= nums[mid]`, the left half `[l, mid]` is sorted.
  - Otherwise, the right half `[mid, r]` is sorted.
- Check whether `target` lies inside the **sorted** half's value range; keep that half if yes, otherwise discard it.
- **Duplicates variant (Rotated II)**: When `nums[l] == nums[mid] == nums[r]`, you cannot tell which half is sorted — shrink both ends (`++l; --r;`), which degrades worst-case time to `O(N)`.

![Rotated array 4, 5, 6, 7, 0, 1, 2 split at mid value 7 highlighting sorted left half 4 to 7 and unsorted right half 0 to 2.](../figures/02-02-rotated-array.svg "Only test target range against the guaranteed sorted half.")

## Common Traps

- Writing `nums[l] < nums[mid]` instead of `<=` breaks the two-element case (`l == mid`), wrongly jumping into the `else` branch.
- Forgetting the inclusive boundary `nums[l] <= target` or `target <= nums[r]` misses targets sitting at the endpoints.
- Assuming duplicates still give `O(log N)` worst case — `[1, 1, 1, 0, 1]` forces linear shrinking.

## Knowledge Check

1. On `[3, 1]`, `target = 1`, trace `l = 0, r = 1, mid = 0`. What goes wrong if you write `nums[l] < nums[mid]`?
2. On `[2, 5, 6, 0, 0, 1, 2]`, why can't `nums[l] <= nums[mid]` identify the sorted half when `l = 0, mid = 3, r = 6`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
