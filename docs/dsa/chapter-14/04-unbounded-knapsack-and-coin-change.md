---
sidebar_label: "04 · Unbounded knapsack and coin change"
mdx:
  format: md
---

# Lesson 04 — Unbounded Knapsack & Coin Change Loop Order

> **Chapter 14** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A dispenser can issue the same coin repeatedly. Counting orders and counting collections give different questions even when feasibility agrees.

**Micro-exercise · 5 minutes** — List payments totalling 4 from 1 and 2. Compare treating order as significant with treating it as irrelevant. State the empty-payment rule.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

When each item/coin can be picked **unlimited times**, iterate capacity **forward** (`w` from `wt[i]` up to `W`) so the same item can build on itself.

- **Coin Change (min coins)**: Loop order does not affect `min`; initialize `dp` to `amount + 1` (safe sentinel) and `dp[0] = 0`.
- **Coin Change II (number of combinations)**:
  - **Coins outer, sum inner** → counts **combinations** (`{1, 2}` and `{2, 1}` counted once).
  - **Sum outer, coins inner** → counts **ordered permutations** (`1+2` and `2+1` counted separately!).
- **Rod Cutting**: Equivalent to Unbounded Knapsack with weights `1..n` and capacity `n`.

![Coin Change table for coins 1, 2, 5 and amount 6 highlighting forward reuse and min coin selection.](../figures/14-04-coin-change-unbounded.svg "At amount 6, picking coin 5 reuses dp at 1 to reach 2 coins total.")

*Cross-link: Compare CSES Coin Combinations I vs II directly in [CP Chapter 10 — Order or No Order](../../cp/chapter-10/02-loop-order.md).*

## Common Traps

- Initializing `dp` to `INT_MAX` causes signed integer overflow on `dp[a - coin] + 1`. Use `amount + 1` or `1e9`.
- Swapping loops in Coin Change II double-counts `{1, 2}` and `{2, 1}`.
- Forgetting `dp[0] = 0` (min coins) or `dp[0] = 1` (ways).

## Knowledge Check

1. For `coins = [1, 2]`, `amount = 3`, how many ways does **coins-outer** return vs **amount-outer**?
2. Why is `amount + 1` guaranteed to be unreachable with positive coin denominations?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
