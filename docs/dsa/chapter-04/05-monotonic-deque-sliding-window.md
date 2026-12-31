---
sidebar_label: "05 · Monotonic deque sliding window"
mdx:
  format: md
---

# Lesson 05 — Monotonic Deque & Sliding Window Maximum

> **Chapter 04** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A dashboard shows the largest of the last three observations. Yesterday’s winner can expire. A smaller older reading may also have become irrelevant while still inside the range.

**Micro-exercise · 5 minutes** — Trace 6,1,5,5,2,4 with width 3. Distinguish expired positions from positions displaced by a better candidate.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

When you need the **maximum (or minimum) over every fixed window of size `k`**, a heap costs `O(N log K)` with lazy deletion. A **monotonic deque of indices** achieves **`O(N)`**.

- **Core invariant**:
  1. Indices in `dq` are strictly increasing from front to back and all lie inside the current window `[i - k + 1, i]`.
  2. Values `nums[dq[...]]` are decreasing from front to back, so `nums[dq.front()]` is always the window maximum.
- At each index `i`:
  1. **Evict expired front**: `if (!dq.empty() && dq.front() <= i - k) dq.pop_front();`
  2. **Evict dominated back**: `while (!dq.empty() && nums[dq.back()] <= nums[i]) dq.pop_back();`
  3. **Push `i`** and record `nums[dq.front()]` once `i >= k - 1`.

![Sliding window of size k equals 3 showing monotonic deque evicting expired front index and smaller back values.](../figures/04-05-monotonic-deque.svg "Any older element smaller than or equal to nums[i] can never win a future window.")

## Common Traps

- Checking `dq.front() < i - k` instead of `<=` keeps an index from `k + 1` positions ago (window width `k + 1`).
- Forgetting `if (i >= k - 1)` emits partial-window answers for the first `k - 1` elements.
- Mixing up **front** and **back**: expired indices leave the **front**, dominated smaller values leave the **back**.

## Knowledge Check

1. On `nums = [1, 3, -1, -3, 5]`, `k = 3`, what indices are inside `dq` right after processing `i = 3` (`-3`)?
2. Why is popping equal values (`<=` instead of `<`) from the back strictly better than keeping them?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
