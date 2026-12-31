---
sidebar_label: "01 · Hashing and complement"
mdx:
  format: md
---

# Lesson 01 — Hashing & Complement Lookup

> **Chapter 01** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A parcel desk pairs packages to reach a weight limit exactly. With 100 parcels there are 4,950 pairs. When a new parcel arrives, how much of the past actually matters? A lookup table connects a value to evidence of where it occurred.

**Micro-exercise · 5 minutes** — Trace weights 6,1,6 for target 12. Label the positions available before each arrival. Repeat with just one 6.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

When a brute-force loop searches earlier indices for a matching value (`target - x`, duplicate key, canonical signature like sorted string), trade `O(N)` memory for `O(1)` average lookup.

- **Core invariant**: Check `seen` **before** inserting the current element when pairing distinct indices (`j < i`).

![Two Sum complement trace showing check-before-insert on array 3, 2, 4 with target 6.](../figures/01-01-hashing-lookup.svg "Inserting after lookup prevents element 3 at index 0 from matching itself.")

## Common Traps

- Inserting all elements first and forgetting `it->second != i`.
- Overflow in `target - nums[i]` when values approach `INT_MIN` / `INT_MAX` — cast to `long long` if needed.
- Using a `std::vector<int>` as an `unordered_map` key (it has no default `std::hash`). Serialize counts to a `std::string` or sort the key instead.

## Knowledge Check

1. On `nums = [3, 3]`, `target = 6`, trace what happens with check-before-insert. Does it return `{0, 1}`?
2. Why does `target - nums[i]` fail on `nums = [-5, 2]`, `target = INT_MAX` if `nums[i] = -5`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
