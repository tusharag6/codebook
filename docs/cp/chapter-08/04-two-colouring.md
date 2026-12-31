---
sidebar_label: "04 · Two colouring"
mdx:
  format: md
---

# Lesson 04 — Split into two teams

> **Chapter 08** · **Phase 1** · **Estimated time**: 20 min

## 1. No friends on the same team
Some pupils are friends. Olu must split them into two teams so that no two friends share a team, or say it cannot be done. With `100,000` pupils, trying all splits is `2^100000`. What forces the answer?

## 2. Why is there no choice?
Once one pupil is put on team 1, every friend must be on team 2, their friends on team 1, and so on. A whole component is decided by its first choice.

A graph that can be split this way is **bipartite**.

## 3. The method
Traverse each component, giving every newly reached node the opposite colour. If an edge joins two nodes of the same colour, stop: impossible.

Call the decision to start a traversal with colour c at node u `paint(u, c)`. Track the current node, its colour and the colour demanded of each neighbour. Can an existing assignment meet that demand?

`3 - c` swaps `1` and `2`. Begin a traversal at every still-unpainted node. The cost is `O(n + m)`.

## 4. A square and a triangle
![A four node cycle coloured alternately succeeds while a three node cycle ends with two equal colours joined.](../figures/08-04-two-colouring.svg "An odd cycle cannot alternate")

```text
square 1-2-3-4-1:  1:red  2:blue  3:red  4:blue   all edges mixed -> yes
triangle 1-2-3-1:  1:red  2:blue  3:red, but 3-1 joins red to red -> no
```

The triangle fails because going round an **odd** cycle flips the colour an odd number of times, returning to the start with the wrong colour. A graph is bipartite exactly when it has no cycle of odd length.

Start colours in separate components independently. The teams from one component do not restrict another.

The colouring also serves as a proof: print the colours, and anyone can check every edge in `O(m)`.

A grid is always bipartite: the chessboard colouring, `(row + column) % 2`, gives neighbours opposite colours. That is the parity invariant from Chapter 04.

Trace the square by hand. `paint(1, 1)` looks at node 2, which is unpainted, and calls `paint(2, 2)`. That sees node 1 with colour 1, different from its own, and goes on to node 3 with colour 1, then node 4 with colour 2. Node 4 is next to node 1: colours 2 and 1 differ, so nothing fails and every call returns `true`. In the triangle, the third node gets colour 1 and then finds node 1, also colour 1, and `false` travels back up through all the calls.

## 5. Trade-offs and misconceptions
- **"Check only from node 1."** Other components stay unchecked and unpainted.
- **"Three teams work the same way."** Deciding three colours is far harder: no fast method is known for general graphs.
- **"A cycle means impossible."** Only an odd cycle.
- **Trade-off:** BFS colouring by distance parity is equivalent and avoids deep recursion.

Wording to watch for: "enemies", "opposite sides", "must be different". Each says an edge forces two different labels.

If the statement allows a pupil to be their own enemy, that single edge makes the split impossible, and the code above detects it.

## 6. Knowledge Check

1. Is a path of five nodes bipartite? What colours does it get?
2. A cycle of six nodes and a cycle of five nodes are separate. Can the whole graph be split?
3. Why does the code not need to repaint anything after a conflict?

## 7. Micro-exercise

Read a graph and, if it is bipartite, print the size of the smaller colour summed over all components; otherwise print `-1`. Explain why you may swap colours per component. A good answer tests two components.

## 8. Feedback and correction

Send code and test with `READY`. Your instructor will add one edge and ask you to predict the result. If you summed colour 1 only, check a component painted the other way.
