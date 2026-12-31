---
sidebar_label: "02 · Bit counting and reversal"
mdx:
  format: md
---

# Lesson 02 — Bit Counting, Power of Two & Reversing Bits

> **Chapter 11** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A device displays four lamps. Counting lit lamps and reversing their positions are different operations. Leading dark positions matter when reversing.

**Micro-exercise · 5 minutes** — Use 0011 and 1000. Compare four-place and eight-place reversals. State the width before predicting.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Subtracting `1` flips the **lowest set bit** to `0` and turns all trailing `0`s into `1`s. Therefore:

- **`n & (n - 1)`** clears the **lowest set bit** in `O(1)`.
- **Power of Two**: `n > 0 && (n & (n - 1)) == 0` (exactly one set bit!).
- **Brian Kernighan popcount**: repeat `n &= (n - 1)` until `n == 0`; runs only once per set bit.
- **Counting Bits (`0..n`)**: `ans[i] = ans[i >> 1] + (i & 1)` builds all counts in `O(N)`.
- **Reverse Bits (`uint32_t`)**: loop 32 times doing `res = (res << 1) | (n & 1); n >>= 1;`.

![Brian Kernighan step clearing the lowest set bit of 12 (1100) using n & (n - 1).](../figures/11-02-kernighan-reverse.svg "Powers of two become zero after clearing their single set bit — remember to guard n > 0.")

## Common Traps

- Evaluating `INT_MIN - 1` as signed 32-bit `int` is **UB** (caught immediately by UBSan!). Guard `n > 0` **before** subtracting, or cast to `unsigned`.
- Running `while (n)` instead of `for (int b = 0; b < 32; ++b)` in `reverse_bits` stops early and forgets to shift the leading zeros!
- In C++20, `std::popcount(x)` from `<bit>` only accepts **unsigned** integer types.

## Knowledge Check

1. Why does `is_power_of_two(0)` return `true` if you forget `n > 0`?
2. On `n = 1` (`0b000...001`), why must `reverse_bits` loop all 32 iterations?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
