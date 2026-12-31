---
sidebar_label: "03 · Permutations and swaps"
mdx:
  format: md
---

# Lesson 03 — Permutations & In-Place Swaps

> **Chapter 05** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A team photo needs a person in each position. Filling the first slot reduces the remaining candidate pool. Shared mutable arrangements must look unchanged to the next sibling.

**Micro-exercise · 5 minutes** — Draw the first two branches for A,B,C and restore the original line after each. Repeat with two equal labels.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

When **order matters** and every element must appear once, you are filling slot `idx` with any element still unused.

- **In-place swap pattern**: for `i` from `idx` to `n - 1`, `swap(nums[idx], nums[i])`, recurse on `idx + 1`, then **swap back** to restore the array.
- **Invariant**: indices `[0, idx - 1]` are fixed; indices `[idx, n - 1]` hold the exact multiset of unused elements.
- Space drops to `O(N)` recursion stack (no `used[]` vector needed).

![Swap tree for permutations of 1, 2, 3 fixing slot 0 by swapping index 0 with 0, 1, or 2 and restoring after return.](../figures/05-03-permutations-swaps.svg "Un-swapping restores nums before the next loop iteration picks a different candidate for slot idx.")

## Common Traps

- Forgetting the second `std::swap(nums[idx], nums[i])` scrambles the remaining candidates.
- For **Permutations II** (with duplicates), sorting + `if (i > idx && nums[i] == nums[i - 1]) continue;` **breaks** with in-place swaps because swapping destroys sorted order in `[idx, n - 1]`. Use a per-depth `unordered_set` or a sorted `used[]` array instead.
- Assuming swap order produces lexicographically sorted permutations — it does not.

## Knowledge Check

1. Why does `if (i > idx && nums[i] == nums[i - 1]) continue;` fail when combined with in-place `std::swap`?
2. How many total leaves does the permutation recursion tree have for `N = 5`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
