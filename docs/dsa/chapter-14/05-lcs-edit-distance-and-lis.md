---
sidebar_label: "05 · LCS edit distance and LIS"
mdx:
  format: md
---

# Lesson 05 — LCS, Edit Distance & O(N log N) LIS

> **Chapter 14** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

Comparing two documents means tracking how much of each has been read. A subsequence can skip characters while preserving order. A substring cannot skip. Study the two-document problem before the single-list variant.

**Micro-exercise · 5 minutes** — Compare abc and axbc. Mark matches, then state how an insertion changes the consumed lengths.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Two strings being aligned, compared, or transformed → **2D prefix DP** `dp[i][j]` over `s[0..i-1]` and `t[0..j-1]`.

- **LCS**: Match → `1 + dp[i-1][j-1]`; mismatch → `max(dp[i-1][j], dp[i][j-1])`.
- **Edit Distance**: Base cases `dp[i][0] = i` and `dp[0][j] = j`. Match → `dp[i-1][j-1]`; mismatch → `1 + min({dp[i-1][j], dp[i][j-1], dp[i-1][j-1]})` (delete, insert, replace).
- **LIS (`O(N log N)` patience sorting)**: Maintain `tails` where `tails[k]` is the **smallest possible ending value** of an increasing subsequence of length `k + 1`. Replace via `std::lower_bound` (strict `<`) or `std::upper_bound` (non-decreasing `<=`).

![Two-part diagram showing LCS grid alignment for abcde and ace beside LIS tails array updates with lower bound.](../figures/14-05-lcs-lis.svg "tails stores minimum possible end values, NOT necessarily the actual LIS elements.")

## Common Traps

- Returning `tails` as the actual LIS sequence — its **length** is exact, but overwriting middle entries breaks sequence order!
- Using `upper_bound` instead of `lower_bound` counts equal elements as increasing (`[2, 2, 2]` gives `3` instead of `1`).
- Forgetting empty-prefix base cases `dp[i][0] = i`, `dp[0][j] = j` in Edit Distance.

## Knowledge Check

1. Trace `tails` on `nums = [4, 10, 4, 3, 8, 9]`. What is `tails` at the end, and is it a valid subsequence of `nums`?
2. In Edit Distance, what do `dp[i-1][j]`, `dp[i][j-1]`, and `dp[i-1][j-1]` each represent?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
