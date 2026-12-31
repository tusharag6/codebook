---
sidebar_label: "02 · Sorting comparators and bounds"
mdx:
  format: md
---

# Lesson 02 — Sorting, Comparators & Binary Search STL

> **Chapter 00** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

Two finishers both score 7. Asking whether one belongs before the other must give a consistent answer even if they are the same person. A comparator is that before-test. A bound is a position between groups, possibly past the last item.

**Micro-exercise · 5 minutes** — Draw gaps around 2,4,4,6. Mark both boundaries for 4 and repeat for 9.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

An iterator marks a position. The end iterator marks the gap after the last item. A strict weak ordering ranks groups consistently. Nothing comes before itself, an earlier-than chain remains ordered, and tied items behave as a consistent group. On an ascending sequence, a bound can point to the end when no item qualifies.

- Comparator invariant: `cmp(a, a)` must ALWAYS be `false`. Never use `<=` or `>=`.
- `std::lower_bound(first, last, x)` returns the **first** iterator with `*it >= x`.
- `std::upper_bound(first, last, x)` returns the **first** iterator with `*it > x`.

![Sorted array showing lower_bound pointing to the first 4 and upper_bound pointing past the last 4.](../figures/00-02-comparator-bounds.svg "Count of x in a sorted range is upper_bound(x) - lower_bound(x).")

## Common Traps

- Returning `a <= b` in a comparator breaks strict weak ordering → undefined behavior / segfault inside `std::sort` on large inputs.
- The range must separate values below the threshold from all others. Ascending order guarantees this for every threshold. Violating that precondition gives undefined behaviour.
- Dereferencing `it` before checking `it != v.end()` is invalid when `x` is larger than every element.

## Knowledge Check

1. On `v = {2, 4, 4, 4, 7}`, what indices do `lower_bound(5)` and `upper_bound(5)` return? What about `lower_bound(9)`?
2. Why can `return a.val <= b.val;` break `std::sort` on equal elements even though it looks harmless on small tests?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
