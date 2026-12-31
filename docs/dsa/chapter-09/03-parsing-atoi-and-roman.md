---
sidebar_label: "03 · Parsing atoi and roman"
mdx:
  format: md
---

# Lesson 03 — String Parsing: atoi, Roman & Versions

> **Chapter 09** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A form accepts a numeric prefix followed by units. Converting the entire text blindly mixes syntax errors and overflow. Define exactly where reading begins and ends.

**Micro-exercise · 5 minutes** — Mark the consumed portion of "  -012kg", "+", and "41 5". Decide how your specification treats a sign without digits.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Parsing problems rarely need clever data structures — they test **strict state order** and **overflow-safe clamping**.

- **`atoi`**: skip leading `' '` → optional single `'+'`/`'-'` → read contiguous ASCII digits → stop on first non-digit. Check overflow **before** multiplying by `10`.
- **Roman to Integer**: if `val(s[i]) < val(s[i + 1])`, **subtract** `val(s[i])`; otherwise **add** it.
- **Compare Version**: parse one dot-separated integer at a time from both strings; treat missing revisions as `0`.

![State pipeline for atoi showing skip spaces, read sign, accumulate digits with overflow guard, and stop on junk.](../figures/09-03-parsing-atoi-roman.svg "Multiply-and-add overflow must be checked before the operation, or UBSan traps.")

## Common Traps

- Passing signed `char` directly to `std::isdigit(s[i])` is UB for negative bytes — cast to `unsigned char`.
- Checking `if (val * 10 + d > INT_MAX)` in 32-bit `int` overflows **before** the comparison runs.
- Accepting `"+-12"` as `-12` instead of stopping after one optional sign and returning `0`.
- Parsing version `"1.10"` lexicographically (`"1.10" < "1.2"`) instead of numerically (`10 > 2`).

## Knowledge Check

1. On `s = "-2147483648"`, what happens in a parser using a wide accumulator if `val` hits `2147483648` with `sign == -1`?
2. Trace `roman_to_int("MCMXCIV")` left to right: which symbols are subtracted?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
