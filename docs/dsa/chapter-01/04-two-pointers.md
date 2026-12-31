---
sidebar_label: "04 · Two pointers"
mdx:
  format: md
---

# Lesson 04 — Two Pointers & Sorting Reductions

> **Chapter 01** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

Two shelves are arranged by increasing price. Testing every pair wastes the order. Draw the grid of pair totals and ask which entire row or column a comparison can rule out.

**Micro-exercise · 5 minutes** — Use 1,3,5,8 with goal 9. Cross out only combinations you can prove impossible. Explain why shuffling changes the argument.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

When the array is **sorted** (or sorting doesn't break the answer), two pointers replace a nested `O(N^2)` search with an `O(N)` sweep.

- **Invariant**: Every pair outside `[l, r]` has already been proven worse than our best answer or impossible.
- For **3Sum / 4Sum**: fix outer index `i`, then run opposite-ends `l, r` on `[i+1, n-1]`. Skip duplicates on **all** moving pointers.

![Sorted array -4, -1, 0, 1, 2, 5 with l moving right and r moving left toward target.](../figures/01-04-two-pointers.svg "Move the pointer that strictly reduces the gap to target.")

## Common Traps

- Forgetting `while (l < r && ...)` bounds check when skipping duplicates causes an out-of-bounds crash.
- Calling `std::sort` when the problem asks for **original indices** (e.g., Two Sum).
- Computing `nums[i] + nums[l] + nums[r]` in 32-bit `int` when values reach `10^9`.

## Knowledge Check

1. In 3Sum, why can we skip `i` when `i > 0 && nums[i] == nums[i - 1]` — why not skip when `nums[i] == nums[i + 1]`?
2. Why does Container With Most Water always move the **shorter** wall inward?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
