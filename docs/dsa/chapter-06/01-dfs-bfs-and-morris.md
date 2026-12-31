---
sidebar_label: "01 · DFS BFS and Morris"
mdx:
  format: md
---

# Lesson 01 — DFS, BFS & Morris Traversal

> **Chapter 06** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A directory contains other directories. A tree gives each non-root item one parent. Visiting an entire branch first suits closing folders, while visiting by distance suits printing levels. Save temporary-link traversal for a later pass.

**Micro-exercise · 5 minutes** — Draw A with children B,C and B with child D. Write the visit order by level and then after both children finish.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Pick the traversal that matches the question's shape:

- **BFS level-order**: shortest depth, right/left side view, zigzag, width. Snapshot `int sz = q.size();` before popping each level.
- **DFS (pre / in / post)**: structure checks, subtree aggregation (`O(H)` stack space).
- **Morris inorder (`O(1)` extra space)**: temporarily link the **inorder predecessor's `right`** back to `cur`, traverse left, then **remove the thread** on return so the tree is left unmodified.

![Binary tree showing BFS level bands and a dashed Morris thread from predecessor 4 back up to root 2.](../figures/06-01-tree-traversals.svg "Morris threads must always be restored to nullptr before moving right.")

## Common Traps

- Using `i < q.size()` directly inside the BFS level loop instead of caching `int sz = q.size();` merges levels together.
- Forgetting `pred->right = nullptr;` in Morris leaves a cycle in the tree (infinite loop or crash when freeing memory).
- Forgetting the `pred->right != cur` guard in the inner `while` loops forever on the second visit.

## Knowledge Check

1. In Morris inorder, why is the total time `O(N)` even though there is an inner `while` loop finding `pred`?
2. What changes in the Morris loop to produce **preorder** instead of **inorder**?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
