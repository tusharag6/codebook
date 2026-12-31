---
sidebar_label: "04 · Partitioning and grid backtracking"
mdx:
  format: md
---

# Lesson 04 — Partitioning & Grid Backtracking

> **Chapter 05** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A word can be split into pieces or traced across a board. In both cases the current path constrains the next choice. A cell unavailable on one path might be needed on another.

**Micro-exercise · 5 minutes** — Draw a 2 by 2 board with rows AB and BA. Trace ABA from both corners and mark when a cell becomes available again.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Two classic backtracking shapes share the exact same **mark → recurse → unmark** discipline:

- **String partitioning (Palindrome Partitioning)**: from cursor `idx`, try every cut `end` in `[idx, n - 1]`. Recurse on `end + 1` **only if** `s[idx..end]` is a palindrome.
- **Grid DFS (Word Search / Rat in a Maze)**: mark cell `(r, c)` visited **before** exploring its 4 neighbors, and restore it **after** all neighbors return so other paths can reuse the cell.

![Palindrome cuts on aab alongside a 3x3 grid showing mark visited before recursing and unmark on backtrack.](../figures/05-04-grid-backtracking.svg "Only valid prefixes expand in partitioning; grid cells must be unmarked on exit so alternate paths can cross them.")

## Common Traps

- Returning `false` early without unmarking `board[r][c]` leaves the grid corrupted for subsequent starting cells.
- Forgetting bounds checks (`r < 0 || r >= R || c < 0 || c >= C`) before indexing `board[r][c]`.
- In Rat in a Maze, visiting neighbors in arbitrary order when the judge expects sorted `"DLRU"` output.

## Knowledge Check

1. On `s = "aab"`, why does the partition `["a", "a", "b"]` appear and `["aa", "b"]` appear, while `["a", "ab"]` is pruned immediately?
2. In Word Search, what happens if you mark `board[r][c] = '#'` and forget to restore the original char when a branch fails?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
