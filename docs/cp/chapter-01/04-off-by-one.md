---
sidebar_label: "04 · Off by one"
mdx:
  format: md
---

# Lesson 04 — The first and the last

> **Chapter 01** · **Phase 1** · **Estimated time**: 20 min

## 1. One short
Farid must print how many days in a row the temperature rose, compared with the day before. With 5 days the program reads past the end of the list on one version, and misses the last day on another. Both bugs are one character. How do you get the ends right every time?

## 2. Why do ends break?
A vector of size `n` has positions `0` to `n-1`. A statement usually counts from `1` to `n`. Comparing neighbours, you have only `n-1` pairs for `n` items. Each mismatch between these counts is an **off-by-one error**: a loop or index that is wrong by exactly one.

Such errors pass many samples, because the last element often does not change the answer.

## 3. Fix the meaning of the variable
Say in words what your index means, then derive the range.

"`i` is the position of the **later** day in a pair." The first day has no earlier day, so `i` starts at `1`. The last day is at `n-1`, so `i` stops after that.

```cpp
int rises = 0;
for (int i = 1; i < n; i++)
    if (t[i] > t[i - 1]) rises++;
```

The loop uses `t[i]` and `t[i-1]`. For the smallest `i = 1` these are positions 1 and 0. For the largest `i = n-1` they are `n-1` and `n-2`. Both ends are inside the vector.

## 4. Checking the ends on a small case
Temperatures `4 6 5 9 9`, so `n = 5`.

![Five temperatures with four neighbouring pairs, showing that the loop index runs from one to four.](../figures/01-04-off-by-one.svg "Five items have only four neighbouring pairs")

```text
i     pair compared     rose?
1     6 > 4             yes
2     5 > 6             no
3     9 > 5             yes
4     9 > 9             no
answer 2, using 4 pairs for 5 days
```

Now the two wrong versions. With `i <= n`, the loop reads `t[5]`, which does not exist. That is undefined behaviour from Chapter 00. With `i < n - 1`, pair 4 is never compared. Here it happens not to matter, so the sample would pass. On `1 2 3` it prints `1` instead of `2`.

Always check `n = 1`. The loop above runs zero times and prints `0`, which is correct: one day has no previous day.

A second common case is a **segment**, a run of neighbouring positions. Positions `l` to `r`, both included, hold `r - l + 1` items. For `l = 3`, `r = 7` that is 3, 4, 5, 6, 7: five items.

## 5. Trade-offs and misconceptions
- **"Add or subtract 1 until the sample passes."** That fits one input. Check the smallest and largest index by hand instead.
- **"`v.size() - 1` is always safe."** `size()` returns an unsigned number, one that cannot be negative. For an empty vector `v.size() - 1` becomes a huge value. Use `(int)v.size()`.
- **"Starting at 1 or 0 is a matter of taste."** Either works if every line agrees. Mixing them does not.
- **Trade-off:** some people add one unused slot, `vector<int> t(n + 1)`, so positions match the statement. It helps readability but then `t.begin()` includes the unused slot.

Compile with `-fsanitize=address` while testing. It reports an index outside the vector at the line where it happens.

## 6. Knowledge Check

1. A loop compares `t[i]` with `t[i + 1]`. Write its start and end so that every neighbouring pair is visited once.
2. How many positions are in the segment from `l = 10` to `r = 10`? And from `0` to `n - 1`?
3. For `for (int i = 1; i < n - 1; i++)`, which positions can never be `i`, and for what `n` does the loop not run at all?

## 7. Micro-exercise

Find the bug. This should print the largest difference between neighbours: `for (int i = 0; i < n; i++) best = max(best, abs(a[i+1] - a[i]));`. Say which index fails, for which `i`, write the corrected line, and give an input where only the last pair holds the answer.

## 8. Feedback and correction

Send the fix and input with `READY`. Your instructor will change the pair to elements two apart and ask for the new bounds. If you guessed, write the smallest and largest `i` with their indexes first.
