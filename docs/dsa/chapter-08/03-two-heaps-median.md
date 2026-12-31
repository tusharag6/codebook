---
sidebar_label: "03 · Two heaps median"
mdx:
  format: md
---

# Lesson 03 — Two Heaps for Running Median

> **Chapter 08** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A hospital reports the middle wait after each arrival. One extreme tells little about the middle. Draw a boundary separating shorter and longer waits and count both sides.

**Micro-exercise · 5 minutes** — Insert 9,1,7,3,3. Mark the middle after each addition. Describe the empty state and the even-size rule.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

To query the **median** dynamically as numbers arrive one by one, split the stream into two balanced halves:

- **`lo` (max-heap)**: holds the smaller half of elements; `lo.top()` is the largest element in the lower half.
- **`hi` (min-heap)**: holds the larger half of elements; `hi.top()` is the smallest element in the upper half.
- **Two invariants after every `add_num(x)`**:
  1. Order: `lo.top() <= hi.top()` (whenever `hi` is non-empty).
  2. Size balance: `lo.size() == hi.size()` or `lo.size() == hi.size() + 1`.

![Two heaps diagram showing lower half max-heap lo and upper half min-heap hi meeting at the median boundary.](../figures/08-03-two-heaps-median.svg "Always route through lo then move lo.top() to hi, then rebalance if hi outgrows lo.")

## Common Traps

- Computing `(lo.top() + hi.top()) / 2.0` in 32-bit `int` before dividing overflows when both values are near `INT_MAX`. Cast to `double` **before** adding.
- Writing `if (x <= lo.top())` without checking `!lo.empty()` crashes on the first element. Routing unconditionally (`lo -> hi -> rebalance`) avoids that branch completely!
- Leaving `hi.size() > lo.size()` breaks `find_median()`'s odd-count assumption.

## Knowledge Check

1. Trace `lo` and `hi` after inserting `5, 2, 10, 4` using the unconditional `lo -> hi -> rebalance` steps.
2. What happens on `add_num(INT_MAX); add_num(INT_MAX); find_median();` if you forget to cast `lo.top()` to `double` before adding?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
