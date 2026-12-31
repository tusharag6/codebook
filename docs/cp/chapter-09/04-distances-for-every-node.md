---
sidebar_label: "04 · Distances for every node"
mdx:
  format: md
---

# Lesson 04 — Every node's farthest

> **Chapter 09** · **Phase 1** · **Estimated time**: 25 min

## 1. One number per office
Now Tam must print, for **each** office, the distance to the office farthest from it. Running BFS from every office is `O(n^2)` again. The diameter needed two searches. Do two ends help every node?

## 2. Why the ends are enough
Let `a` and `b` be the ends of a longest path. For every node `v`, the farthest node from `v` is at distance `max(dist(a, v), dist(b, v))`.

So three BFS runs answer all `n` questions.

## 3. From idea to program
You already have the tool: the BFS that returns distances. Before writing, answer three questions on paper. Which node does the first search start from? Which distances are worth keeping? What is printed for each node?

Which searches you need, and what to keep from each, is for you to work out in the Chapter's Task.

A full search from every node would repeat almost the same work `n` times. The point of the idea above is that at least one of the two ends attains the maximum distance. Other nodes can tie. At the centre of a star with three leaves, all three leaves are equally far away.

## 4. A small tree
Edges `1-2, 2-3, 3-4, 2-5`. A longest path is `1-2-3-4`, so `a = 4`, `b = 1`.

![Distances from both ends of the longest path for five nodes and the larger value for each.](../figures/09-04-distances-for-every-node.svg "Take the larger of the distances to the two ends")

```text
node       1   2   3   4   5
from a=4   3   2   1   0   3
from b=1   0   1   2   3   2
max        3   2   2   3   3
```

Node `5` is farthest from `4`, three edges away, which the end distances capture.

A more general technique is **rerooting**: compute a value for one root, then move the root across one edge and update the value in `O(1)`. Example: the **sum** of distances to all nodes. If it is `S` at `u`, then at child `v` it is `S - sz[v] + (n - sz[v])`, because `sz[v]` nodes get one step closer and the rest one step farther. One pass from the leaves gives sizes and the first sum; one pass from the root gives all others.

For the sum, the two ends do not help: every node matters, not only the farthest.

Here is the reason the ends are enough, in words. Take any node `v` and walk from it to the longest path, arriving at some node `m`. The longest walk on from `m` cannot leave that path for a branch longer than the remaining half of the path, or that branch would have produced a longer diameter. So from `v`, going through `m` to whichever end is farther is as far as one can get. This argument needs a tree: with cycles there is no single point `m`.

## 5. Trade-offs and misconceptions
- **"The nearer end gives the answer."** Take the maximum of the two.
- **"A leaf's farthest node is always `a`."** It may be either end.
- **"Rerooting recomputes the whole tree."** It changes only what the one edge affects.
- **Trade-off:** the three-search answer is short and specific to farthest distances. Rerooting is longer and works for many sums and maxima.

With `200,000` nodes, sums of distances can reach `2 * 10^10`, so store them in `long long`.

## 6. Knowledge Check

1. For a chain of 5 nodes, give the farthest distance from each.
2. With `n = 5` and the tree above, the sum of distances from node `2` is `5`. What is it from node `3`, using `sz[3] = 2`?
3. Why is one BFS from `a` not enough for all nodes?

## 7. Micro-exercise

Compute the sum of distances from every node of a 5-node tree by hand, then check the rerooting formula on one edge. A good answer shows five sums and one substitution.

## 8. Feedback and correction

Send your sums with `READY`. Your instructor will move the root and ask which sizes change. If your formula gives a negative number, check which side of the edge `sz[v]` counts.
