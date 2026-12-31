---
sidebar_label: "04 · Bitwise trie max xor"
mdx:
  format: md
---

# Lesson 04 — Bitwise Trie (Maximum XOR)

> **Chapter 10** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

Before this drill, read Chapter 11 Lesson 01 if binary notation is unfamiliar. A three-bit number has places worth 4,2,1. A change at the highest place outweighs both lower places together.

**Micro-exercise · 5 minutes** — Write 1,3,6 using three places. Compare their XOR results with 4 and mark the first differing place.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

To maximize `a ^ b`, high bits dominate all lower bits combined (`2^k > 2^(k-1) + ... + 1`). Insert every number as a fixed-width binary string from **MSB (`bit 30`) down to LSB (`bit 0`)** into a **2-way Trie** (`next[2]`).

- **Greedy query invariant**: For each bit `b` of `x` from `30` down to `0`, take branch **`1 - b`** whenever it exists (setting bit `b` in the answer); otherwise fall back to branch `b`.
- Time per insert/query: **`O(31)` = `O(1)`** per number → **`O(N)`** total instead of `O(N^2)`.
- **Offline queries variant** (Max XOR with element `<= m`): sort queries by `m` and array values ascending; insert values `<= m` incrementally before querying.

![Bitwise Trie showing greedy choice of opposite bit from MSB to LSB for maximum XOR.](../figures/10-04-bitwise-trie-xor.svg "Picking the opposite bit at bit k beats every possible combination of lower bits.")

## Common Traps

- Inserting bits **LSB → MSB** breaks the greedy optimality completely.
- Forgetting the edge case in **offline queries** where no array element is `<= m` (return `-1`).
- Shifting `1 << 31` on signed 32-bit `int` is UB — stick to `b = 30..0` for non-negative `int`, or use `1U << b` / `uint32_t`.

## Knowledge Check

1. Why does picking the opposite bit at `b = 20` guarantee a larger XOR than matching `b = 20` and flipping bits `19..0`?
2. On `{3, 10, 5}`, trace `query(5)` in binary (4-bit width): `3=0011`, `10=1010`, `5=0101`. Which partner wins?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
