---
sidebar_label: "02 · Grid and path DP"
mdx:
  format: md
---

# Lesson 02 — Grid & Path DP

> **Chapter 14** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A grid route reaches the same square by different histories. Keeping only the square works when future choices depend solely on its location. A limited-use pass changes what history matters.

**Micro-exercise · 5 minutes** — Draw a 2 by 3 grid with one blocked cell. Mark reachable positions, then allow exactly one wall crossing. What must a state remember?

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Moving only **right or down** on an `R x C` grid makes the graph a DAG — compute cell `(r, c)` from **top `(r-1, c)`** and **left `(r, c-1)`** in row-major order.

- **Unique Paths**: `dp[r][c] = dp[r-1][c] + dp[r][c-1]`, with row `0` and col `0` initialized to `1`.
- **Minimum Path Sum**: `dp[r][c] = grid[r][c] + min(dp[r-1][c], dp[r][c-1])`, with row `0` and col `0` as running prefix sums (NOT `0`!).
- **Space optimization**: Since row `r` reads only `dp[r-1][c]` (old value) and `dp[r][c-1]` (new value), one 1D vector of length `C` suffices.

![Three by three cost grid with corresponding minimum path sum DP table reaching 7 along highlighted optimal path.](../figures/14-02-grid-dp.svg "First row and first column only have one incoming direction, so they accumulate prefix sums.")

*Cross-link: For CSES Grid Paths with obstacles and modulo counting, see [CP Chapter 10 — Grid DP](../../cp/chapter-10/04-grid-dp.md).*

## Common Traps

- Initializing row `0` / col `0` to `0` or `INF` without handling `(0, 0)` breaks the minimum transition.
- Allowing 4-direction movement breaks DAG order — use Dijkstra (non-negative weights) or memoized DFS on strictly increasing values (Longest Increasing Path in a Matrix).
- Updating `dp[c]` from `c = C-1` down to `0` in Minimum Path Sum uses the **previous** row's `dp[c-1]` instead of the current row's.

## Knowledge Check

1. Inside the inner loop `for (int c = 1; c < C; ++c)`, which value is the **top** neighbor and which is the **left** neighbor?
2. Why does Unique Paths still allow `O(min(R, C))` memory, and why can't you just use row-by-row DP when moving in all 4 directions?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
