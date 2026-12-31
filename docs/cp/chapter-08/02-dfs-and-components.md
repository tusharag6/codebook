---
sidebar_label: "02 · DFS and components"
mdx:
  format: md
---

# Lesson 02 — Go deep, mark as you go

> **Chapter 08** · **Phase 1** · **Estimated time**: 25 min

## 1. How many roads are missing?
A country has `n` cities and some roads. Marta must add as few roads as possible so every city can reach every other. Looking at the map shows three separate groups, so two roads. How does a program see the groups?

## 2. Why a traversal?
To find what is reachable from a node, visit its neighbours, then theirs, and never visit one twice. That is a **traversal**.

**Depth-first search** (DFS) follows one path as far as it can, then backs up. It is the recursion of Chapter 03 on a graph.

## 3. Trace before coding
On paper, mark a town as soon as a visit begins. Write each unfinished visit on a separate line. When a neighbour has already been entered, explain why following that edge again adds no town.

Now consider the rest of the graph.

After a visit finishes, inspect the marks. Which town should start another visit? What does the number of starts tell you?

Each node is entered once and each edge looked at twice, so `O(n + m)`.

The visited mark is set **on entry**, before any recursive call. Without it, two joined nodes would call each other forever.

## 4. Seven cities
Roads: `1-2, 2-3, 4-5, 6-7`.

![Seven cities in three groups labelled one, two and three by the traversal.](../figures/08-02-dfs-and-components.svg "Start a new search from every node still unvisited")

```text
u = 1 unvisited -> component 1: visits 1, 2, 3
u = 2, 3 visited
u = 4 unvisited -> component 2: visits 4, 5
u = 6 unvisited -> component 3: visits 6, 7
count = 3, roads needed = 3 - 1 = 2
```

Why `count - 1`? Each new road can join at most two groups into one, lowering the count by one. Which pairs to join is for you to work out in the Chapter's Task.

The label array answers "can `a` reach `b`?" in one comparison afterwards: `comp[a] == comp[b]`. That serves `200,000` such questions after a single traversal.

Depth can reach `n` when the graph is one long chain. Most judges allow this for `n = 10^5`; if a program crashes on large chains, replace recursion with a `vector` used as a stack.

The same seven cities show what the order of visits looks like. Starting at city 1, the call reaches 2, and from 2 it reaches 3. City 3 has no unvisited neighbour, so the call returns to 2, then to 1. Each return resumes the loop where it stopped. The call stack therefore records the path from the start to the current city, which is why its greatest depth is the length of the longest path the search happens to follow, not the number of cities overall.

## 5. Trade-offs and misconceptions
- **"DFS finds the shortest path."** It finds some path. Lesson 03 finds the shortest.
- **"One call from node 1 visits everything."** Only its component.
- **"Use a set for visited."** A vector indexed by node is faster and simpler.
- **Trade-off:** recursion is short; an explicit stack is safer for very deep graphs.

A DFS also detects cycles in an undirected graph: meeting an already visited neighbour that is not the node you came from means a second route exists. Pass the parent as an argument for that.

The same traversal on a grid, where neighbours are the four adjacent cells, counts rooms or islands.

## 6. Knowledge Check

1. For edges `1-4, 4-2, 3-5` with `n = 6`, list the components and the roads needed.
2. Why is each undirected edge examined twice?
3. What happens if `comp[u] = id` is moved after the loop?

## 7. Micro-exercise

Write the traversal with your own stack instead of recursion and run it on a chain of `100,000` nodes. A good answer says where you mark a node and prints the component count.

## 8. Feedback and correction

Send the code with `READY`. Your instructor will ask for the size of the largest component. If your stack holds a node many times, check when you mark it.
