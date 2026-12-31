---
sidebar_label: "03 · Fast power"
mdx:
  format: md
---

# Lesson 03 — Raise to a huge power

> **Chapter 07** · **Phase 1** · **Estimated time**: 20 min

## 1. Three to the billionth
Ida needs the last digits of `3^1000000000`. A loop multiplying by `3` a billion times is too slow for many queries, and the true number has hundreds of millions of digits. How can both problems go away?

## 2. Why squaring?
`3^16` needs only four multiplications if you square: `3^2, 3^4, 3^8, 3^16`. Any exponent is a sum of powers of two, its binary form, so about `2 log e` multiplications suffice.

And only the remainder is wanted. The **remainder** `x % m` can be taken after every multiplication without changing the final remainder.

## 3. The idea as steps
Keep three values: `result` (starts at `1`), `base`, and the remaining exponent `e`. Repeat while `e > 0`:

1. If `e` is odd, multiply `result` by `base`, then take `% m`.
2. Square `base`, then take `% m`.
3. Halve `e`, dropping the remainder.

Each round handles one binary digit of `e`, so there are about 30 rounds for `10^9` and 60 for `10^18`.

Reduce `base` with `% m` once before the first round. Then both products are of two values below `m`. With `m` near `10^9` a product is about `10^18`, which fits in `long long`, whose limit is about `9.2 * 10^18`. With `m` near `10^18` they would not fit, and you would need `__int128`, a compiler-provided 128-bit type.

## 4. Computing 3^13 mod 100
`13` in binary is `1101`, that is `8 + 4 + 1`.

![Computing three to the thirteenth modulo one hundred by halving the exponent over four rounds.](../figures/07-03-fast-power.svg "One squaring per binary digit of the exponent")

```text
e     odd?   result            base afterwards
13    yes    1 * 3   = 3       3^2 = 9
6     no     3                 9^2 = 81
3     yes    3 * 81  = 43      81^2 = 61
1     yes    43 * 61 = 23      61^2 = 21
answer 23
```

All numbers shown are remainders modulo `100`. Check: `3^13 = 1,594,323`, which ends in `23`.

Write this as a function `power(base, e, m)` yourself: it is about eight lines and the Chapter's Task asks for it.

Special cases: `e = 0` gives `1` (by convention here also for `0^0`; read what the statement says), and `m = 1` gives `0`.

Why the answer is right: before and after every round, `result * base^e`, taken modulo `m`, stays the same. At the start it is `1 * 3^13`. When `e` is odd, one copy of `base` moves into `result`. Squaring `base` while halving the even rest changes nothing, since `b^(2k) = (b*b)^k`. When `e` reaches `0`, `base^0` is `1`, so `result` alone holds the value. A statement that stays true through a loop like this is an invariant, the same tool as in Chapter 04.

## 5. Trade-offs and misconceptions
- **"Use `pow` from the library."** `pow` works in `double`, which cannot hold large whole numbers exactly and has no remainder step.
- **"Take `%` only at the end."** The intermediate value overflows long before.
- **"`a^(b^c)` can reduce `b^c` by `m`."** Exponents do not reduce by the same modulus. For a prime `m` and `a` not a multiple of `m`, they reduce by `m - 1`. This is **Fermat's little theorem**: `a^(m-1) % m` is `1`.
- **Trade-off:** for one small exponent a plain loop is clearer.

The same squaring works for anything you can multiply in any grouping, such as matrices, which is how very long sequences are computed in few steps.

## 6. Knowledge Check

1. How many rounds does the method take for `e = 64`, and how many for `e = 63`?
2. Trace `2^10 mod 1000` in the table format.
3. With `m = 10^9 + 7`, what is the largest product that occurs, and does it fit?

## 7. Micro-exercise

Compare by hand the multiplications needed for `x^31` by a plain loop and by squaring. Then find an exponent below 32 where squaring needs the most. A good answer shows the binary form for each count.

## 8. Feedback and correction

Send your counts with `READY`. Your instructor will ask for `a^(b^c)` modulo a prime. If you reduced the exponent by `m`, test with `a = 2`, `m = 5`, exponent `5`.
