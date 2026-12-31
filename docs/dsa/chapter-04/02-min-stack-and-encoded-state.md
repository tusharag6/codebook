---
sidebar_label: "02 · Min stack and encoded state"
mdx:
  format: md
---

# Lesson 02 — Min Stack & Augmented State

> **Chapter 04** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A sensor log must report its minimum after the newest reading is removed. A single current minimum forgets which value should replace it. Think of undoing a record low.

**Micro-exercise · 5 minutes** — Trace 8,3,3,6 followed by three removals. Record the minimum after each. Defer arithmetic encoding until the ordinary history is clear.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

When a stack must report `getMin()` in **`O(1)`** alongside `push`, `pop`, and `top`, a single `minVal` variable breaks the instant the current minimum gets popped.

- **Augmented pair invariant**: store `(value, minSoFar)` on every stack frame.
- On `push(x)`: `minSoFar = st.empty() ? x : std::min(x, st.top().second)`.
- When the top is popped, the previous frame automatically restores the exact historical minimum in `O(1)`.
- **Bonus encoding caveat**: the `O(1)` extra-space formula `2 * val - minVal` saves one `int` per slot, but overflows 32-bit `int` near `INT_MIN` / `INT_MAX` — use `long long` if asked for the encoded trick.

![Stack frames holding value and running minimum pairs showing pop restoring prior min instantly.](../figures/04-02-min-stack.svg "Popping the minimum exposes the exact minimum of all remaining elements beneath it.")

## Common Traps

- Forgetting `std::min` on `push` when duplicates of the minimum arrive (with a separate min-stack, popping one copy must NOT lose the second copy — use `<=` when pushing to a secondary min-stack).
- Using `int` arithmetic for the `2 * x - mn` encoding fails on `push(INT_MIN)` followed by `push(INT_MAX)`.
- Using `std::stack` vs `std::vector`: `vector` is faster and avoids extra indirection while keeping identical `O(1)` amortized complexity.

## Knowledge Check

1. Trace `st` after `push(-2)`, `push(0)`, `push(-3)`, `pop()`, `getMin()`.
2. If you use a second stack `mins` instead of pairs, why must you push when `x <= mins.top()` rather than `x < mins.top()`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
