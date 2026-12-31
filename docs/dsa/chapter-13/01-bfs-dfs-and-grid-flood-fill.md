---
sidebar_label: "01 · BFS DFS and grid flood fill"
mdx:
  format: md
---

# Lesson 01 — BFS, DFS & Multi-Source Grid Flood Fill

> **Chapter 13** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A wet floor plan uses squares as locations and shared sides as connections. Counting rooms requires remembering which squares already belong to a room. A queue serves the oldest pending item, a stack the newest.

**Micro-exercise · 5 minutes** — Draw rows 100,010,011. Count regions under side-only and diagonal rules. Mark the instant each cell becomes discovered.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Reachability, connected components, cloning nodes, or **minimum steps in an unweighted graph/grid** → **BFS or DFS** with a `visited` guard.

- **Single-source vs multi-source BFS**: When multiple starting cells spread simultaneously (e.g., rotten oranges, walls and gates), push **all** initial sources into the queue at distance `0` before the first pop.
- **Core invariant**: Mark a node/cell visited **at push time** (not pop time) so it is enqueued at most once and memory stays `O(V)`.
- **Clone Graph**: Map `oldNode* -> newNode*` **before** recursing into neighbors so cycles terminate cleanly.

![Four by three grid showing two rotten orange sources spreading in wave 1 and wave 2 using multi-source BFS.](../figures/13-01-bfs-dfs-grid.svg "Seeding both rotten sources at t = 0 guarantees every cell receives its minimum distance.")

*Cross-link: For CSES/Codeforces grid BFS and connected-component drills, see [CP Chapter 08 — Grids as Graphs](../../cp/chapter-08/05-grids-as-graphs.md).*

## Common Traps

- Marking `visited` on pop instead of push causes exponential duplicate queue entries on dense grids.
- Forgetting the `&& fresh > 0` guard adds one extra minute after the last wave finishes.
- Calling DFS on a `1000 x 1000` snake grid can overflow the call stack — prefer iterative BFS/DFS.

## Knowledge Check

1. What happens in Rotten Oranges if you run a separate BFS from each rotten cell instead of seeding all of them together?
2. If the grid begins with one rotten orange and no fresh fruit, how many minutes must pass? Explain when to check this condition.

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
