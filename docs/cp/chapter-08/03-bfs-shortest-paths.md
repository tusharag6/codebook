---
sidebar_label: "03 · BFS shortest paths"
mdx:
  format: md
---

# Lesson 03 — Explore in rings

> **Chapter 08** · **Phase 1** · **Estimated time**: 25 min

## 1. Fewest hops
A message goes from computer `1` to computer `n` through cables. Nadia must use the fewest cables. DFS finds a route of nine cables; there is one with three. What order of visiting finds the short one first?

## 2. Why breadth first?
**Breadth-first search** (BFS) visits all nodes one edge away, then all two away, and so on. The first time it reaches a node is by a shortest path, counted in edges.

It needs a **queue**: a list where you add at the back and take from the front.

## 3. Trace before coding
Use a queue, a line in which the earliest arrival leaves first. Start with the source at distance zero. Record the first offer made to each neighbour, then trace the waiting line before the next removal. What would you save to recover the route?

`-1` means not reached. A node gets its distance when it is **put in** the queue, so it enters only once. Total work is `O(n + m)`.

This assumes every edge costs the same. With different lengths, BFS gives wrong answers, and you need Dijkstra's method, outside this Track for now.

## 4. Rings around node 1
Edges: `1-2, 1-3, 2-4, 3-4, 4-5`.

![Nodes grouped by distance from node one, zero, one, two and three edges away.](../figures/08-03-bfs-shortest-paths.svg "The queue finishes one ring before starting the next")

```text
take 1: add 2 (d=1), 3 (d=1)
take 2: add 4 (d=2)
take 3: 4 already set
take 4: add 5 (d=3)
dist: 0 1 1 2 3
```

To print the path itself, record for each node **which node reached it** first. Starting at the target and following those records leads back to the start; reverse the list. The Chapter's Task asks for exactly that, so work out the details yourself.

If the target still has `-1`, no path exists, and the statement says what to print.

A useful invariant explains why the first visit is shortest: the queue only ever holds nodes of two neighbouring distances, `d` in front and `d + 1` behind. Every node at distance `d` is taken before any at `d + 1`, so a node is first discovered from the smallest possible distance. Nothing found later can improve it. If some edges cost more than others, this order breaks: a route with more edges can be cheaper, and the first visit is no longer final.

## 5. Trade-offs and misconceptions
- **"Mark when taken from the queue."** Then a node can be queued many times, and on large graphs this is far too slow.
- **"A stack works the same."** A stack gives DFS order, and distances are no longer shortest.
- **"BFS handles weighted edges."** Only when all weights are equal.
- **Trade-off:** BFS uses a queue that can hold a whole ring of nodes; DFS uses a stack as deep as the path. Either costs `O(n)` memory in the worst case.

BFS works on any set of **states** with moves of equal cost, not only maps. A lock with three digits, where one move turns one wheel by one, is a graph with 1,000 nodes, and BFS finds the fewest turns.

To find distances from several starting points at once, put all of them in the queue with distance `0` before the loop. Lesson 05 uses this.

## 6. Knowledge Check

1. Add the edge `1-5` to the example. What are all distances now?
2. In what order are nodes taken from the queue for edges `1-2, 1-3, 2-4` ?
3. Why can a DFS path from 1 to 5 be longer than the BFS path?

## 7. Micro-exercise

A counter shows a number. One press adds `1` or doubles it. Use BFS to find the fewest presses from `1` to `n <= 1000`. Print the answers for `n = 2` to `12`. A good answer describes a node and its two edges.

## 8. Feedback and correction

Send the answers with `READY`. Your instructor will add a subtract button and ask what bounds you need. If your queue never empties, say which states you allow.
