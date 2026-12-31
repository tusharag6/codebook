---
sidebar_label: "03 · Constraints and fast IO"
mdx:
  format: md
---

# Lesson 03 — Constraint-to-Complexity & Fast I/O

> **Chapter 00** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A till stores 40,000 items priced at 90,000 each. The final variable can be wide enough while a temporary calculation spills outside its range. Count the operations and bound the largest temporary separately.

**Micro-exercise · 5 minutes** — Estimate the total for 80,000 items at 50,000. Identify the first operation that needs a wider type.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Read constraints **before** writing code. A single judge second handles roughly `~10^8` simple C++ operations (rough heuristic — cache misses, divisions, and `map` allocations shrink that budget).

- Always inspect the **maximum possible intermediate sum/product**, not just the final answer.
- Two `int` values up to `10^9` fit individually, yet `a + b` or `a * b` can overflow 32-bit signed `int` (`2.14e9`). Use `long long` (`9.22e18`) for sums and products.

![Table mapping input size N from <= 20 up to >= 1e9 to safe target Big-O complexities.](../figures/00-03-constraints-bigo.svg "If N <= 2e5, an O(N^2) nested loop is ~4e10 ops — guaranteed TLE.")

## Common Traps

- `long long total = a * b;` overflows **before** assignment if `a` and `b` are `int`! Cast first: `1LL * a * b`.
- `std::accumulate(v.begin(), v.end(), 0)` sums in 32-bit `int`! Use `0LL`.
- Using `std::endl` inside a loop printing `2e5` lines causes TLE even with `O(N)` logic.

## Knowledge Check

1. `nums` has `10^5` elements each up to `10^9`. What is wrong with `long long s = std::accumulate(nums.begin(), nums.end(), 0);`?
2. An interview problem says `1 <= N <= 10^5`. Can you accept an `O(N^2)` solution? Name two patterns that fit `O(N)` or `O(N log N)`.

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
