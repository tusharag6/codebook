---
sidebar_label: "03 · Subset sum and 01 knapsack"
mdx:
  format: md
---

# Lesson 03 — 0/1 Knapsack, Subset Sum & Partition Equal

> **Chapter 14** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A voucher can be spent only once. Two partial purchases may have the same cost but different unused vouchers. Track which decisions are already final before combining totals.

**Micro-exercise · 5 minutes** — Using vouchers 2 and 5, mark reachable totals after each voucher. Explain what would incorrectly allow total 4.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Choosing **each item at most once** to hit a target sum or maximize value under capacity `W` → **0/1 Knapsack**.

- **2D recurrence**: `dp[i][w] = max(dp[i-1][w], val[i] + dp[i-1][w - wt[i]])` (or `||` for boolean Subset Sum).
- **1D space-optimization rule**: Iterate capacity **`w` from `W` down to `wt[i]`** (backward!).
- Why backward? So `dp[w - wt[i]]` still holds the **previous item's** row (`i - 1`), guaranteeing each item is used **at most once**.
- **Partition Equal Subset Sum**: Odd total sum → immediately `false`. Otherwise run Subset Sum for `target = total / 2`.

![Comparison of 0/1 knapsack backward capacity loop versus unbounded forward capacity loop on item weight 3.](../figures/14-03-knapsack-01-vs-unbounded.svg "Going backward prevents reusing the same item twice in one iteration.")

## Common Traps

- Looping `s` forward (`x` to `target`) silently turns 0/1 Knapsack into **Unbounded Knapsack**, reusing the same element multiple times.
- Forgetting `dp[0] = 1` (the empty subset sums to `0`) makes every state remain `0`.
- Forgetting to reject odd `total` in Partition Equal Subset Sum (integer division truncates `total / 2`).

## Knowledge Check

1. On `nums = [3, 5]`, trace `dp` for `target = 6` with a **forward** loop vs a **backward** loop after processing `x = 3`.
2. In **Target Sum** (assign `+` or `-` to hit `S`), how do you rewrite the problem as a Subset Sum count?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
