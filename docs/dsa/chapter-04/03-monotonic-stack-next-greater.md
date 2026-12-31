---
sidebar_label: "03 · Monotonic stack next greater"
mdx:
  format: md
---

# Lesson 03 — Monotonic Stack & Next Greater Element

> **Chapter 04** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

An alert waits for a strictly warmer day. When a reading arrives, several unresolved days may receive their first answer together. Keeping a position preserves both order and waiting time.

**Micro-exercise · 5 minutes** — Use 4,4,2,6. Track unresolved positions, then change strictly warmer to at least as warm.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Whenever a problem asks for the **next/previous greater or smaller element** (or distance to it) for every index, a nested `O(N^2)` scan drops to **`O(N)`** with a **monotonic stack of indices**.

- **Core invariant (Next Greater)**: stack stores indices whose values are in **non-increasing** order from bottom to top — waiting for a strictly larger element.
- When `nums[i] > nums[st.top()]`, index `i` is the **first** greater element to the right of `st.top()`. Record `ans[st.top()] = ...` and pop.
- Each index is pushed once and popped at most once → **total operations `<= 2N` (`O(N)`)**.
- **Circular array (NGE II)**: iterate `i` from `0` to `2 * n - 1` using `idx = i % n`; only push indices during the first pass (`i < n`).

![Array 2, 1, 5, 3, 6 with decreasing index stack resolving next greater elements in one linear pass.](../figures/04-03-monotonic-stack.svg "Store indices, not values, so you can write answers and compute distances i - st.top() directly.")

## Common Traps

- Pushing values instead of indices breaks distance problems (`Daily Temperatures`) and circular duplicate tracking (`NGE II`).
- Using `>=` instead of `>` when you want **strictly** greater resolves equal neighbors wrongly.
- Forgetting to initialize `ans` with `-1` (for NGE) or `0` (for Daily Temperatures) leaves unresolved stack elements uninitialized.

## Knowledge Check

1. On `nums = [4, 4, 4]`, what does a circular next-greater search return?
2. Why does the inner `while` loop still give `O(N)` total time instead of `O(N^2)`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
