---
sidebar_label: "01 · Pick skip and subsets"
mdx:
  format: md
---

# Lesson 01 — Pick/Skip & Subset Deduplication

> **Chapter 05** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A packing assistant may accept or reject each object. A call frame is one unfinished decision with its own local values. Drawing frames explains how control gets back to try the other choice.

**Micro-exercise · 5 minutes** — Draw the decisions for A,B. At each return write what the caller expects its partial selection to contain.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

When asked for **all subsets** or **all subsequences** of an array (size `N <= 20`), each element has a binary choice: **pick** or **skip**.

- **Choose → Explore → Unchoose**: push `nums[i]` onto `path`, recurse, then `pop_back()` so siblings see the exact prior state.
- **Duplicate rule (Subsets II)**: sort `nums` first. At the same recursion depth (`i > idx`), skip `nums[i] == nums[i - 1]` so identical branches never generate the same subset twice.

![Recursion tree for nums 1, 2, 2 showing pick and skip choices and pruning the duplicate branch at depth 1.](../figures/05-01-pick-skip-tree.svg "Skip duplicates only among siblings (i > idx), never along a pick chain (i == idx).")

## Common Traps

- Forgetting `std::sort(nums.begin(), nums.end())` before the `nums[i] == nums[i - 1]` check.
- Writing `i > 0` instead of `i > idx`, which wrongly drops `[2, 2]` from `[1, 2, 2]`.
- Forgetting `cur.pop_back()`, which corrupts every later branch.

## Knowledge Check

1. On sorted `nums = [1, 2, 2]`, why is `[2, 2]` still generated when we guard with `i > idx && nums[i] == nums[i - 1]`?
2. How many subsets does an array of `N` distinct elements have, and why is `O(N * 2^N)` the true time complexity (not `O(2^N)`)?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
