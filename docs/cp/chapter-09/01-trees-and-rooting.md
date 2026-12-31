---
sidebar_label: "01 · Trees and rooting"
mdx:
  format: md
---

# Lesson 01 — No cycles, one path

> **Chapter 09** · **Phase 1** · **Estimated time**: 20 min

## 1. Who reports to whom
A company has `200,000` employees, each with one boss except the director. Quin is asked how deep the chain is below the director. Following each person's bosses upward can take `10^10` steps. What shape is this, and how is it walked once?

## 2. Why trees are special
A **tree** is a connected graph with no cycle. With `n` nodes it has exactly `n - 1` edges, and between any two nodes there is exactly one path.

That single path removes all choice: no visited array is needed beyond remembering where you came from.

## 3. Rooting a tree
Pick one node as the **root**. Each other node then has one **parent**, the neighbour toward the root, and the rest are its **children**. A node with no children is a **leaf**. The **depth** of a node is its distance from the root.

```cpp
vector<vector<int>> adj;
vector<int> depth;   // after reading n: adj.resize(n + 1); depth.assign(n + 1, 0);

void walk(int u, int parent) {
    for (int v : adj[u]) {
        if (v == parent) continue;
        depth[v] = depth[u] + 1;
        walk(v, u);
    }
}
```

Call `walk(1, 0)`, where `0` is not a real node. Skipping the parent is enough to never go back. The cost is `O(n)`.

If the input gives "the boss of node `i`" for each `i >= 2`, store a child under its boss and no parent check is needed.

## 4. Six nodes
Edges: `1-2, 1-3, 2-4, 2-5, 5-6`.

![A rooted tree listed by depth with node one at the top and node six three levels down.](../figures/09-01-trees-and-rooting.svg "Rooting gives every node one parent and a depth")

```text
node     1   2   3   4   5   6
parent   -   1   1   2   2   5
depth    0   1   1   2   2   3
leaves   3, 4, 6
```

The greatest depth, the **height** of the tree, is `3`.

Choosing a different root changes parents and depths but not the edges. Rooted at `6`, the depth of node `3` becomes `4`: the path `6-5-2-1-3` has four edges.

Values computed on the way **down**, such as depth or the sum from the root, are set before the recursive call. Values that depend on children are computed **after** it, which is the next Lesson.

Trace `walk(1, 0)` on the six nodes. From 1 it visits 2 with depth 1. Node 2 lists neighbours 1, 4 and 5: it skips 1, the parent, sets depth 2 for node 4, which has no other neighbour, then depth 2 for node 5, and from 5 depth 3 for node 6. Back at node 1, node 3 gets depth 1. Every node is entered exactly once and every edge is looked at from both ends, once to descend and once to be skipped.

## 5. Trade-offs and misconceptions
- **"Any graph with `n - 1` edges is a tree."** Only if it is also connected. A triangle plus a lone node has 4 nodes and 3 edges.
- **"A tree is a binary tree."** Here a node may have any number of children.
- **"Use a visited array."** It works, but the parent check is enough.
- **Trade-off:** recursion depth equals the height, which can be `200,000` for a chain. If that crashes, process nodes in BFS order with a loop.

A **forest** is several trees: a graph with no cycles that need not be connected. Loop over unvisited nodes to root each one.

## 6. Knowledge Check

1. For the tree above rooted at `2`, give the depth of every node.
2. How many leaves does a star with 10 nodes have when rooted at its centre? At a leaf?
3. A connected graph has 7 nodes and 7 edges. Is it a tree? How do you know?

## 7. Micro-exercise

Read a tree and print the number of nodes at each depth from the root `1`. Test on a chain and on a star. A good answer shows both outputs.

## 8. Feedback and correction

Send the two outputs with `READY`. Your instructor will ask for the deepest leaf with the smallest number. If your walk loops forever, check the parent test.
