---
sidebar_label: "05 · DSU and minimum spanning trees"
mdx:
  format: md
---

# Lesson 05 — DSU (Union-Find) & Minimum Spanning Trees

> **Chapter 13** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A town wants every building connected cheaply. A cheap route from one building may require expensive roads overall. A component is a group already connected by chosen roads.

**Micro-exercise · 5 minutes** — Sketch a triangle with costs 2,3,4. Compare total road cost with the shortest routes from the vertex touching 3 and 4.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Dynamic connectivity ("are `u` and `v` in the same component?", "first edge creating a cycle") or **minimum total weight to connect all nodes** → **DSU + Kruskal's** or **Prim's MST**.

- **DSU optimizations**: Combining **path compression** (`parent[x] = find(parent[x])`) with **union by size/rank** achieves amortized `O(alpha(N))` per operation (practically constant).
- **Kruskal's invariant**: Sort edges by weight ascending; add edge `(u, v, w)` iff `dsu.unite(u, v)` returns `true` (meaning it bridges two separate components and creates no cycle).
- **Prim's invariant**: Grow one connected tree from node `0` using a min-heap, always popping the lightest edge reaching an unvisited vertex.

![Four-node weighted graph with sorted edges showing Kruskal accepting weights 1, 2, 3 and rejecting weight 4 because DSU finds same root.](../figures/13-05-dsu-mst.svg "Accepting V minus 1 non-cycle edges yields a minimum spanning tree of total weight 6.")

*Cross-link: For DSU offline queries and greedy exchange proofs, see [CP Chapter 11 — Union-Find](../../cp/chapter-11/04-union-find.md).*

## Common Traps

- Calling `parent[x]` directly instead of `find(x)` breaks connectivity checks before paths are compressed.
- Forgetting to check `edges_used == n - 1` in Kruskal's silently returns a spanning **forest** weight on disconnected graphs.
- Confusing MST with Shortest Path Tree: MST minimizes **total edge sum**, not distance from a source node.

## Knowledge Check

1. What happens in `unite(a, b)` if you forget `if (a == b) return false;`?
2. On a disconnected 5-node graph with 2 components, how many times does `dsu.unite` return `true` during Kruskal's?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
