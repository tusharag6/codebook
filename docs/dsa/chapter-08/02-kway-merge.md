---
sidebar_label: "02 · Kway merge"
mdx:
  format: md
---

# Lesson 02 — K-Way Merge & Frontier Min-Heap

> **Chapter 08** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

Several logs arrive already ordered by time. A later record in one log cannot precede that log’s first unread record. This shrinks the set of possible next records.

**Micro-exercise · 5 minutes** — Merge clocks [1,8], [2,2,9] and []. Record each source position and give equal timestamps a stable order.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

When combining **`K` already-sorted streams** (linked lists, arrays, user feeds, range intervals), never concatenate and re-sort in `O(N log N)`.

- **Invariant**: the min-heap contains at most **one active frontier element per stream** (`<= K` entries).
- Pop the global minimum, append it to output, and push **its own next element** (if non-null / in bounds).
- Total time **`O(N log K)`**, auxiliary space **`O(K)`**.

![Three sorted lists with frontier pointers entering a size-3 min-heap, popping global min 1 and refilling with 4.](../figures/08-02-kway-merge.svg "The heap holds only the current head of each non-empty stream, capping heap size at K.")

## Common Traps

- Reversing the comparator polarity: in `std::priority_queue`, returning `a->val < b->val` builds a **max-heap**, not a min-heap.
- Forgetting `if (head)` before pushing silently inserts `nullptr` and segfaults on `a->val`.
- Using `>=` instead of `>` in a custom comparator breaks **strict weak ordering** (UB in C++ STL heaps!).

## Knowledge Check

1. What happens in `std::priority_queue` if your custom comparator writes `return a->val >= b->val;` instead of `>`?
2. On 5 sorted lists totaling 10,000 elements, how does `O(N log K)` compare roughly against flattening and sorting in `O(N log N)`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
