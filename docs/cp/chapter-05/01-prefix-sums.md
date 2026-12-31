---
sidebar_label: "01 · Prefix sums"
mdx:
  format: md
---

# Lesson 01 — Add once, answer many

> **Chapter 05** · **Phase 1** · **Estimated time**: 20 min

## 1. The same numbers, again and again
A shop has daily sales for `200,000` days and `200,000` questions like "total from day 3 to day 90,000". Leela adds the range inside a loop for each question. It times out. The sales never change. Why add them more than once?

## 2. Why precompute?
Each question may walk the whole list, so the work is about `n * q = 4 * 10^10`.

A **prefix sum** is the total of the first `i` items. If you store all of them once, any range total is the difference of two stored numbers.

## 3. Building and using it
Let `p[0] = 0` and `p[i] = p[i-1] + a[i]`, with items numbered from 1.

Draw one cell per gap, including the gap before the first item. Which gap is immediately before item 1? Decide which numeric type can hold the largest running total before coding.

`p[r]` holds items `1..r`. Removing `p[l-1]`, which holds items `1..l-1`, leaves `l..r`. The extra `p[0]` means `l = 1` needs no special case.

Building costs `O(n)` and each question `O(1)`, so `O(n + q)` in total.

Use `long long`: `200,000` values of `10^9` add to `2 * 10^14`.

## 4. A week of sales
Sales `3 1 4 1 5 9`.

![Six daily sales with their running totals, and the total of days three to five found as fourteen minus four.](../figures/05-01-prefix-sums.svg "A range is one running total minus an earlier one")

```text
i      0  1  2  3  4   5   6
a[i]   -  3  1  4  1   5   9
p[i]   0  3  4  8  9  14  23
```

Question: days 3 to 5. That is `p[5] - p[2] = 14 - 4 = 10`, and indeed `4 + 1 + 5 = 10`.

Question: days 1 to 6: `p[6] - p[0] = 23`.

The same idea works for counting. To answer "how many days in `l..r` sold more than 3", let `p[i]` count such days among the first `i`. Each question is again one subtraction.

It also works with XOR, because XOR can be undone. It does **not** work for the maximum of a range: knowing the largest of the first `r` and of the first `l-1` does not tell you the largest in between.

The table also answers questions in reverse. To find the first day on which total sales passed `10`, walk along `p` until the value exceeds `10`: here that is day 5, with `14`. When all sales are non-negative, `p` never decreases, so this can be done by binary search, the subject of Chapter 06. With refunds in the data, `p` can fall, and that shortcut is no longer valid.

## 5. Trade-offs and misconceptions
- **"`p[r] - p[l]` is the range."** That drops item `l`. The test `l == r` must give one item.
- **"Prefix sums handle changes."** One changed item changes every later total. Use them only when the data is fixed while you answer.
- **"An `int` prefix is fine if each value is small."** The total is what must fit.
- **Trade-off:** `n + 1` extra numbers of memory in exchange for instant answers. For one question, a plain loop is simpler.

A useful identity: the sum of `a[l..r]` divides by `k` exactly when `p[r]` and `p[l-1]` leave the same remainder by `k`. Many counting problems are this, combined with a `map` from Chapter 02.

## 6. Knowledge Check

1. With the table above, what is the total of days 2 to 4, and which two entries do you subtract?
2. If the sales are `5 -2 7`, what are `p[0]` to `p[3]`?
3. Why can a range maximum not be computed from two prefix maxima? Give three numbers that show it.

## 7. Micro-exercise

Given a string of `n` characters and `q` pairs `l r`, print how many vowels are in each range. Write it with prefix counts and test a range of length 1 and the whole string. A good answer states the total step count.

## 8. Feedback and correction

Send code and tests with `READY`. Your instructor will ask for the number of ranges with sum zero. If your single-character range printed `0` for a vowel, check which index you subtract.
