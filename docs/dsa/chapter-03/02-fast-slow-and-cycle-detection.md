---
sidebar_label: "02 · Fast slow and cycle detection"
mdx:
  format: md
---

# Lesson 02 — Fast/Slow Pointers & Cycle Detection

> **Chapter 03** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A route may return to a station forever. Station names can repeat, so compare the actual stations. Think of how a one-step gap changes when one walker moves twice as fast around a loop.

**Micro-exercise · 5 minutes** — Draw a three-station loop after a two-station approach. Trace both walkers for six ticks and distinguish meeting from entering.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Use **two pointers moving at speeds 1 (`slow`) and 2 (`fast`)** whenever you need the **middle node**, **cycle existence**, **cycle entry**, or **Floyd's duplicate number** in `O(1)` extra space.

- **Middle node**: start `slow = head, fast = head`, loop `while (fast && fast->next)`. On even length `[1, 2, 3, 4]`, `slow` stops at `3` (second middle). To stop at `2` (first middle, useful for splitting in merge sort), loop `while (fast->next && fast->next->next)`.
- **Cycle entry (Floyd's proof)**: when `slow` and `fast` meet inside the cycle, reset one pointer to `head` and move **both** by 1 step. If distance from `head` to entry is `mu` and cycle length is `lambda`, meeting distance satisfies `mu + k = m * lambda`, so stepping both by 1 meets at the exact entry node.

![Linked list with prefix length mu leading into a cycle of length lambda showing slow and fast meeting then converging at entry.](../figures/03-02-fast-slow-cycle.svg "After the first meeting, advancing one pointer from head and one from meet by 1 step always collides at entry.")

## Common Traps

- Checking `while (fast->next && fast)` crashes on an empty list because `fast->next` runs first.
- Comparing `slow->val == fast->val` instead of pointer identity `slow == fast` breaks on lists with duplicate values.
- For **Remove Loop**, stopping at `entry == slow` works only when `entry != head` unless you handle the full-circle case where `slow` already sits at `head`.

## Knowledge Check

1. On a 4-node acyclic list `1 -> 2 -> 3 -> 4`, where does `slow` stop under `while (fast && fast->next)` vs `while (fast->next && fast->next->next)`?
2. Why does `Find the Duplicate Number` (values in `[1, n]`, array length `n + 1`) form a cycle starting at the duplicate value?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
