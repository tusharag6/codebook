---
sidebar_label: "01 · Heap mechanics and TopK"
mdx:
  format: md
---

# Lesson 01 — Heap Mechanics & Bounded Top-K

> **Chapter 08** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A leaderboard only displays three entrants. Sorting every score again on each arrival wastes comparisons. A heap is a tree whose top supplies one extreme, with no promise of order between siblings.

**Micro-exercise · 5 minutes** — Draw a three-place board after each of 5,2,9,8,1. Mark the score a newcomer must beat. Compare with sorting once at the end.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

A **binary heap** stores a complete tree inside a flat array: `parent = (i - 1) / 2`, `left = 2*i + 1`, `right = 2*i + 2`.

- **Top-K Largest / Frequent**: use a **min-heap of size `K`**, NOT a max-heap of size `N`!
- **Invariant**: the min-heap holds the `K` best elements seen so far, so `pq.top()` is the **weakest** member — ready to be evicted whenever a stronger element arrives.
- Time drops from `O(N log N)` to **`O(N log K)`**, space to **`O(K)`**.

![Min-heap of size 3 processing stream 3, 1, 5, 12, 2 and evicting the smallest root to keep the 3 largest.](../figures/08-01-minheap-topk.svg "Want K largest? Evict the smallest at the top with a min-heap of size K.")

## Common Traps

- Forgetting that C++ `std::priority_queue<int>` is a **max-heap** by default — use `std::greater<int>` for a min-heap.
- For **Kth Smallest** or **K Closest Points**, invert the rule: keep a **max-heap of size `K`** so the farthest/largest candidate is evicted first.
- Pushing all `N` elements before popping gives `O(N log N)` and `O(N)` memory instead of `O(N log K)` and `O(K)`.

## Knowledge Check

1. To find the **K closest points to origin**, should your bounded size-`K` heap be a **min-heap** or a **max-heap**? Why?
2. Why does Floyd's `std::make_heap` build a heap in `O(N)` while pushing `N` elements one by one takes `O(N log N)`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
