---
sidebar_label: "02 · Height diameter and max path"
mdx:
  format: md
---

# Lesson 02 — Height, Diameter & Max Path Sum

> **Chapter 06** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

An engineer wants the longest cable route anywhere in a network without cycles. A parent can extend a single branch, while a route ending inside the network can use two. Distinguish what travels upward from what is reported.

**Micro-exercise · 5 minutes** — Sketch a root with one child that forks into two long chains. Mark the best path and the part the root can extend.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Whenever a path may **turn at any node** (left subtree → node → right subtree), separate two values inside one postorder DFS:

- **Update global best** using **both** sides: `best = max(best, node_val + left + right)`.
- **Return to parent** only **one** side: `return node_val + max(left, right)` (a valid upward path cannot split into both branches!).
- For **Max Path Sum** with negative node values, clamp child gains with **`std::max(0, dfs(child))`** and initialize `best = INT_MIN` (or `root->val`).

![Postorder split diagram showing a node returning one branch gain upward while updating global best across left, node, and right.](../figures/06-02-diameter-max-path.svg "A path can bend once at a node to update best, but only one straight branch returns to the parent.")

*Cross-link: For general-tree diameter and subtree DP in contests, see [CP Chapter 09 — Tree Diameter](../../cp/chapter-09/03-diameter.md).*

## Common Traps

- Returning `node->val + left + right` to the parent creates an illegal Y-shaped path.
- Initializing `best = 0` in Max Path Sum returns `0` for a single-node tree `[-3]` instead of `-3`.
- Confusing **diameter in edges** (`left + right`) with **diameter in nodes** (`left + right + 1`).

## Knowledge Check

1. On a tree with a single node `-5`, what do `left`, `right`, and `best` equal if `best` starts at `INT_MIN`?
2. How does the **Balanced Binary Tree** check avoid `O(N^2)` recomputation of heights?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
