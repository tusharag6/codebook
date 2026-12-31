---
sidebar_label: "01 · Interval DP MCM and burst balloons"
mdx:
  format: md
---

# Lesson 01 — Interval DP: MCM & Burst Balloons

> **Chapter 15** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A workshop can join only adjacent batches. Choosing the last join separates the earlier work into independent intervals. Choosing the first can leave changing neighbours.

**Micro-exercise · 5 minutes** — For four batches mark every possible final split. Show the two smaller intervals for each. Repeat with one batch.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Choosing an optimal **split/order inside a contiguous subarray `[l, r]`** where merging two halves incurs a cost depending on boundaries → **Interval DP**.

- **Loop order invariant**: Iterate **interval length `len` from smallest to largest** so `dp[l][k]` and `dp[k][r]` are already computed before `dp[l][r]`.
- **Matrix Chain Multiplication**: `dp[l][r]` = min scalar multiplies to multiply matrices `l..r` (using dims `p[l] x p[k+1] x p[r+1]`).
- **Burst Balloons (reverse-time trick!)**: Choosing which balloon to burst **first** changes neighbors and couples left/right halves. Choose which balloon `k` bursts **last** in open interval `(l, r)` — its neighbors are guaranteed to be the fixed boundary balloons `l` and `r`!

![Padded array 1, 3, 1, 5, 8, 1 showing balloon k popped last inside open interval l to r keeping halves independent.](../figures/15-01-interval-dp-balloons.svg "Padding both ends with 1 removes boundary checks and makes the left and right subintervals independent.")

*Cross-link: For contest DP state design, see [CP Chapter 10 — Dynamic Programming](../../cp/chapter-10/01-states-and-transitions.md).*

## Common Traps

- Looping `l` from `0` to `n` and `r` from `l` to `n` without ordering by `len` reads uncomputed `dp[k][r]`.
- Thinking "burst `k` first" in Burst Balloons makes the left and right sides dependent on each other.
- Forgetting to pad with `1` at both ends (or overflowing `int` in `a[l] * a[k] * a[r]`).

## Knowledge Check

1. In Burst Balloons with `nums = [3, 5]`, padded `a = [1, 3, 5, 1]`, what are the coin gains when `k = 1` (value `3`) is burst **last** vs when `k = 2` (value `5`) is burst **last**?
2. Why does **Minimum Cost to Cut a Stick** also use padding (`0` and `n`)?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
