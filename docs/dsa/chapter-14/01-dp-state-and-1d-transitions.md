---
sidebar_label: "01 · DP state and 1D transitions"
mdx:
  format: md
---

# Lesson 01 — 1D DP State Design & Rolling Transitions

> **Chapter 14** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A robot may climb one or two steps. Drawing the choices for five steps reveals the same remaining climbs many times. A state names one smaller question. Memoization stores an answer on first use. Tabulation fills answers in dependency order.

**Micro-exercise · 5 minutes** — Draw the call tree for four steps. Circle identical questions and show an order that answers each once. Explain what zero steps means.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## From repeated work to a table

Imagine assembling a strip of length 3 from tiles of lengths 1 and 2. The first tile leaves either 2 or 1 units. A remaining length of 2 itself asks about 1 again. Draw both calls before merging them into one stored question.

There is one way to finish an already complete strip, by placing nothing. Length 1 has one arrangement. Length 2 has two. Write the length-3 row yourself. First fill the entire table. Only after the trace works, cross out entries that no future row needs. Changing the allowed tile sizes changes which entries survive.

## Revision · what must stay true

Counting ways, maximizing profit, or minimizing cost where choices at index `i` depend only on a small prefix of earlier indices → **1D Dynamic Programming**.

- Always write **four things first**: (1) **State** meaning in plain English, (2) **Base case**, (3) **Transition**, (4) **Answer location**.
- **House Robber**: `dp[i]` = max loot from houses `0..i`. Choice: skip (`dp[i-1]`) or rob (`nums[i] + dp[i-2]`).
- **Circular trick (House Robber II)**: Houses `0` and `n-1` cannot both be robbed, so take `max(rob(0..n-2), rob(1..n-1))` (after handling `n == 1`).

![Array 2, 7, 9, 3, 1 showing House Robber DP values 2, 7, 11, 11, 12 with skip versus take arrows.](../figures/14-01-1d-dp-house-robber.svg "At index 2, taking 9 plus dp at 0 gives 11, beating skip value 7.")

*Cross-link: For CSES 1D DP transition ordering and modulo hygiene, see [CP Chapter 10 — Dynamic Programming](../../cp/chapter-10/01-states-and-transitions.md).*

## Common Traps

- Forgetting `if (n == 1) return nums[0];` in House Robber II yields `0` because both slices `[0, -1]` and `[1, 0]` are empty.
- Mixing up `dp[i]` ("best up to index `i`") with "best ending **at** index `i`".
- Overflowing `int` in Climbing Stairs or Decode Ways when answers grow exponentially.

## Knowledge Check

1. On `nums = [2, 1, 1, 2]`, why does a greedy "pick every other house" fail while `dp[i] = max(dp[i-1], dp[i-2] + nums[i])` returns `4`?
2. What two slices do you pass to `rob_range` for House Robber II when `n = 5`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
