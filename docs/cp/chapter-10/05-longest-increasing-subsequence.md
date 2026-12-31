---
sidebar_label: "05 · Longest increasing subsequence"
mdx:
  format: md
---

# Lesson 05 — Keep the best ending

> **Chapter 10** · **Phase 1** · **Estimated time**: 25 min

## 1. The growing tail
Prices over `200,000` days. Yara wants the longest selection, in time order but not necessarily neighbouring days, in which each price is higher than the one before. The obvious DP compares each day with all earlier days: `2 * 10^10`. What is worth remembering?

## 2. Why change the state?
Such a selection is a **subsequence**. The obvious state is the best length **ending at** day `i`, which costs `O(n^2)`. A better state asks: for each length, what is the **smallest last value** possible? A smaller ending is never worse, because anything that extends a larger one extends it too.

## 3. The update
Keep `tails`, where `tails[k]` is the smallest last value of an increasing subsequence of length `k + 1`. It stays sorted, so binary search applies (Chapter 06).

For each new value `v`:

1. Find the first entry that is `>= v`.
2. If there is none, append `v`: a longer subsequence exists.
3. Otherwise replace that entry by `v`: same length, better ending.

`lower_bound` does step 1. The answer is the final size of `tails`. Total `O(n log n)`. Write the five lines yourself for the Chapter's Task.

## 4. Seven prices
Values `6 2 5 1 7 4 9`.

![The tails list after each of seven values, replaced or extended, ending with length four.](../figures/10-05-longest-increasing-subsequence.svg "Append for a longer run, replace for a better ending")

```text
read   tails
6      6
2      2
5      2 5
1      1 5
7      1 5 7
4      1 4 7
9      1 4 7 9
```

The answer is `4`, for example `2 5 7 9`.

Note that `tails` at the end, `1 4 7 9`, is **not** such a subsequence: `1` comes after `2` and `5` in the data. It records best endings per length, nothing more.

If equal values may follow each other, look for the first entry **greater** than `v` instead, with `upper_bound`.

Compare with the direct method on the same data, `6 2 5 1 7 4 9`. The best length ending at each position is `1, 1, 2, 1, 3, 2, 4`. For `7`, it looks at all earlier smaller values, `6, 2, 5, 1`, and extends the best of them, which is `5` with length 2. The largest entry, `4`, matches the size of `tails`. The direct method does about `n * n / 2` comparisons: `2 * 10^10` for `200,000` days.

The binary search version does about `18` comparisons per day, under four million in total. Its correctness rests on one invariant: after reading any prefix, `tails[k]` is the smallest value that can end an increasing subsequence of length `k + 1` inside that prefix. A replacement keeps it true by lowering one entry, and an append keeps it true by creating the first subsequence of a new length. No step ever makes the list shorter.

## 5. Trade-offs and misconceptions
- **"Print `tails` as the answer sequence."** Only its length is valid. To rebuild a sequence, record each value's position and predecessor.
- **"Sort the input first."** Order in time is the whole point.
- **"Replacing loses the old subsequence."** The old one still exists; you only remember a better ending for the future.
- **Trade-off:** the `O(n^2)` form is easier to extend, for instance to maximise a sum, and is fine for `n <= 5,000`.

The same idea solves nesting problems: sort boxes by width, then find the longest increasing run of heights, taking care with equal widths.

## 6. Knowledge Check

1. Show `tails` after each value of `3 1 4 1 5`.
2. What do `lower_bound` and `upper_bound` versions print for `4 4 4`?
3. Why is `tails` always in increasing order?

## 7. Micro-exercise

Write the `O(n^2)` version, store the length ending at each position, and print the array for your own 8 values. Then rebuild one longest subsequence by hand. A good answer shows the array and the sequence.

## 8. Feedback and correction

Send both with `READY`. Your instructor will ask for decreasing instead. If your rebuilt sequence is out of time order, check the positions.
