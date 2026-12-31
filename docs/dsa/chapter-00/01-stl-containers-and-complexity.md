---
sidebar_label: "01 · STL containers and complexity"
mdx:
  format: md
---

# Lesson 01 — STL Containers & Complexity

> **Chapter 00** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A shop scans 8 labels and asks whether label 31 appeared. Scanning again per question can take 8 comparisons each. An index uses memory to avoid that repeated search. A container is a way to store values. O(1) means bounded work, O(log n) grows like the number of halvings, O(n) like one scan.

**Micro-exercise · 5 minutes** — For 16, then 32 labels, count the halvings to one. Choose storage if the next request is to print labels in order.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

The Standard Template Library (STL) supplies reusable containers. A key is the value you search for. A set stores distinct keys. A map connects keys to values. For example, entering names Jo, Jo, Mia leaves two distinct names but three visits. A map can remember visits per name.

An index is a numbered position. For a vector with three entries the legal positions are 0, 1 and 2. Random access means jumping straight to a position. A priority queue gives quick access to one extreme. A deque lets you add or remove at either end.

Which operation repeats most often? Consider that first, then ordering and memory.

- Need random access + contiguous memory → `std::vector<T>`.
- Need O(1) average lookup by key (no ordering needed) → `std::unordered_map` / `std::unordered_set`.
- Need sorted keys, `lower_bound`, or guaranteed O(log N) worst case → `std::map` / `std::set`.
- Need repeated min/max extraction → `std::priority_queue`.
- Need both-end push/pop → `std::deque`.

![Four STL containers showing lookup complexity and the unordered_map bracket insertion trap.](../figures/00-01-stl-complexity.svg "Use find() or contains() when checking membership — operator[] silently inserts a zero.")

## Common Traps

- `mp[k]` on a missing key **creates** an entry with a default value (zero for integers) and inflates `mp.size()`.
- `std::unordered_map` is `O(1)` average but `O(N)` worst-case under adversarial hashing (common in CP — see [CP Chapter 02 — Sorting, Sets and Maps](../../cp/chapter-02/05-maps.md)).
- `vec.size()` returns unsigned `size_t`: writing `vec.size() - 1` on an empty vector wraps around to the maximum value of that unsigned type. Always guard `!vec.empty()` or cast `std::ssize(vec)` (C++20).

## Knowledge Check

1. You check `if (freq[target] > 0)` inside a loop over 10^5 missing targets. What silently happens to `freq.size()` and memory, and which C++20 call fixes it?
2. Why does `for (int i = 0; i < (int)v.size() - 1; ++i)` work on an empty vector while `for (size_t i = 0; i < v.size() - 1; ++i)` can enter the loop and lead to an invalid access?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
