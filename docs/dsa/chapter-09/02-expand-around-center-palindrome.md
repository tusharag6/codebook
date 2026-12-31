---
sidebar_label: "02 · Expand around center palindrome"
mdx:
  format: md
---

# Lesson 02 — Expand Around Center (Palindromes)

> **Chapter 09** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A mirror word can have a letter or a gap at its centre. Testing only letters misses even lengths. Think of matching positions equally far away.

**Micro-exercise · 5 minutes** — Mark every possible centre of noonx. Trace one matching gap and one failing letter. State a tie rule.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Every palindrome mirrors around either **1 character** (odd length, center `(i, i)`) or **2 adjacent characters** (even length, center `(i, i + 1)`).

- That gives **`2N - 1` centers total**. Expanding outward while `l >= 0 && r < n && s[l] == s[r]` runs in `O(N^2)` worst-case time and **`O(1)` extra space**.
- **After the loop exits**, `l` and `r` sit **one step past** the palindrome, so the valid span is `[l + 1, r - 1]` with length `r - l - 1`.

![Expand around center diagram comparing odd center at i and even center between i and i+1 on babad and cbbd.](../figures/09-02-expand-palindrome.svg "After the while loop stops, the matched palindrome length is r - l - 1, not r - l + 1.")

## Common Traps

- Checking only odd centers `(i, i)` misses `"bb"` in `"cbbd"`.
- Returning `s.substr(l, r - l + 1)` after the loop instead of `s.substr(l + 1, r - l - 1)`.
- Calling `s.substr(...)` inside the inner loop allocates repeatedly — track only `(bestStart, bestLen)` and slice once at the end.

## Knowledge Check

1. On `"cbbd"`, trace `expand(1, 2)`. What are `l` and `r` when the `while` loop stops?
2. Why does this take `O(N^2)` on `"aaaa...a"` even though each mismatch stops early on random strings?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
