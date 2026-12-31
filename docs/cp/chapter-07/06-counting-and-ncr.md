---
sidebar_label: "06 · Counting and nCr"
mdx:
  format: md
---

# Lesson 06 — How many ways?

> **Chapter 07** · **Phase 1** · **Estimated time**: 25 min

## 1. Choosing a committee
How many ways are there to choose `3` people from `20`? Listing them works. Now `n = 1,000,000`, with `100,000` questions, answers modulo `10^9 + 7`. No list will ever finish. What is the calculation?

## 2. Why formulas?
Counting problems ask for the size of a huge set. Two rules build the formulas. Choices made **one after another** multiply. **Separate cases** that cannot both happen add.

## 3. Factorials and choose
Arranging `n` different items: `n!` ways. Choosing `k` of `n` when order does not matter, written `C(n, k)` and read "n choose k":

`C(n, k) = n! / (k! * (n-k)!)`

Ordered choices are `n * (n-1) * ... `, `k` factors. Each group of `k` was counted `k!` times, so divide by that.

Modulo a prime, division means multiplying by inverses (Lesson 04). Precompute once:

```cpp
fact[0] = 1;
for (int i = 1; i <= N; i++) fact[i] = fact[i-1] * i % M;
// invFact[N]: the inverse of fact[N], by Lesson 04
// then walk downwards: how does invFact[i-1] follow from invFact[i]?
```

Then each query is `fact[n] * invFact[k] % M * invFact[n-k] % M`, and `0` when `k < 0` or `k > n`. The cost is `O(N)` once and `O(1)` per query.

For small `n`, Pascal's rule needs no division: `C(n, k) = C(n-1, k-1) + C(n-1, k)`.

## 4. Two of four
![A small Pascal triangle where each entry is the sum of the two above, showing six as three plus three.](../figures/07-06-counting-and-ncr.svg "Each group either contains the new item or does not")

```text
pairs from A B C D:  AB AC AD BC BD CD          6
4! / (2! * 2!) = 24 / 4                         6
Pascal: C(3,1) + C(3,2) = 3 + 3                 6
```

Pascal's rule reads as two cases: groups containing `D` (choose one more from three) and groups without it (choose both from three).

Other patterns:

- Strings of length `n` over `26` letters: `26^n`.
- Paths in a grid going only right or down, `r` downs and `c` rights: `C(r + c, r)`.
- At least one of something: total minus none. Strings over `a, b, c` containing an `a`: `3^n - 2^n`.

Large tables are built once, before reading the queries. With `N = 1,000,000` the two arrays take 16 MB as `long long`, and filling them is about two million multiplications plus one fast power. After that, `100,000` questions cost `100,000` lookups. Computing each `C(n, k)` from scratch would instead cost up to `10^6` steps per question, or `10^11` in total. Spotting work shared by all queries and doing it once is the same move as the prefix sums of Chapter 05.

## 5. Trade-offs and misconceptions
- **"Compute `n!` directly in `long long`."** `21!` already overflows.
- **"Order never matters."** A president and a secretary are ordered: `20 * 19`, not `C(20, 2)`.
- **"Add the cases."** Only if no outcome is in two of them.
- **Trade-off:** the Pascal table is `O(n^2)`, fine to about `n = 5,000`. Factorials with inverses reach millions but need a prime modulus above `n`.

Check every formula against brute force for small `n`, using the loops of Chapter 03. Counting errors of one are very common.

## 6. Knowledge Check

1. How many ways to choose `3` of `8`? And to fill president and treasurer from `8`?
2. How many right and down paths cross a grid with 2 downs and 3 rights?
3. Why must the modulus be larger than `n` for the inverse factorials?

## 7. Micro-exercise

Count the passwords of length `n` over digits that contain at least one repeated digit. Give the formula, then verify with a loop for `n <= 4`. A good answer lists the four values.

## 8. Feedback and correction

Send formula and values with `READY`. Your instructor will forbid a leading zero. If your formula and loop differ, print the passwords for `n = 2`.
