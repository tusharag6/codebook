---
sidebar_label: "02 · Palindrome partition and word break"
mdx:
  format: md
---

# Lesson 02 — Front-Partition DP: Word Break & Palindrome Partition II

> **Chapter 15** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A text editor inserts breaks to create valid pieces. Knowing whether a split is possible differs from asking for the fewest cuts. The empty prefix has a meaning in each version.

**Micro-exercise · 5 minutes** — For text aba and dictionary a,b,ab list legal splits. Change the condition to mirror words and compare the objective.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Splitting a string into **valid pieces** (dictionary words or palindromes) from left to right → **1D prefix partition DP** where `dp[i]` stores the answer for prefix `s[0..i-1]`.

- **Word Break**: `dp[0] = true`. `dp[i]` is `true` iff there exists `j < i` with `dp[j] == true` **and** `s[j..i-1]` is in the dictionary.
- **Palindrome Partitioning II (min cuts)**: Precompute `isPal[l][r]` in `O(N^2)` first so checking a slice inside the DP loop is `O(1)` instead of `O(N)` (keeping total time `O(N^2)` instead of `O(N^3)`!).
- If `isPal[0][i]` is already `true`, then `cuts[i] = 0` (no cut needed).

![String leetcode with partition arrows at indices 0, 4, and 8 showing DP prefix states turning true.](../figures/15-02-partition-dp.svg "dp at 8 becomes true because dp at 4 is true and slice code is in the word dictionary.")

## Common Traps

- Greedy matching the longest/shortest prefix dictionary word fails on `"catsandog"` or `"aaaaaaa"` with `{"aaaa", "aaa"}`.
- Re-checking palindromes linearly inside the `cuts` loop makes Palindrome Partitioning II `O(N^3)` and TLEs.
- Returning number of **parts** instead of number of **cuts** (`cuts = parts - 1`).

## Knowledge Check

1. For `"aab"`, what is the minimum number of **cuts** vs number of palindromic **parts**?
2. How does storing `maxLen` of dictionary words speed up Word Break's inner loop?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
