---
sidebar_label: "05 · KMP lps and z function"
mdx:
  format: md
---

# Lesson 05 — KMP (LPS Array) & Z-Function

> **Chapter 09** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A search almost matches a repeated prefix. Restarting from the beginning repeats comparisons. A border is a shorter string occurring at both ends. Study one border table before comparing alternative tables.

**Micro-exercise · 5 minutes** — List proper borders of ababa. At the last character compare a prefix ending there with a match starting there.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

When you need **guaranteed deterministic `O(N + M)`** pattern matching (zero hash collisions), reuse what already matched instead of restarting at index `0`.

- **KMP prefix function (`lps[i]`)**: length of the longest **proper** prefix of `p[0..i]` that is also a suffix of `p[0..i]`. On mismatch at `j`, jump `j = lps[j - 1]` — never move text pointer `i` backward.
- **Z-function (`z[i]`)**: length of the longest substring starting at `i` matching a prefix of `s` (with `z[0] = 0`). Keep the rightmost matched **Z-box** `[l, r]` to copy prior matches before extending.

![LPS array trace for pattern ababd showing fallback index jumps on mismatch.](../figures/09-05-kmp-lps.svg "Every fallback strictly shrinks j while i only increases, bounding total work to O(N + M).")

## Common Traps

- Forgetting `while (j > 0 && ...)` and using `if` instead — a mismatch can require multiple fallbacks!
- Setting `j = lps[j]` instead of `j = lps[j - 1]` causes an infinite loop.
- In Z-function trick `pat + '#' + text`, picking a separator `'#'` that can actually appear inside `pat` or `text`.

## Knowledge Check

1. What is `lps` for `"abab"`? What about `"aaaa"`?
2. How does computing `lps` on `s + '#' + reverse(s)` tell you the minimum characters to add at the front to make `s` a palindrome?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
