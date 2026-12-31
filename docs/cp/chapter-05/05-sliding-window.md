---
sidebar_label: "05 · Sliding window"
mdx:
  format: md
---

# Lesson 05 — A window that grows and shrinks

> **Chapter 05** · **Phase 1** · **Estimated time**: 20 min

## 1. The longest quiet stretch
A sensor gives `200,000` non-negative readings. Tina wants the longest run of neighbouring readings whose total is at most `10`. There are `2 * 10^10` runs. Most share almost all their readings with each other. Can the work be reused?

## 2. Why a window?
A **sliding window** is a segment `[l, r]` whose two ends only move right. Its total is updated by adding what enters and subtracting what leaves, never recomputed.

It is two pointers again, both moving the same way.

## 3. Grow, then repair
```cpp
long long sum = 0;
int best = 0, l = 0;
for (int r = 0; r < n; r++) {
    sum += a[r];                  // take in the new reading
    while (sum > limit)           // repair
        sum -= a[l++];
    best = max(best, r - l + 1);
}
```

`a[l++]` uses `a[l]` and then moves `l` forward. After the `while`, the window is the longest valid one that ends at `r`.

`r` moves `n` times and `l` at most `n` times in total, so `O(n)` even with a loop inside a loop.

This needs **non-negative** values. Then adding can only raise the sum and removing can only lower it. With negative values, a window that is too big could become fine by growing, and the logic fails.

## 4. The trace
Readings `4 2 5 1 1 3`, limit `10`.

![A window over six readings grows to the right and drops readings from the left when the total exceeds ten, reaching length four.](../figures/05-05-sliding-window.svg "Grow on the right, repair on the left")

```text
r   in   sum before repair   after repair      length
0   4    4                   4   [4]           1
1   2    6                   6   [4 2]         2
2   5    11                  7   [2 5]         2
3   1    8                   8   [2 5 1]       3
4   1    9                   9   [2 5 1 1]     4
5   3    12                  10  [5 1 1 3]     4
```

The answer is `4`. Each reading entered once and left at most once.

The window can hold any summary that you can update on entry and exit: a count of zeros, a `map` of how many times each value appears, the number of distinct letters.

Compare this with trying every start. Starting at each of `200,000` positions and extending until the total is too large redoes almost the same additions each time. The window keeps the total and changes it by one value at each end. That is the general idea behind many fast solutions: find what two neighbouring candidates share, and update the difference instead of recomputing the whole thing from the beginning.

## 5. Trade-offs and misconceptions
- **"Use `if` instead of `while`."** One removal may not be enough to repair the window.
- **"The window can also move left."** Then the linear bound is gone, and so is the method.
- **"It works with any values."** Negative values break it. Use prefix sums and a `set` or `map` instead.
- **Trade-off:** fixed-size windows are simpler: add `a[r]`, subtract `a[r-k]`. Use that when the length is given.

If a single reading exceeds the limit, the `while` removes it too and the window becomes empty, with `l = r + 1`. The length formula then gives `0`, which is right.

## 6. Knowledge Check

1. For readings `3 3 3 3` and limit `6`, what is the answer and how many times does `l` move?
2. A reading of `50` arrives with limit `10`. What are `l`, `sum` and the length after the repair?
3. Give a three-number input with a negative value where this code returns too small an answer.

## 7. Micro-exercise

Find the longest stretch containing at most two different letters in a string. Say what the window stores and when it is invalid, then run it on `aaabbcab`. A good answer prints the length and the stretch.

## 8. Feedback and correction

Send the code and answer with `READY`. Your instructor will change "at most two" to "no repeated letter". If your map keeps keys with count zero, check how you count different letters.
