---
sidebar_label: "04 · Histogram and area bounds"
mdx:
  format: md
---

# Lesson 04 — Largest Rectangle in Histogram

> **Chapter 04** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A skyline poster must fit under neighbouring roofs. Picking the tallest roof ignores width. For any chosen height, ask how far a continuous strip can extend before a shorter roof blocks it.

**Micro-exercise · 5 minutes** — Draw 3,3,1,4. Mark the widest strip at each distinct height. Explain your equal-height policy.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Any rectangle in a histogram is bottlenecked by its **shortest bar `h[mid]`**. That bar can extend left until the **previous smaller element (`pse`)** and right until the **next smaller element (`nse`)**.

- **Width formula**: `width = nse - pse - 1` (not `nse - pse + 1`, because neither blocking bar is included!).
- **Single-pass increasing stack**: keep indices of bars in strictly non-decreasing height order. When `curHeight < h[st.back()]` (using sentinel `curHeight = 0` at `i == n` to flush leftovers):
  - `mid = st.back(); st.pop_back();`
  - `nse = i`
  - `pse = st.empty() ? -1 : st.back()`
  - `area = static_cast<long long>(h[mid]) * (nse - pse - 1)`

![Histogram bars 2, 1, 5, 6, 2, 3 highlighting maximum rectangle of height 5 and width 2 spanning bars 5 and 6.](../figures/04-04-histogram-bounds.svg "When bar 2 arrives, bar 6 and bar 5 pop knowing both their exact left and right smaller walls.")

## Common Traps

- Forgetting the sentinel iteration `i == n` (`cur = 0`) leaves monotonically increasing bars (like `[2, 4, 6]`) stranded on the stack and returns `0`.
- Writing `width = i - pse` instead of `i - pse - 1` off-by-ones every rectangle by 1 bar.
- Computing `height * width` in 32-bit `int` overflows when `height` and `n` are both `10^5`.

## Knowledge Check

1. On `h = [2, 1, 5, 6, 2, 3]`, when `i = 4` (`cur = 2`), which indices pop in order, and what `(height, pse, nse, area)` does each compute?
2. How does **Maximal Rectangle** in a binary `R x C` matrix reduce to `R` calls of `largestRectangleArea`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
