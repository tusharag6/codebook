---
sidebar_label: "01 · Try everything"
mdx:
  format: md
---

# Lesson 01 — Try all of them

> **Chapter 03** · **Phase 1** · **Estimated time**: 20 min

## 1. No clever idea
A stall has `n <= 100` items with prices. Rohan has exactly `T` rupees and must say how many different pairs of items cost exactly `T`. Rohan spends twenty minutes looking for a trick. Is one needed?

## 2. Why try everything?
**Complete search**, also called brute force, means checking every possible answer and keeping the valid ones. It is easy to write and hard to get wrong, because it does not rely on any insight that might be false.

It is the right solution whenever the number of candidates fits the time limit, which the limits tell you.

## 3. Listing the candidates
First decide what one candidate is. Here it is a pair of positions `i < j`.

```cpp
int ways = 0;
for (int i = 0; i < n; i++)
    for (int j = i + 1; j < n; j++)
        if (price[i] + price[j] == T) ways++;
```

Starting `j` at `i + 1` matters twice. An item cannot pair with itself, and the pair `(2,5)` is not counted again as `(5,2)`.

For `n = 100` there are `100 * 99 / 2 = 4,950` pairs. Even all triples are only `161,700`.

To find a best candidate, keep the best value seen so far. Start it with a value that any real candidate will beat, and handle the case where none exists.

## 4. Every pair on a small list
Prices `4 6 1 9 5`, `T = 10`.

![All ten pairs of five prices are checked, and two of them add to ten.](../figures/03-01-try-everything.svg "Start the inner loop after i so each pair is checked once")

```text
i = 0 (4)    4+6=10 yes   4+1   4+9   4+5
i = 1 (6)    6+1          6+9   6+5
i = 2 (1)    1+9=10 yes   1+5
i = 3 (9)    9+5
ways = 2
```

The inner loop gets shorter each time: `4, 3, 2, 1` checks, ten in all.

When the candidate is not a pair of items, loop over what is unknown. To find whole numbers `a`, `b` with `3a + 5b = n`, loop `a` from `0` to `n/3` and check whether `n - 3a` divides by `5`. One loop replaces two, because `b` is decided once `a` is chosen. Looking for such a **forced** value is the main way to make brute force faster.

## 5. Trade-offs and misconceptions
- **"Brute force is for beginners."** Strong competitors use it whenever the limits allow. It is the least likely to be wrong.
- **"If it is too slow for the limits, it is useless."** It still checks a faster solution on small inputs, as Lesson 05 shows.
- **"Real distances need `double`."** To compare distances, compare the squared values with integers and avoid rounding.
- **Trade-off:** pruning, skipping candidates that cannot work, speeds a search up but adds conditions that can be wrong. Add it only when the count says you must.

Count first. All pairs works to about `n = 5,000`, all triples to about `n = 500`.

## 6. Knowledge Check

1. How many pairs does the loop check for `n = 6`? How would the count change if `j` started at `0`?
2. For `3a + 5b = 31`, which values of `a` give a whole `b`? Show the check.
3. A problem has `n <= 3,000` and asks about triples. Is three nested loops acceptable? Count.

## 7. Micro-exercise

Write a program that reads `n` points with integer coordinates and prints the largest squared distance between two of them. Test with a single point, where you must decide what to print. A good answer states that decision and shows why `long long` is or is not needed for coordinates up to `10^9`.

## 8. Feedback and correction

Send the code and answer with `READY`. Your instructor will ask for the closest pair instead and what starting value you use. If you called `sqrt`, explain why the comparison did not need it.
