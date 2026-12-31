---
sidebar_label: "06 · Strongly connected components Kosaraju"
mdx:
  format: md
---

# Lesson 06 — Strongly Connected Components (Kosaraju's)

> **Chapter 13** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

One-way streets let you reach the market without a way back. A strongly connected group requires a route in both directions between every pair.

**Micro-exercise · 5 minutes** — Draw A↔B, B→C, C↔D. Mark mutually reachable groups. Add D→A and reassess.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

In a **directed** graph, two vertices `u` and `v` are in the same **Strongly Connected Component (SCC)** iff `u` can reach `v` **and** `v` can reach `u`.

- **Why naive DFS fails**: A single DFS starting in an upstream SCC leaks out along one-way edges into downstream SCCs.
- **Kosaraju's 2-pass invariant**:
  1. Run DFS on `G` and push each vertex onto `order` **on exit** (post-order finish time). The node finishing last sits in a **source SCC** of the condensation DAG.
  2. Reverse every edge to form `G^T`. In `G^T`, source SCCs become **sink SCCs** (zero outgoing edges!).
  3. Pop vertices from `order` in reverse finish order and run DFS on `G^T`. Each DFS starting at an unvisited vertex stays trapped inside exactly one SCC.

![Directed graph G with cycle 0-1-2 bridging to cycle 3-4 alongside reversed graph G transpose isolating two SCCs.](../figures/13-06-kosaraju-scc.svg "Reversing the bridge edge traps pass 2 DFS inside SCC 0, 1, 2 without leaking into 3, 4.")

## Common Traps

- Running pass 2 on `adj` instead of `rev` (or forgetting to reverse the order of `order`).
- Forgetting to reset `vis` between pass 1 and pass 2 returns `0` SCCs.
- Expecting Tarjan/Kosaraju SCCs on an **undirected** graph — in undirected graphs, SCCs are just connected components.

## Knowledge Check

1. In `G` with SCC `A -> B`, why does `A` always have a vertex with a strictly later finish time than every vertex in `B`?
2. What happens to `scc_count` if you run pass 2 on `rev` in **forward** finish order (`i = 0` to `n - 1`) instead of reverse?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
