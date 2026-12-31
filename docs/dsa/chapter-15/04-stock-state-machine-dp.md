---
sidebar_label: "04 · Stock state machine DP"
mdx:
  format: md
---

# Lesson 04 — Stock Trading State-Machine DP

> **Chapter 15** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A trading simulator can hold one share. Two histories ending on the same day have different legal next moves if only one owns a share. A waiting period can distinguish even more histories.

**Micro-exercise · 5 minutes** — Draw legal actions over prices 2,5,1,4 with one idle day after selling. Add a transaction limit and label what further information matters.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Every stock problem reduces to tracking **what state you hold at the end of day `i`** — no ad-hoc greedy casework needed!

- **Cooldown (3 states)**:
  - `hold`: currently owning a share (either kept from yesterday, or bought today from `rest`).
  - `sold`: just sold today (must cool down tomorrow!).
  - `rest`: owning nothing and **not** in cooldown (came from yesterday's `rest` or `sold`).
- **At most `K` transactions**:
  - Maintain `buy[t]` (max profit holding during transaction `t`) and `sell[t]` (max profit flat after finishing transaction `t`) for `t = 1..K`.
  - **Shortcut**: If `K >= n / 2`, you can capture every upward move greedily (`sum(max(0, p[i] - p[i-1]))`) in `O(N)`.

![Three-node state machine showing hold, sold, and rest transitions with day prices and cooldown arrow.](../figures/15-04-stock-state-machine.svg "You can only enter hold from rest, which automatically enforces the one-day cooldown after sold.")

## Common Traps

- Updating `hold`, `sold`, `rest` in-place without saving `prev_*` lets you buy and sell on the same day or skip cooldown!
- Initializing `hold = 0` instead of `-INF` (or `-prices[0]`) pretends you got a free share with `$0` cost.
- Forgetting `if (prices.empty()) return 0;` or returning `hold` instead of `max(sold, rest)`.

## Knowledge Check

1. On `prices = [1, 2, 3, 0, 2]`, trace `(hold, sold, rest)` day by day. What final profit do you get?
2. Why does `K >= prices.size() / 2` allow unlimited transactions in Stock IV?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
