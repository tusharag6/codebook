---
sidebar_label: "03 · Kadane and running extremes"
mdx:
  format: md
---

# Lesson 03 — Kadane's Algorithm & Running Extremes

> **Chapter 01** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A shop wants its best uninterrupted trading period, even if every day lost money. Two candidate periods end today. Tomorrow adds the same amount to both, so their relative order cannot reverse. Compare continuing with beginning again.

**Micro-exercise · 5 minutes** — For -6,4,-2,5,-9 record the best period ending today and the best seen anywhere. Change the rules to allow no trade.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

For a maximum **sum**, compare candidate stretches ending at the same position. A product can reverse their ranking when multiplied by a negative value. For a sale on a particular day, compare only purchase prices from earlier days.

- **Kadane's invariant**: `cur` is the maximum sum of any non-empty subarray **ending at `i`**.
- Decision at `i`: extend (`cur + nums[i]`) or restart (`nums[i]`).

![Split card diagram comparing extending cur + nums(i) vs restarting at nums(i).](../figures/01-03-kadane-decision.svg "A negative running sum can never help a future element, so restart at nums[i].")

## Common Traps

- Initializing `best = 0` returns `0` on `[-5, -2, -9]` when the required non-empty answer is `-2`.
- Maximum **product** subarray flips sign on negative numbers — track both `curMax` and `curMin`.

## Knowledge Check

1. Trace `cur` and `best` on `[-3, -1, -7]`. What does your loop return?
2. If you want to return the `[start, end]` indices of the maximum subarray, when do you reset `tempStart = i`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
