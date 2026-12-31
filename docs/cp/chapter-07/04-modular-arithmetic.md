---
sidebar_label: "04 · Modular arithmetic"
mdx:
  format: md
---

# Lesson 04 — Arithmetic on a clock

> **Chapter 07** · **Phase 1** · **Estimated time**: 25 min

## 1. Print it modulo 1,000,000,007
A counting problem ends with "print the answer modulo `10^9 + 7`". Jaya's sum is right for small input and wrong or negative for large. The formula is correct. Which operations are safe with remainders?

## 2. Why a modulus?
Counts grow too fast for any fixed type. Asking for the remainder by a fixed number lets the judge check the answer while every value stays small. Arithmetic on remainders is **modular arithmetic**, like hours on a clock.

## 3. The safe operations
With `M = 1,000,000,007`, and `a`, `b` already below `M`:

```cpp
long long add = (a + b) % M;
long long sub = ((a - b) % M + M) % M;
long long mul = (a * b) % M;
```

Subtraction needs `+ M` because C++ gives a negative remainder for a negative number. `a * b` is below about `10^18`, so it fits in `long long`, as long as both were reduced first.

**Division is not on the list.** `(8 / 2) % 5` is `4`, but `(8 % 5) / 2` is `1`.

To divide by `b`, multiply by its **inverse**: the number `x` with `b * x % M == 1`. When `M` is prime and `b` is not a multiple of it, Fermat gives `x = b^(M-2) % M`, computed with the fast power of Lesson 03.

## 4. A clock of 7
![Arithmetic on a clock of seven showing addition, subtraction, multiplication and an inverse.](../figures/07-04-modular-arithmetic.svg "Reduce after every step and never divide directly")

```text
M = 7
5 + 4 = 9      -> 2
3 - 5 = -2     -> 5
4 * 6 = 24     -> 3
inverse of 3   -> 5, because 3 * 5 = 15 -> 1
6 / 3 = 6 * 5 = 30 -> 2
```

The last line is right: `6 / 3 = 2`. And it keeps working when the plain division would not come out even: `5 / 3` becomes `5 * 5 = 25 -> 4`, the number that gives `5` when multiplied by `3`, since `4 * 3 = 12 -> 5`.

Reduce after **every** operation in a loop. A product of three values below `M` can reach `10^27`, far past `long long`.

```cpp
ways = ways * x % M * y % M;
```

A worked sum shows why reducing early is allowed. Take `123 * 456 + 789` modulo `100`. The exact value is `56,877`, ending in `77`. Reducing first: `23 * 56 = 1288`, giving `88`, then `88 + 89 = 177`, giving `77`. Both agree, and the second route never saw a number above `1288`. The same holds for any chain of additions, subtractions and multiplications, so a long formula can be reduced after each step without changing the answer.

## 5. Trade-offs and misconceptions
- **"Take `%` once at the end."** Overflow has happened by then.
- **"Comparing remainders compares sizes."** A large count can have a small remainder. Never take the maximum of values after reducing them.
- **"Any number has an inverse."** `0` has none, and with a modulus that is not prime, neither do numbers sharing a factor with it.
- **Trade-off:** `int` variables with casts save memory and invite overflow. Use `long long` unless the arrays are large.

The modulus appears in the statement. `998244353` is another common one. Define it once as a constant and write it as `1000000007`, not `1e9+7`, which is a `double`.

## 6. Knowledge Check

1. Compute `(2 - 9) mod 5` with the formula, showing both steps.
2. Find the inverse of `4` modulo `7` by testing values.
3. A program does `if (ways % M > best % M)` to pick the larger count. Why is that wrong?

## 7. Micro-exercise

Compute `n! mod 1000` for `n = 1` to `12` with a loop. State from which `n` every result is `0` and why. A good answer lists the twelve values.

## 8. Feedback and correction

Send the values with `READY`. Your instructor will ask to undo one factor, dividing by `4` modulo 1000. If you say it is always possible, try it.
