---
sidebar_label: "03 · Diameter"
mdx:
  format: md
---

# Lesson 03 — The longest path

> **Chapter 09** · **Phase 1** · **Estimated time**: 25 min

## 1. The two farthest offices
Offices are linked by cables forming a tree. Sol must find the greatest number of cables between any two offices. A BFS from each of `200,000` offices is `4 * 10^10` steps. How few searches are enough?

## 2. Why is there a shortcut?
The length of the longest path in a tree is its **diameter**. In a tree, the farthest node from **any** starting node is one end of some longest path. So one search finds an end, and a second from there finds the other.

## 3. Two searches
1. From any node, BFS and take a farthest node `a`.
2. From `a`, BFS and take the largest distance. That is the diameter.

Write both searches with the BFS of Chapter 08. Keep the distances, and pick a node with the largest one.

BFS takes nodes in order of distance, so the last one taken is among the farthest. Total `O(n)`.

## 4. A tree with two branches
Edges `1-2, 2-3, 3-4, 4-5, 3-6, 6-7, 7-8`.

![A tree with a main chain and a side chain where the farthest node from one is eight and the longest path has five edges.](../figures/09-03-diameter.svg "The farthest node from anywhere is an end of a longest path")

```text
from 1: farthest is 8 (1-2-3-6-7-8, distance 5)
from 8: farthest is 1, distance 5; 5 is at distance 5 too
diameter = 5
```

Why is the first jump right? Suppose the farthest node from the start were not an end of a longest path. Then that path and the route to the farthest node could be joined into an even longer one, which is impossible.

The other method is the bottom-up one of Lesson 02: at each node, find the longest path whose **highest** node is that node: join its two tallest children, counting a missing child as nothing. Every path has exactly one highest node, so the maximum over all nodes is the diameter.

The bottom-up method on the same tree: the height of a leaf is `0`. Going up the main chain from node 5, node 4 has height 1. Going up the branch from node 8, node 7 has height 1 and node 6 has height 2. Node 3 therefore has two child heights, `1` through node 4 and `2` through node 6, giving a path of `(1 + 1) + (2 + 1) = 5` edges through it. No other node does better, so both methods agree on `5`.

Before writing any code, draw a small tree on paper and guess its longest path by eye. Then start a search from an inner node and see which node comes out farthest. Do it again from a leaf. In both cases the node found is one end of a longest path, although the two searches may find different ends.

## 5. Trade-offs and misconceptions
- **"Two searches work on any graph."** Only on trees. With cycles the result can be too small.
- **"The diameter passes through the root."** Not necessarily: it may lie inside one subtree.
- **"There is only one longest path."** There can be many of equal length.
- **Trade-off:** two BFS runs are easy to remember. The bottom-up version generalises to weighted nodes with negative values, where the two-search argument fails.

The answer counts **edges**. If a statement asks for the number of nodes on the longest path, add one.

## 6. Knowledge Check

1. What is the diameter of a star with 10 nodes? Of a chain with 10 nodes?
2. In the example tree, which pairs of nodes are exactly 5 apart?
3. A tree has one node. What do the two searches return?

## 7. Micro-exercise

Compute the diameter of your own 8-node tree by hand, then by the program. Draw it so that the longest path avoids node 1. A good answer shows both values.

## 8. Feedback and correction

Send the tree and values with `READY`. Your instructor will add a leaf and ask if the diameter can grow by 2. If your program answered from node 1 only, say why one search is not enough.
