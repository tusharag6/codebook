---
sidebar_label: "04 · Tree views and width"
mdx:
  format: md
---

# Lesson 04 — Tree Views & Normalized Width

> **Chapter 06** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A camera sees only the first person on each level from one side. Another report measures the space between the outermost positions, including gaps. Counting visible people cannot recover the gaps.

**Micro-exercise · 5 minutes** — Draw a root whose left child has only a left child and right child only a right child. Compare population and span on level three.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Most "view" problems are just **coordinate labeling** during BFS or DFS:

- **Right / Left Side View**: per depth `d`, record the **last** (right) or **first** (left) node popped in BFS, or use reverse preorder (`root → right → left`) and record whenever `d == out.size()`.
- **Top / Bottom View**: track horizontal distance `hd` (`left = hd - 1`, `right = hd + 1`) in BFS; **Top** keeps the **first** node seen per `hd`, **Bottom** overwrites with the **last**.
- **Max Width**: heap-index children as `2 * id + 1` and `2 * id + 2`, **subtracting the level's `min_id` first** to prevent `unsigned long long` overflow on skewed trees!

![Binary tree annotated with level depth d and horizontal distance hd showing top view versus right side view.](../figures/06-04-tree-views.svg "Always pair depth with horizontal distance hd when computing top, bottom, or vertical views.")

## Common Traps

- Computing Top/Bottom View with DFS **without** tracking row depth: a deeper node visited earlier can wrongly hide a shallower node at the same `hd`. BFS naturally visits shallow rows first.
- Leaving heap indices unnormalized in Max Width overflows 64-bit integers at depth 64. Always compute `unsigned long long id = cur_id - level_min;`.
- Including the root or leaves twice in Boundary Traversal.

## Knowledge Check

1. Why does Top View work cleanly with BFS (`if (!mp.count(hd)) mp[hd] = val;`), while plain DFS can get the wrong answer?
2. On a skewed chain of 100 nodes going right, what happens if Max Width computes `2 * id + 2` without subtracting `level_min`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
