---
sidebar_label: "01 · Frequency and anagrams"
mdx:
  format: md
---

# Lesson 01 — Frequency Arrays & Anagrams

> **Chapter 09** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A warehouse compares two labels ignoring order. Equal sets of letters can hide unequal counts. First define the alphabet and whether case matters.

**Micro-exercise · 5 minutes** — Compare aab and abb. Change the contract to allow uppercase. Explain which counts must remain distinct.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

When order does **not** matter and the alphabet is small (e.g., lowercase `'a'..'z'`), replace `O(N log N)` sorting and heap-heavy hash maps with a fixed **`std::array<int, 26>`**.

- **Balance invariant**: Increment for `s[i]`, decrement for `t[i]`. They are anagrams iff every bucket ends at `0`.
- Reject length mismatches immediately in `O(1)`.

![Fixed 26-bucket frequency difference balancing anagram and nagaram to zero.](../figures/09-01-frequency-anagram.svg "One shared count array cuts space to O(1) and avoids hash overhead.")

## Common Traps

- Forgetting `s.size() != t.size()` causes out-of-bounds reads on `t[i]`.
- Indexing `cnt[s[i] - 'a']` when the problem allows uppercase, digits, or Unicode — check constraints first.
- Using `std::map` inside a fixed-size sliding window when `array<int, 26>` gives `O(26)` comparison with zero allocations.

## Knowledge Check

1. On `s = "rat"`, `t = "car"`, which buckets remain non-zero after the single loop?
2. How does this same 26-bucket idea let you solve **Permutation in String** in `O(N)`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
