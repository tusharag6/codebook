---
sidebar_label: "04 · Two pass and circular greedy"
mdx:
  format: md
---

# Lesson 04 — Circular Reset (Gas Station) & Two-Pass Greedy (Candy)

> **Chapter 12** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

Children compare rewards with both neighbours. A left-to-right decision may fail a later comparison. In a circular route, the final position also affects the first.

**Micro-exercise · 5 minutes** — Draw constraints for scores 1,3,4,2,1. Check both directions, then add a tie. Treat the circular fuel problem as a separate sitting.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Two classic greedy patterns avoid quadratic simulation when constraints pull from **around a cycle** or from **both neighbors**:

- **Gas Station (circular reset)**: if `sum(gas) < sum(cost)`, no start works (`-1`). Otherwise, sweep once keeping `tank += gas[i] - cost[i]`. Whenever `tank < 0`, **no station in `[start..i]` can succeed** — reset `start = i + 1` and `tank = 0`.
- **Candy (two-sided neighbor constraints)**: satisfy left and right slopes independently!
  1. Left-to-right: if `rating[i] > rating[i - 1]`, set `c[i] = c[i - 1] + 1`.
  2. Right-to-left: if `rating[i] > rating[i + 1]`, set `c[i] = max(c[i], c[i + 1] + 1)`.

![Gas Station running tank resetting start past any deficit, paired with Candy two-pass max merge.](../figures/12-04-gas-station-candy.svg "In Candy, taking max on the backward pass preserves the left-slope guarantee while fixing the right slope.")

## Common Traps

- In Candy, overwriting `c[i] = c[i + 1] + 1` instead of `std::max(c[i], c[i + 1] + 1)` breaks the left-neighbor constraint at peaks like `[1, 3, 4, 5, 2]`.
- In Candy, using `>=` instead of `>` forces equal neighbors to receive extra candies (`[1, 2, 2]` must give `[1, 2, 1]`, sum `4`).
- In Gas Station, forgetting to check `total < 0` returns a bogus `start` index when no circuit exists.

## Knowledge Check

1. On `ratings = [1, 3, 4, 5, 2]`, what are the candy counts after pass 1 (L→R) and after pass 2 (R→L)?
2. In Gas Station, why can you jump `start` straight to `i + 1` instead of testing `start + 1`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
