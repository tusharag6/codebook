---
sidebar_label: "03 · Binary search on answer"
mdx:
  format: md
---

# Lesson 03 — Binary Search on Answer

> **Chapter 02** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A printer must finish by noon. Testing every possible speed wastes work if a faster speed can never finish later. The useful object is the line of yes/no results, even when the speeds are not stored.

**Micro-exercise · 5 minutes** — For jobs 2 and 5 taking whole minutes per job at a fixed rate, mark which rates 1 through 6 meet a three-minute deadline. Defend the direction.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

When a problem asks for the **"minimum possible maximum"** (Allocate Books, Ship Packages, Koko) or **"maximum possible minimum"** (Aggressive Cows) and you can write an `O(N)` greedy check `ok(x)`, binary search the **answer space** directly.

- **Pattern A — Minimize feasible `x`** (`F F F T T T`): keep `r = mid` when `ok(mid)` is true, else `l = mid + 1`.
- **Pattern B — Maximize feasible `x`** (`T T T F F F`): pick upper midpoint `mid = l + (r - l + 1) / 2` to avoid infinite loops; keep `l = mid` when `ok(mid)` is true, else `r = mid - 1`.

![Boolean timeline comparing F F F T T T minimize feasible answer against T T T F F F maximize feasible answer.](../figures/02-03-bs-on-answer.svg "Maximizing uses upper mid to prevent l = mid from stalling when r = l + 1.")

*Cross-link: For contest-style BS on answer with tight floating-point/integer limits, see [CP Chapter 06 — Binary Search](../../cp/chapter-06/03-search-on-the-answer.md).*

## Common Traps

- Setting `lo = 0` for Koko Eating Bananas causes division by zero in `ceil(pile / mid)`. Start at `lo = 1`.
- Summing page counts or stall distances in 32-bit `int` overflows when `N <= 10^5` and values reach `10^9`. Use `long long`.
- In Pattern B (`lo = mid`), forgetting `+ 1` in `mid = lo + (hi - lo + 1) / 2` causes an infinite loop when `hi == lo + 1` and `ok(lo)` is true.
- For Allocate Books, forgetting the lower bound `lo = max(pages)` allows a book larger than `mid` to never fit.

## Knowledge Check

1. For Aggressive Cows on sorted stalls `[1, 2, 4, 8, 9]` with `k = 3`, what are the tight initial bounds `[lo, hi]`?
2. Why does `ceiling division` `(p + mid - 1) / mid` beat `std::ceil((double)p / mid)` for large `long long` values?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
