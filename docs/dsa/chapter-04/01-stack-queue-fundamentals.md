---
sidebar_label: "01 · Stack queue fundamentals"
mdx:
  format: md
---

# Lesson 01 — Stack, Queue & Bracket Matching

> **Chapter 04** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A browser undo action removes the latest edit. A print server serves the earliest job. The difference is which end disappears first. Write the order before picking operations.

**Micro-exercise · 5 minutes** — Insert P,Q,R, remove once, add S and drain. Trace both policies and describe an empty removal.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Reach for a **stack (LIFO)** whenever the **most recently opened** unmatched item must be closed or resolved first (parentheses, undo, nested expressions). Reach for a **queue (FIFO)** when items must be served strictly in arrival order (BFS, sliding streams).

- **Valid Parentheses invariant**: the stack holds all unmatched opening brackets in order; every closing bracket must match `st.top()`. At the end, the stack must be **empty**.
- **Queue via two stacks**: push onto `in`; on `pop`/`peek`, only move all items from `in` to `out` when `out` is **empty**. Each element moves at most once from `in` to `out` → **amortized `O(1)`**.

![Valid Parentheses trace showing stack growing on open brackets and matching pop on closing brackets.](../figures/04-01-stack-queue-parens.svg "Always verify !st.empty() before reading st.top(), and check st.empty() at the end.")

## Common Traps

- Calling `st.top()` or `st.pop()` on an empty stack (triggered by inputs starting with `")"`).
- Returning `true` after the loop instead of `st.empty()` misses leftover opening brackets like `"((("`.
- In Queue via two stacks, pouring `in` into `out` while `out` is **non-empty** reverses order and breaks FIFO.

## Knowledge Check

1. On `"{[}]"`, at which character does `isValid` return `false` and why?
2. Why is transferring `in` to `out` in Queue-via-two-stacks `O(1)` **amortized** even though a single `pop()` can take `O(N)`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
