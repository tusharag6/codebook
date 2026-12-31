---
sidebar_label: "01 · Priority queues"
mdx:
  format: md
---

# Lesson 01 — Always the smallest next

> **Chapter 11** · **Phase 1** · **Estimated time**: 20 min

## 1. Glue the planks
A carpenter joins planks two at a time, and joining costs the sum of their lengths. Zed must minimise the total. After each join a new plank appears. Sorting once is not enough. What keeps the two shortest at hand?

## 2. Why a priority queue?
A **priority queue** holds items and always gives the largest, or the smallest, quickly, even while new items arrive. Adding and removing cost `O(log n)`, reading the top `O(1)`.

It is implemented as a **heap**, a partial order that keeps only the top correct.

## 3. The operations
```cpp
priority_queue<int> big;                 // largest on top
priority_queue<long long, vector<long long>, greater<long long>> small;

small.push(8);
small.push(3);
cout << small.top();   // 3
small.pop();           // removes 3
```

C++ puts the **largest** on top by default. `greater<...>` reverses that. Calling `top` or `pop` on an empty queue is undefined behaviour, so check `empty()`.

It gives no access to other items: no search, no removal from the middle.

## 4. Joining 8, 3, 5, 2
Always join the two shortest.

![Four planks joined two shortest at a time with costs five, ten and eighteen.](../figures/11-01-priority-queues.svg "Take the two smallest, put their sum back")

```text
queue        join      cost   total
2 3 5 8      2 + 3     5      5
5 5 8        5 + 5     10     15
8 10         8 + 10    18     33
18           done
```

Joining longest first costs `13 + 16 + 18 = 47`. A short plank joined early is counted again in every later join, so the short ones should be the ones counted often. This is the greedy exchange argument of Chapter 04.

With `n` planks there are `n - 1` joins, each three queue operations: `O(n log n)`. Totals pass `int` easily.

For pairs, `priority_queue<pair<int,int>>` compares the first field, then the second. That gives "the earliest finishing room and its number" in one structure, which is how rooms or machines are assigned to arriving jobs.

In code, the joining loop is short to describe: while more than one plank remains, take the top, remove it, take the new top, remove it, add the two to a running total, and push their sum. Keep the total and the queue in `long long`, because with `200,000` planks of length `10^9` the joined lengths pass `2 * 10^14`. If only one plank exists at the start, the loop never runs and the cost is `0`, a case worth testing before submitting.

Check the plank answer on three planks, `2, 3, 4`: join 2 and 3 for 5, then 5 and 4 for 9, total 14.

## 5. Trade-offs and misconceptions
- **"A `set` does the same."** It can, and also allows removing any item, but `set` drops duplicates. Use `multiset` for repeats.
- **"Looping over the queue prints sorted order."** There is no loop. Pop one at a time.
- **"Re-sorting a vector after each join is fine."** That is `O(n^2 log n)`.
- **Trade-off:** heaps are fast and simple but only see the top.

To remove items that are no longer valid, leave them in and discard them when they reach the top and fail a check. This is called lazy removal.

To keep the `k` largest values of a stream, use a queue with the smallest on top and pop whenever its size passes `k`.

## 6. Knowledge Check

1. Compute the minimal joining cost for `4, 4, 4, 4`.
2. What does `big.top()` give after pushing `8, 3, 5` and popping once?
3. How would you keep the three largest scores seen so far?

## 7. Micro-exercise

Simulate a print shop: jobs have a priority and a name, and the highest priority prints first, earliest arrival on ties. Read commands `add` and `print`. A good answer shows two equal priorities printing in arrival order.

## 8. Feedback and correction

Send code and run with `READY`. Your instructor will ask to raise a waiting job's priority. If ties printed in name order, add an arrival number.
