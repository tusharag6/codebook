---
sidebar_label: "05 · Constraint backtracking"
mdx:
  format: md
---

# Lesson 05 — Constraint Backtracking (N-Queens, Sudoku, M-Coloring)

> **Chapter 05** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A puzzle board has many blank cells but some moves already violate a fixed rule. Rejecting a broken partial placement early saves exploring all of its completions.

**Micro-exercise · 5 minutes** — On a 4 by 4 board place a queen in row 1 column 2. Mark forbidden squares and show which marks must survive undoing a second placement.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Constraint satisfaction problems place one decision per variable (`row` in N-Queens, empty cell in Sudoku, vertex `v` in M-Coloring) and check validity in **`O(1)`** before recursing.

- **N-Queens diagonals**:
  - Anti-diagonal (`/`): **`r + c`** is constant in `[0, 2n - 2]`.
  - Main diagonal (`\`): **`r - c + n - 1`** is constant in `[0, 2n - 2]`.
- **Sudoku 3x3 box**: box index **`(r / 3) * 3 + (c / 3)`** maps all 81 cells into `[0, 8]`.
- **M-Coloring**: try colors `1..M` on vertex `v`; verify no neighbor already has that color; undo `color[v] = 0` on failure.

![4x4 N-Queens board highlighting row, column, anti-diagonal r + c, and main diagonal r - c + n - 1 plus 3x3 Sudoku box formula.](../figures/05-05-nqueens-constraints.svg "Precomputing boolean arrays (or bitmasks) turns conflict checks from O(N) scans into O(1) lookups.")

## Common Traps

- Indexing `diag2[r - c]` without `+ (n - 1)` causes negative array index UB (caught immediately by ASan).
- In Sudoku, forgetting to stop/return `true` as soon as the single valid board is found overwrites the solved board back to `'.'` during unwinding!
- Sizing `diag1` and `diag2` to `n` instead of `2 * n - 1`.

## Knowledge Check

1. On a 5x5 board, which cells share the same main diagonal (`r - c + 4`) as `(1, 3)`?
2. Why must Sudoku Solver check `if (solve(board)) return true;` instead of ignoring the recursive return value?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
