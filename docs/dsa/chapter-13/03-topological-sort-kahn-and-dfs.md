---
sidebar_label: "03 · Topological sort Kahn and DFS"
mdx:
  format: md
---

# Lesson 03 — Topological Sort (Kahn's BFS & DFS Post-Order)

> **Chapter 13** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A course catalogue lists prerequisites. An order must satisfy every arrow. If work remains but no course can start, inspect the unresolved dependencies.

**Micro-exercise · 5 minutes** — For A→C, B→C, C→D list possible first courses. Add D→B and identify the blocked group.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Prerequisites, build order, task scheduling, or character precedence rules (`a` must appear before `b`) → **Topological Sort** on a **Directed Acyclic Graph (DAG)**.

- **Kahn's BFS invariant**: Maintain `indeg[v]` = number of remaining prerequisites. Only nodes with `indeg == 0` are ready and pushed to the queue.
- Popping `u` decrements `indeg[v]` for each outgoing edge `u -> v`.
- **Cycle bonus**: If a directed cycle exists, its nodes never reach `indeg == 0`, so `order.size() < V`.
- **DFS post-order**: Push `u` onto a stack **after** visiting all outgoing neighbors, then reverse the stack (only valid if you also verify no cycle).

![Directed prerequisite graph with indegrees 0, 1, 1, 2 and queue steps producing topological order 0, 1, 2, 3.](../figures/13-03-topo-kahn.svg "Node 3 enters the queue only after both incoming edges drop its indegree from 2 to 0.")

## Common Traps

- Reversing the edge direction for prerequisites (`[course, prereq]` means edge `prereq -> course`, not `course -> prereq`).
- Duplicate edges in input double-count `indeg[v]` only if you forget to add both to `adj[u]` and `indeg[v]` consistently (or dedup when needed, as in Alien Dictionary).
- Using DFS post-order without a 3-color cycle check silently returns a bogus order on cyclic graphs.

## Knowledge Check

1. If `n = 4` and edges are `0 -> 1`, `1 -> 2`, `2 -> 1`, `3 -> 0`, which nodes appear in `order` before Kahn's queue empties?
2. Which algorithm (Kahn's or DFS) trivially gives the **lexicographically smallest** topological order with a small container swap?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
