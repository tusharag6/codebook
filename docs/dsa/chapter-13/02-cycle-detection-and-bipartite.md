---
sidebar_label: "02 · Cycle detection and bipartite"
mdx:
  format: md
---

# Lesson 02 — Cycle Detection & Bipartite 2-Coloring

> **Chapter 13** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

Two departments require every neighbouring pair to be in different shifts. Following a closed route can return with a contradictory shift. A cycle alone need not create that contradiction.

**Micro-exercise · 5 minutes** — Try assigning two shifts around a triangle and a square. Add an isolated office and say how it gets visited.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Cycle checks differ fundamentally between **undirected** and **directed** graphs — never reuse the undirected `parent` check on a directed graph.

- **Undirected cycle**: An edge `u -- v` to a visited neighbor `v != parent` proves a cycle.
- **Directed cycle (3-color DFS)**: Track `state[u]` as `0` (unvisited), `1` (on current recursion stack), `2` (completely finished). A cycle exists iff you see an edge to a node with `state == 1`.
- **Bipartite (2-coloring)**: A graph is bipartite iff it contains **no odd-length cycle**. Color every unvisited component starting at `0`; neighbor must take `1 - color[u]`.

![Two side-by-side graphs comparing directed 3-color DFS cycle detection with bipartite 2-coloring on an odd triangle.](../figures/13-02-cycle-bipartite.svg "An edge to state 1 means a back-edge cycle; a same-color edge proves an odd cycle.")

*Cross-link: For bipartite contest problems and disconnected graph pitfalls, see [CP Chapter 08 — Two Teams](../../cp/chapter-08/04-two-colouring.md).*

## Common Traps

- Checking only node `0` misses cycles or odd cycles in disconnected components.
- In a directed diamond DAG (`0 -> 1 -> 3`, `0 -> 2 -> 3`), a naive boolean `visited` falsely flags `2 -> 3` as a cycle; `state[3] == 2` shows it is safe.
- Assuming a graph with no self-loops is bipartite — a triangle (`0-1-2-0`) has no self-loops and is not bipartite.

## Knowledge Check

1. On the directed DAG `0 -> 1`, `0 -> 2`, `1 -> 3`, `2 -> 3`, what is `state[3]` when DFS visits `3` from `2`?
2. Why does checking only `v != parent` fail on directed graph `0 -> 1`, `0 -> 2`, `1 -> 2`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
