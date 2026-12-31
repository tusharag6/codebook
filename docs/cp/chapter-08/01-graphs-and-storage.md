---
sidebar_label: "01 · Graphs and storage"
mdx:
  format: md
---

# Lesson 01 — Dots and lines

> **Chapter 08** · **Phase 1** · **Estimated time**: 20 min

## 1. Who can reach whom?
A network has `100,000` computers and `200,000` cables. Lena must say which machines can talk. A table with a row and column per machine would have `10^10` cells. How else can the cables be stored?

## 2. Why graphs?
A **graph** is a set of **nodes** and a set of **edges**, each edge joining two nodes. Cities and roads, people and friendships and cells and moves are all graphs. One set of methods serves them all.

Edges are **undirected** when they work both ways, and **directed** when they have a direction.

## 3. The adjacency list
For each node, keep the list of its neighbours.

```cpp
int n, m;
cin >> n >> m;
vector<vector<int>> adj(n + 1);
for (int i = 0; i < m; i++) {
    int a, b;
    cin >> a >> b;
    adj[a].push_back(b);
    adj[b].push_back(a);     // leave out if directed
}
```

Memory is `O(n + m)`: each undirected edge appears twice. Looping over one node's neighbours costs its **degree**, the number of edges at that node.

The other choice is an **adjacency matrix**, `n` by `n` cells telling whether two nodes are joined. It answers "is there an edge" in one step and needs `n^2` memory, so only for `n` up to a few thousand.

## 4. Five nodes, four edges
Edges: `1-2, 1-3, 2-3, 4-5`.

![Five nodes where one, two and three form a triangle and four and five are joined separately.](../figures/08-01-graphs-and-storage.svg "Store each node's neighbours, once per direction")

```text
node   neighbours   degree
1      2 3          2
2      1 3          2
3      1 2          2
4      5            1
5      4            1
degrees add to 8 = 2 * 4 edges
```

Nodes `1, 2, 3` can reach each other; `4, 5` form a separate group. Each group is a **connected component**.

The sum of degrees is always twice the number of edges, a handy check on your input code.

Statements number nodes from `1`, so size the vector `n + 1` and leave slot `0` empty. A node with no edges still exists and still counts as a component: it is found by looping over all nodes, not over the edges.

Some terms used later: a **path** is a sequence of nodes joined by edges, and a **cycle** is a path that returns to its start without reusing an edge.

Choosing by numbers: with `n = 100,000` and `m = 200,000`, the lists hold `400,000` entries, a few megabytes. The matrix would hold `10,000,000,000` cells, about 10 GB even at one byte each. Looping over all neighbours of all nodes costs `400,000` steps with lists and `10^10` with a matrix. When `n = 500` and nearly every pair is joined, the matrix is only `250,000` cells and is a reasonable choice. The counts decide, not taste.

## 5. Trade-offs and misconceptions
- **"The input only has each edge once, so store it once."** For undirected graphs you must store both directions.
- **"Use a matrix, it is simpler."** For `10^5` nodes it does not fit in memory.
- **"A graph is connected."** Never assume it. Check, or handle every component.
- **Trade-off:** a matrix is faster to query and wasteful for few edges. The list is the default.

The same input may repeat an edge or join a node to itself. Read the statement: if it allows these, your methods must survive them.

## 6. Knowledge Check

1. For edges `1-2, 2-3, 3-4, 4-1`, write each adjacency list and the degrees.
2. A graph has `n = 10` and no edges. How many components are there?
3. How many entries do all lists hold together for `200,000` undirected edges?

## 7. Micro-exercise

Read a graph and print the node with the largest degree, smallest number on ties, and the number of nodes with degree 0. Test on a graph where a node appears in no edge. A good answer shows input and output.

## 8. Feedback and correction

Send code and run with `READY`. Your instructor will make the edges directed and ask what degree means then. If your isolated node was missed, check your loop range.
