---
sidebar_label: "03 · Binary arithmetic and shifts"
mdx:
  format: md
---

# Lesson 03 — Binary Arithmetic Without + & Safe Shifts

> **Chapter 11** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A binary counter rolls over when the lowest positions are full. Carries can continue through several places. Signed values and shifts require explicit width assumptions.

**Micro-exercise · 5 minutes** — Trace 0111 plus 0001 one column at a time. Repeat with 1111 and record what exceeds four positions.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Adding two binary numbers splits cleanly into two independent operations:

- **Sum without carry**: `a ^ b`
- **Carry bits**: `(a & b) << 1`
- A carry can create another carry one column farther left. Trace one column at a time until no carry remains.
- **C++20 shifts.** For a valid count, the left shift retains the low bits of the mathematical result. Unsigned 32-bit values make the intended width clear here. A signed right shift preserves the sign on this toolchain, whereas an unsigned right shift fills with zeros.

![Half-adder loop splitting binary addition into XOR partial sum and shifted AND carry until carry is zero.](../figures/11-03-half-adder-shifts.svg "Unsigned 32-bit arithmetic wraps cleanly modulo 2^32 and handles negatives without UB.")

## Common Traps

- The shift count must be nonnegative and below the width of the promoted left operand. Casting the result afterwards cannot repair an invalid count.
- Shifting by `>= 32` on a 32-bit integer (e.g., `1 << 32`) is **undefined behavior**, not `0`.
- With a 32-bit int, `1 << 40` has an invalid count. Choose a wide enough left operand first, for example `1LL << 40`.

## Knowledge Check

1. Trace `sum_without_plus(5, 7)` (`0101` and `0111`) iteration by iteration until `ub == 0`.
2. Why is a shift count of 32 invalid for a 32-bit promoted left operand even when the value is unsigned?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
