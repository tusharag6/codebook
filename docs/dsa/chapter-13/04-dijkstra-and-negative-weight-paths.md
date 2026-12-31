---
sidebar_label: "04 · Dijkstra and negative weight paths"
mdx:
  format: md
---

# Lesson 04 — Dijkstra, Bellman-Ford & Floyd-Warshall

> **Chapter 13** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A courier pays tolls and sometimes receives a rebate. Fewest roads and cheapest journey can disagree. Relaxing an edge means checking whether travelling through its start improves the best known cost to its end.

**Micro-exercise · 5 minutes** — For S→A costing 6, S→B costing 2 and B→A costing 3, compare direct and indirect travel. Replace the last cost with −3 and reconsider which guarantees apply.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Three separate traces

Study one trace per sitting. Use V for the number of places and E for the number of directed connections. A route cost is the sum of its edge weights. Infinity means no route is known.

### A · Dijkstra with nonnegative costs

From S there is a direct fare of 8 to A and 3 to B. B to A costs 2. The first offers are A at 8 and B at 3. Taking the cheaper stop B produces an offer of 5 for A. The old offer of 8 can still be waiting. Explain why it should no longer trigger work. What stops a later detour through a more expensive stop from making 5 cheaper?

### B · Bellman–Ford with rebates

Scan B→C (−2), A→B (4), S→A (1) in that order. Initially only S has a price. The first sweep reaches A at 1. The next reaches B at 5. The third reaches C at 3. A sweep means considering every edge once. Reverse the scan order and predict the number of sweeps that change a price. Explain why an unreachable rebate must be ignored.

### C · Floyd–Warshall for every pair

A→C costs 11. A→B costs 4 and B→C costs 3. Before allowing stops, the A,C entry is 11. When B becomes an allowed intermediate stop the entry drops to 7. Draw the three-by-three table. Which other entries can change if you also add C→A for 1? Allow one additional intermediate stop per phase.

## Revision · what must stay true

Pick the shortest-path algorithm strictly by **edge weights** and **query shape**:

| Case | Algorithm | Time |
| --- | --- | --- |
| Unweighted edges | BFS | `O(V + E)` |
| Non-negative weights, single source | **Dijkstra** (min-heap) | `O((V + E) log V)` |
| Negative weights / negative cycle check | **Bellman-Ford** | `O(V * E)` |
| All-pairs, small `V <= 500` | **Floyd-Warshall** | `O(V^3)` |

- **Dijkstra invariant**: When `(d, u)` is popped from a min-heap with `d == dist[u]`, no future path through unpopped nodes can beat `d` **only if all edges are `>= 0`**. Always skip stale entries (`if (d > dist[u]) continue;`).
- **Bellman-Ford**: Relax all edges `V - 1` times. A relaxation still improving `dist[v]` on pass `V` proves a **reachable negative cycle**.
- **Floyd-Warshall**: Intermediate vertex `k` **must** be the outermost loop, and guard against `INF + negative`.

![Weighted graph showing why Dijkstra locks node 1 at distance 2 too early when negative edge 2 to 1 of weight minus 5 exists.](../figures/13-04-dijkstra-bellman.svg "Bellman-Ford relaxes edge 2 to 1 and finds the true shorter path 0 to 2 to 1 with cost minus 1.")

*Cross-link: For contest BFS shortest paths, see [CP Chapter 08 — BFS Shortest Paths](../../cp/chapter-08/03-bfs-shortest-paths.md).*

## Common Traps

- Forgetting `if (d != dist[u]) continue;` degrades Dijkstra when nodes are pushed multiple times.
- Using `INT_MAX` as `INF` overflows when adding `w` (or in Floyd-Warshall `INF + INF`). Use `long long INF = 4e18` and check `dist[u] < INF` before relaxing.
- Putting `k` as the innermost loop in Floyd-Warshall breaks the DP invariant (intermediate vertices `{0..k}`).

## Knowledge Check

1. Why does Bellman-Ford stop after `V - 1` passes for any graph with no negative cycles?
2. In Floyd-Warshall with negative edges and no negative cycles, why must you guard `if (d[i][k] < INF && d[k][j] < INF)`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
