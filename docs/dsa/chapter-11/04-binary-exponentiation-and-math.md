---
sidebar_label: "04 · Binary exponentiation and math"
mdx:
  format: md
---

# Lesson 04 — Binary Exponentiation (Fast Pow & ModPow)

> **Chapter 11** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A simulation repeats the same multiplication many times. Repeated equal-sized blocks can share earlier work. The identity value describes zero repetitions.

**Micro-exercise · 5 minutes** — Draw the multiplication groups needed for powers 1,2,4,8. Which groups could form exponent 13? Explain the zero case.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Multiplying `x` by itself `n` times costs `O(n)` and times out when `n = 10^9`. Read the exponent **`n` in binary**: square the base every step and multiply into `ans` only when the current lowest bit of `n` is `1`.

- Total iterations: **`<= floor(log2 n) + 1`** (`O(log n)` time, `O(1)` space).
- **Negative exponent trap**: For `my_pow(x, INT_MIN)`, widen `long long e = n;` **before** negating `e = -e` and replacing `x = 1.0 / x` — otherwise `-INT_MIN` overflows signed 32-bit `int`!
- **Modular exponentiation**: Take `% mod` on every multiply, and initialize `res = 1 % mod` (handles `mod == 1` cleanly!).

![Binary exponentiation computing 3^13 by decomposing 13 into 1101 and multiplying base powers 3^1, 3^4, 3^8.](../figures/11-04-binary-exponentiation.svg "Squaring base every loop turn cuts 13 multiplications down to 4 steps.")

*Cross-link: For GCD, Sieve of Eratosthenes, and Fermat modular inverse, see [CP Chapter 07 — Number Theory and Bits](../../cp/chapter-07/01-gcd-and-lcm.md).*

## Common Traps

- Forgetting `res = 1 % mod` returns `1` instead of `0` when `exp == 0` and `mod == 1`.
- Writing `if (n < 0) { n = -n; x = 1.0 / x; }` on 32-bit `int n` overflows at `n = INT_MIN`.
- Computing `base * base` when `mod > 3e9` overflows `long long` (use `__int128` if `mod` nears `10^18`).

## Knowledge Check

1. How many loop iterations does `mod_pow(2, 1023, 1e9+7)` execute?
2. Why does `my_pow(2.0, INT_MIN)` crash under UBSan if you don't widen `n` to `long long` first?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
