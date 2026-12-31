---
sidebar_label: "05 · Egg drop and tree DP"
mdx:
  format: md
---

# Lesson 05 — Egg Drop State Flip & Tree DP Intro

> **Chapter 15** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A testing team has a fixed number of fragile samples and attempts. A failed test consumes a sample. A successful test keeps it. Begin with at least one sample. With zero samples and positive floors the search is impossible.

**Micro-exercise · 5 minutes** — Draw the two outcomes of one test with two samples and three moves. Label resources left on each branch. On a separate day, draw a three-node tree and compare taking its root with skipping it.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

First sitting · Egg Drop requires at least one egg for positive floors.

1. **Flip the DP state (Super Egg Drop)**:
   - Direct state `dp[k][n]` = min moves for `k` eggs and `n` floors → `O(K * N^2)` naively.
   - **Flipped state**: `dp[m][e]` = **maximum floors** testable with `m` moves and `e` eggs.
   - On one drop: if it **breaks**, check `dp[m-1][e-1]` floors below; if it **survives**, check `dp[m-1][e]` floors above; plus `1` for the current floor!
   - `dp[m][e] = 1 + dp[m-1][e-1] + dp[m-1][e]`. Stop at the smallest `m` with `dp[m][k] >= n` (`O(K * m)` — ultra-fast!).

![Flipped Egg Drop table showing max testable floors for moves 1 to 3 and eggs 1 to 3 using recurrence 1 plus diag plus top.](../figures/15-05-egg-drop-tree-dp.svg "Each cell sums the floor tested, floors below if it breaks, and floors above if it survives.")

### Separate sitting · Tree DP

A path up to the parent only needs two prices from a child. One assumes that child is selected, the other assumes it is skipped. For a leaf worth 4 the prices are 4 and 0. Now attach leaves worth 4 and 6 to a parent worth 7. Which child choices remain legal if the parent is selected? Compare with skipping it. Explain why keeping only the larger child price would lose information.

**House Robber III**
   - Post-order DFS returns a pair `{rob_node, skip_node}`:
     - `rob = node.val + left.skip + right.skip`
     - `skip = max(left.rob, left.skip) + max(right.rob, right.skip)`.

*Cross-link: For CSES Subordinates, Tree Diameter, and Tree Distances DP, see [CP Chapter 09 — Subtree Values](../../cp/chapter-09/02-subtree-values.md).*

## Common Traps

- Looping `e` **forward** (`1` to `k`) in 1D Egg Drop reads the current move's `dp[e-1]` instead of move `m - 1`.
- Zero floors require no trials. Zero eggs with positive floors is outside this exercise. A search for sufficient coverage could otherwise run forever.
- In Tree DP (House Robber III), assuming `skip` must force children to be robbed — each child independently takes `max(rob, skip)`.

## Knowledge Check

1. With `k = 2` eggs, what is the minimum number of moves to guarantee finding the critical floor in a `10`-floor building?
2. Why does looping `e` backward work in `dp[e] = dp[e] + dp[e-1] + 1`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
