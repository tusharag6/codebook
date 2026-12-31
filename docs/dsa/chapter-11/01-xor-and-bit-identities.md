---
sidebar_label: "01 · Xor and bit identities"
mdx:
  format: md
---

# Lesson 01 — XOR Identities & Missing Elements

> **Chapter 11** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

An access panel has four independent on/off switches. A bit is one switch. XOR reports differing positions. Repeating the same toggle restores the old setting.

**Micro-exercise · 5 minutes** — Start at 0101. Toggle 0011 twice, recording each position. Explain what changes if one toggle is missing.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

When elements appear in **pairs except one**, or you compare a complete range `0..n` against an incomplete array, **XOR (`^`)** cancels duplicates in **`O(N)` time and `O(1)` space** with zero risk of sum overflow.

- `x ^ x == 0` (self-inverse)
- `x ^ 0 == x` (identity)
- Commutative & associative: order does not matter!

![XOR cancellation collapsing pairs 4, 1, 2, 1, 2 down to unique element 4.](../figures/11-01-xor-identities.svg "Because XOR is commutative, paired values cancel regardless of position.")

*Cross-link: For subset enumeration and XOR basis problems in contests, see [CP Chapter 07 — Bits and XOR](../../cp/chapter-07/05-bits-and-xor.md).*

## Common Traps

- Using `n * (n + 1) / 2` in 32-bit `int` overflows when `n > 65535` — XOR never overflows!
- Assuming XOR finds a unique element when duplicates appear **3 times** (use per-bit count modulo 3 instead).
- Confusing operator precedence: `==` binds tighter than `&` and `^`, so always write `(x & mask) == 0`.

## Knowledge Check

1. What does `a ^ b ^ a` evaluate to for any integer `a, b`?
2. Why does `missing_number({1, 2, 3})` return `0` when the permitted values are 0 through 3?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
