---
sidebar_label: "02 · Combination sum and reuse"
mdx:
  format: md
---

# Lesson 02 — Combination Sum & Reuse Control

> **Chapter 05** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A kiosk sells reusable ticket sizes. Buying sizes 2 then 3 may describe the same purchase as 3 then 2. Decide whether the output represents an order or a collection.

**Micro-exercise · 5 minutes** — For sizes 2,3 and total 6 compare unlimited supply with one of each. Mark a branch that repeats a choice.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

When choosing elements that **sum to a target**, the recursive call index controls whether reuse is allowed:

- **Unlimited reuse (Combination Sum I)**: recurse with **`i`** (same index stays available).
- **Single use (Combination Sum II)**: sort first, skip sibling duplicates (`i > idx && cand[i] == cand[i - 1]`), and recurse with **`i + 1`**.
- **Pruning**: once `cand` is sorted and all values are positive, `if (cand[i] > rem) break;` cuts the entire remaining loop immediately.

![Decision tree for Combination Sum on candidates 2, 3, 6 with target 6 comparing reuse index i against single-use index i + 1.](../figures/05-02-combination-sum.svg "Passing i allows unlimited reuse of 2; passing i + 1 forbids reusing the same element.")

## Common Traps

- Using `break` when candidates contain `0` or negative numbers — pruning assumes `cand[j] >= cand[i] > rem` and `cand[i] > 0`.
- Starting the inner loop at `0` instead of `idx` produces permutations like `[2, 3]` and `[3, 2]` instead of unique combinations.
- Infinite recursion when `cand` contains `0` and you recurse with `i` instead of `i + 1`.

## Knowledge Check

1. What rule would make the orders [2,3] and [3,2] different purchases?
2. Why could unlimited reuse of zero prevent a recursive call from finishing?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
