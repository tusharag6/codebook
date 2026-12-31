---
sidebar_label: "03 · String matching and distinct subseq"
mdx:
  format: md
---

# Lesson 03 — Distinct Subsequences & Regex Matching

> **Chapter 15** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A scanner can recognize a pattern or count how many ways it appears. A yes/no answer loses multiplicity. Define what an empty pattern matches before adding special symbols.

**Micro-exercise · 5 minutes** — Mark every way to select aa from aaa in order. Compare that count with whether the entire string matches aa.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Counting how many ways `s` forms `t`, or matching `s` against pattern `p` with wildcards → **2D prefix DP** `dp[i][j]` over `s[0..i-1]` and `t/p[0..j-1]`.

- **Distinct Subsequences**: `dp[i][0] = 1` for all `i` (empty `t` is formed in 1 way: delete all of `s`).
  - Always option to skip `s[i-1]`: `dp[i-1][j]`.
  - If `s[i-1] == t[j-1]`, also option to match: `+ dp[i-1][j-1]`.
- **Regex Matching (`.` and `x*`)**:
  - `x*` matches **0 occurrences** of `x`: `dp[i][j - 2]`.
  - If `p[j-2]` matches `s[i-1]` (`p[j-2] == '.' || p[j-2] == s[i-1]`), `x*` can consume **1+ occurrences**: `dp[i - 1][j]`.
  - **Base case trap**: Empty `s` (`i = 0`) can still match `"a*b*"` via `dp[0][j] = dp[0][j - 2]` when `p[j - 1] == '*'`.

![Regex DP transition diagram for a star showing zero-copy jump left by 2 and consume-one jump up by 1.](../figures/15-03-regex-distinct-subseq.svg "Zero-copy jumps left across both the character and the star; consume stays at column j.")

## Common Traps

- Forgetting the `dp[0][j] = dp[0][j-2]` base row fails `s = ""`, `p = "a*b*"`.
- In Distinct Subsequences, intermediate unreachable cells can overflow 32-bit `int` (or even signed `long long` on adversarial inputs) — use `unsigned long long` or `double`/modulo as problem specifies.
- Confusing **Regex** `x*` (repeats preceding char `x`) with **Wildcard** `*` (matches any sequence independently).

## Knowledge Check

1. On `s = "aaa"`, `p = "a*"`, when `i = 2, j = 2`, which cell lets `*` consume the second `'a'`?
2. On `s = "rabbbit"`, `t = "rabbit"`, why is the answer `3`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
