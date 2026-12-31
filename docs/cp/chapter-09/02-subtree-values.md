---
sidebar_label: "02 · Subtree values"
mdx:
  format: md
---

# Lesson 02 — Answers from the leaves up

> **Chapter 09** · **Phase 1** · **Estimated time**: 25 min

## 1. How many people under each boss?
For every employee, print how many people are below them, directly or indirectly. Rosa counts by walking down from each person, and it times out on a long chain: `n^2 / 2` steps. Each walk repeats work done by another. How is it done once?

## 2. Why bottom up?
The **subtree** of a node is the node with everything below it. Its size depends only on the sizes of its children's subtrees. Compute children first and each value is found once.

## 3. After the recursion
```cpp
vector<int> sz;      // after reading n: sz.assign(n + 1, 0);

void walk(int u, int parent) {
    sz[u] = 1;
    for (int v : adj[u]) {
        if (v == parent) continue;
        walk(v, u);
        // v is complete now: add what it knows to u
    }
}
```

The line after the call is yours to write. When `walk(v, u)` returns, `sz[v]` is final. This order, children before the parent, is **postorder**.

This is a first form of **dynamic programming**: a node's answer is built from stored answers of smaller parts. Chapter 10 studies it in general.

The cost is `O(n)`: each edge is used once.

## 4. The same six nodes
Edges `1-2, 1-3, 2-4, 2-5, 5-6`, root `1`.

![Subtree sizes on six nodes, leaves at one, growing to six at the root.](../figures/09-02-subtree-values.svg "A node is finished only after all its children")

```text
node   children   size
4      none       1
6      none       1
5      6          1 + 1 = 2
2      4, 5       1 + 1 + 2 = 4
3      none       1
1      2, 3       1 + 4 + 1 = 6
```

People below someone is `size - 1`.

The same frame computes other things by changing two lines:

| Want | Start | Combine |
| --- | --- | --- |
| sum of values in subtree | `val[u]` | add the child's |
| maximum in subtree | `val[u]` | take the larger |
| height of subtree | `0` | larger of itself and child + 1 |

Once sizes are known, many questions become quick. Cutting the edge above `v` leaves parts of `sz[v]` and `n - sz[v]` nodes.

Check the total for a sum in the same order. Give the six nodes the values `5, 3, 8, 2, 4, 1` for nodes 1 to 6. Node 6 reports `1`. Node 5 adds it to its own `4` and reports `5`. Node 4 reports `2`. Node 2 has `3 + 2 + 5 = 10`. Node 3 reports `8`. The root gets `5 + 10 + 8 = 23`, which is the sum of all six values. That equality at the root is a cheap test for any subtree computation.

## 5. Trade-offs and misconceptions
- **"Add the child's size before the call."** It is not computed yet.
- **"Count from each node separately."** `O(n^2)` in the worst case.
- **"Sums fit in int."** With `200,000` values of `10^9`, use `long long`.
- **Trade-off:** recursion is clearest. For very deep trees, record the nodes in BFS order and process that list backwards: children always come after parents, so the reverse order finishes them first.

A node can keep more than one value, for example "best if this node is chosen" and "best if it is not". That pair solves problems where neighbouring choices restrict each other.

## 6. Knowledge Check

1. Give the subtree sizes for a chain `1-2-3-4` rooted at `1`, and rooted at `2`.
2. Which edge of the example tree splits it most evenly?
3. Why does processing BFS order backwards compute children first?

## 7. Micro-exercise

For each node print the number of leaves in its subtree. Test on the six-node tree. A good answer states the start value for a leaf and the combine rule.

## 8. Feedback and correction

Send your output with `READY`. Your instructor will ask for the deepest distance below each node. If leaves show `0`, check the start value.
