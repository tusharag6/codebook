---
sidebar_label: "05 · Sliding window and intervals"
mdx:
  format: md
---

# Lesson 05 — Sliding Window & Intervals

> **Chapter 01** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A badge reader reports repeated IDs in arrival order. A booking diary instead gives unordered time spans. One needs the original sequence, the other needs a consistent time order. Treat them as separate sittings.

**Micro-exercise · 5 minutes** — First trace a,b,b,c,a and mark valid starts. Later draw bookings [2,4] and [4,7]. Compare shared endpoints with immediate reuse.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

**Sliding Window**: Longest/shortest contiguous subarray/substring with a **monotonic validity rule** (adding an element only worsens violation, or removing only helps).

- Expand `r` one step per iteration; shrink `l` in a `while` loop until the invariant holds again. Total pointer moves `<= 2N` → `O(N)`.

**Intervals**: Merge / insert / detect overlap by sorting intervals by **`start` ascending**. Once sorted, a new interval only needs to compare against `merged.back()`.

![Two overlapping intervals 1 to 4 and 3 to 7 merging to 1 to 7, beside disjoint intervals 9 to 11 and 12 to 15.](../figures/01-05-sliding-window-intervals.svg "Take max(cur.end, next.end) because next may sit completely inside cur.")

## Common Traps

- Writing `out.back()[1] = cur[1]` instead of `std::max(...)` fails on `[1, 10]` followed by `[2, 5]`.
- Treating touching endpoints `[1, 4]` and `[4, 5]` incorrectly — always check problem statement (`>` vs `>=`).
- In sliding window with last-seen index map: jumping `l` **backward**! Ask whether the previous occurrence is still inside the current window.

## Knowledge Check

1. On intervals `[[1, 10], [2, 5], [6, 8]]`, what wrong output does `out.back()[1] = cur[1]` produce?
2. In Longest Substring Without Repeating Characters on `"abba"`, what happens at the second `'a'` if you write `l = last['a'] + 1` instead of `l = max(l, last['a'] + 1)`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
