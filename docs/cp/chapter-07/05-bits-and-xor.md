---
sidebar_label: "05 · Bits and xor"
mdx:
  format: md
---

# Lesson 05 — The switches inside a number

> **Chapter 07** · **Phase 1** · **Estimated time**: 20 min

## 1. One sock is missing
A list holds `200,001` numbers. Every value appears twice except one. Kofi must find it using almost no extra memory. A map works, but there is a solution in two lines. What makes pairs disappear?

## 2. Why look at bits?
A number is stored as **bits**, each worth a power of two: `13 = 8 + 4 + 1 = 1101`. Operations that act on each bit separately run in one step and have useful laws.

## 3. The operations
| Operator | Name | Result bit is 1 when |
| --- | --- | --- |
| `&` | and | both are 1 |
| `\|` | or | at least one is 1 |
| `^` | XOR | exactly one is 1 |

`x << k` shifts bits left, multiplying by `2^k`. `x >> k` shifts right, dividing and dropping the remainder.

XOR obeys: `x ^ x = 0`, `x ^ 0 = x`, and the order does not matter. So XOR of the whole list cancels each pair:

```cpp
int only = 0;
for (int x : a) only ^= x;
```

Testing and changing bit `i`:

```cpp
bool on = (mask >> i) & 1;
mask |= 1 << i;       // set
mask &= ~(1 << i);    // clear
mask ^= 1 << i;       // flip
```

`~` flips every bit.

## 4. The list 5 3 5 7 3
![Running XOR of five numbers in binary, where pairs cancel and seven remains.](../figures/07-05-bits-and-xor.svg "Equal values cancel under XOR, in any order")

```text
step      binary       value
start     000          0
^ 5       101          5
^ 3       110          6
^ 5       011          3
^ 7       100          4
^ 3       111          7
```

The survivor is `7`.

Write parentheses around bit tests. `x & 1 == 0` means `x & (1 == 0)`, which is always `0`, because `==` binds tighter than `&`.

A set of up to 30 items fits in one `int`, one bit per item, as in the subset loop of Chapter 03. `__builtin_popcount(x)` returns the number of bits that are 1, the size of that set.

Masks also describe groups of switches. With three lamps, `mask = 5`, binary `101`, means lamps 0 and 2 are on. Pressing a button that toggles lamps 0 and 1 is `mask ^ 3`: `101 ^ 011 = 110`. Pressing it again returns `101`, because XOR with the same value undoes itself. So the order of button presses never matters, and pressing any button twice is the same as not pressing it. That cuts many puzzle searches down to "which buttons are pressed once".

## 5. Trade-offs and misconceptions
- **"`^` is power."** It is XOR. `2 ^ 3` is `1`.
- **"`1 << 31` is fine."** It does not fit in a signed `int` the way you expect. Use `1LL << k` for large `k`.
- **"XOR finds any odd one out."** It needs every other value to appear an even number of times. With triples it fails.
- **Trade-off:** bit tricks are fast and compact, and hard to read. Name the operation in a short function when it is not obvious.

A XOR prefix array, as in Chapter 05, answers the XOR of any range: `p[r] ^ p[l-1]`, because the shared part cancels.

Many bit problems are solved one bit position at a time: count how many numbers have bit `i` set, then reason about that count alone.

## 6. Knowledge Check

1. Compute `12 & 10`, `12 | 10` and `12 ^ 10` in binary and decimal.
2. How do you test whether a positive number is a power of two using `&`? Try `8` and `12`.
3. Why does `x ^ y ^ x` equal `y`?

## 7. Micro-exercise

Given `n` numbers, count for each bit position 0 to 5 how many have it set, then compute the sum over all pairs of their XOR from those counts. Check with a double loop for `n <= 10`. A good answer shows both totals agreeing.

## 8. Feedback and correction

Send both totals with `READY`. Your instructor will ask the same for `&`. If your counts disagree with the loop, check which pairs you counted twice.
