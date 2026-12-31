---
sidebar_label: "04 · Rolling hash Rabin Karp"
mdx:
  format: md
---

# Lesson 04 — Rolling Hash (Rabin-Karp)

> **Chapter 09** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A scanner compares many overlapping blocks. A short numeric fingerprint can reject unequal blocks cheaply, but different blocks can share a number. A match needs verification for exact answers.

**Micro-exercise · 5 minutes** — Using digit sums as a deliberately weak fingerprint, compare 23 and 41. Find two different three-digit blocks with equal fingerprints.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Comparing a pattern of length `M` against every window of text length `N` costs `O(N * M)`. A **polynomial rolling hash** turns each window comparison into `O(1)` arithmetic.

- Treat string `s[0..k-1]` as a base-`B` number modulo a large prime `MOD` (e.g., `B = 31` or `131`, `MOD = 1e9 + 7`).
- **Slide right by 1**: subtract the leaving char `s[l] * B^(M-1)`, multiply by `B`, add `s[r]`, all modulo `MOD`.
- **Accuracy guardrail**: Equal hash means *probably* equal, not guaranteed. Always verify characters on a hash match (or use double hashing with two independent moduli).

![Sliding window rolling hash dropping left character, shifting by base B, and adding right character modulo MOD.](../figures/09-04-rolling-hash.svg "Add MOD before taking % MOD after subtraction so negative remainders never leak in C++.")

## Common Traps

- In C++, `-1 % MOD` is `-1`, not `MOD - 1` — always add `+ MOD` before `% MOD` after subtraction.
- Using `int` for `h * B` overflows immediately when `MOD = 10^9 + 7` — use `long long`.
- Skipping the character check on a single-mod hash lets adversarial inputs cause false positives.

## Knowledge Check

1. Why do we map `'a'` to `1` instead of `0` in polynomial hashing?
2. What is the worst-case time complexity of Rabin-Karp if you verify characters on every hash collision?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
