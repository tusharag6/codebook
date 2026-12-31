---
sidebar_label: "04 · Union find"
mdx:
  format: md
---

# Lesson 04 — Who is in my group now?

> **Chapter 11** · **Phase 1** · **Estimated time**: 25 min

## 1. Roads built one by one
A country starts with `100,000` towns and no roads. After each new road, Bea must print the number of separate groups and the size of the largest. A DFS after every road costs `10^10` steps. Roads are only added. Can the groups be updated instead?

## 2. Why union-find?
**Union-find**, also called a disjoint set union (DSU), maintains groups under two operations: "which group is `x` in?" and "merge the groups of `a` and `b`". Both take almost constant time.

## 3. A forest of parents
Each group is a tree, and its root names the group.

Draw each item with an arrow to its parent. Call the operation that follows arrows to the representative `find`. On merging two groups, which two arrows are eligible to change? If both names already lead to the same root, what must stay unchanged?

Start with `parent[i] = i` and `size_[i] = 1`. Hanging the smaller tree under the larger keeps trees shallow; shortening paths during `find` flattens them further. Together each operation costs nearly `O(1)` on average.

## 4. Five towns
Roads `1-2`, `3-4`, `2-4`, `1-3`.

![Five towns merging into groups as roads are added, ending with one group of four and one town alone.](../figures/11-04-union-find.svg "Merge whole groups by linking one root to another")

```text
road    groups                    count   largest
start   {1}{2}{3}{4}{5}           5       1
1-2     {1,2}{3}{4}{5}            4       2
3-4     {1,2}{3,4}{5}             3       2
2-4     {1,2,3,4}{5}              2       4
1-3     already together          2       4
```

The count drops by one exactly when `unite` returns `true`. The largest is updated with `size_[a]` after a merge.

A road that joins two towns already together closes a **cycle**. Keeping only the roads where `unite` succeeds, after sorting roads by cost, builds the cheapest network connecting everything: **Kruskal's algorithm**.

Follow `find` on a longer chain to see the shortening. Suppose `4` points to `3`, `3` to `2`, `2` to `1`, and `1` is the root. `find(4)` first sets the parent of `4` to its grandparent `2`, then moves to `2`. There it sets the parent of `2` to `1`, which it already was, and reaches the root. The next `find(4)` takes two steps instead of three, and the groups are exactly as before.

Why union by size helps on its own: a node's depth grows only when its tree is attached under another, and that happens only if its group is the smaller one, so the new group is at least twice as large. A group can double at most about `17` times before passing `100,000`. So no path is ever longer than that, even without the shortening step. Using both together brings the average cost down to an amount that behaves like a small constant.

## 5. Trade-offs and misconceptions
- **"Set `parent[b] = a` without finding roots."** That moves one node, not its group.
- **"`parent[x]` is the group name."** Only `find(x)` is.
- **"It can split groups."** It cannot. For removals, process the events backwards so that removals become additions, an offline trick from Lesson 03.
- **Trade-off:** DFS is enough when all edges are known before the first question. Union-find is for questions between additions.

Do not call a variable `size` when using the standard library, which already defines that name; the underscore avoids the clash.

## 6. Knowledge Check

1. After roads `1-2`, `2-3`, `4-5` on 6 towns, what are the count and largest?
2. Why does `unite(a, b)` return `false`, and what does it mean for the graph?
3. A road network is given in full with one question at the end. DFS or union-find, and why?

## 7. Micro-exercise

Given equality statements like `a=b` followed by one inequality, decide whether they can all hold. Use union-find over letters. A good answer shows a consistent case and a contradiction.

## 8. Feedback and correction

Send both cases with `READY`. Your instructor will put the inequality in the middle of the list. If order changed your answer, process all equalities first.
