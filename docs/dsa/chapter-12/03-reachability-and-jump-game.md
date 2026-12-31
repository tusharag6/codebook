---
sidebar_label: "03 · Reachability and jump game"
mdx:
  format: md
---

# Lesson 03 — Reachability & Jump Game I / II

> **Chapter 12** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A delivery robot has a maximum reach at each stop. The next longest jump may land at a dead end. Distinguish reachable positions from a path with fewest jumps.

**Micro-exercise · 5 minutes** — Mark reachable positions in 2,3,0,0,1. Lower the second number to 1. Explain which conclusion changes.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Jump Game looks like DP or BFS, but because every index jumps to a **contiguous range** `[i, i + nums[i]]`, you only need to track the **right edge of each reachable layer** in **`O(N)` time and `O(1)` space**:

- **Jump Game I**: keep `farthest = max(farthest, i + nums[i])`. If loop index `i > farthest`, you are stuck — return `false`.
- **Jump Game II** (min jumps): keep `curEnd` (end of the current jump layer) and `farthest` (end of the next layer). Iterate `i` from `0` to `n - 2`: whenever `i == curEnd`, commit `++jumps; curEnd = farthest;`.

![Jump Game II BFS layers on array 2, 3, 1, 1, 4 showing curEnd boundaries for jump 0, 1, and 2.](../figures/12-03-jump-game-bfs.svg "Stop the Jump Game II loop at n - 2 so landing on the last index does not count an extra jump.")

## Common Traps

- Looping `i < nums.size()` in Jump Game II adds a phantom extra jump when `curEnd == n - 1`!
- Using `std::vector` DP for Jump Game II (`O(N^2)`) when the greedy layer sweep is `O(N)`.
- Forgetting the single-element case `nums = {0}`: both `can_jump` (`true`) and `jump_min_steps` (`0`) must handle `n == 1` cleanly.

## Knowledge Check

1. Trace `jumps`, `curEnd`, and `farthest` on `{2, 3, 1, 1, 4}` for `i = 0, 1, 2, 3`.
2. On `{3, 2, 1, 0, 4}`, at which index does `i > farthest` first trigger?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
