---
sidebar_label: "01 · Interval scheduling exchange"
mdx:
  format: md
---

# Lesson 01 — Interval Scheduling & Sweep Line

> **Chapter 12** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A room hosts the largest possible number of sessions. Starting early can occupy the room all day. To defend a choice, show how to replace part of an optimal schedule without losing a session.

**Micro-exercise · 5 minutes** — Compare 1,9), [2,4), [4,6), [6,8). Give a failing rule and state whether touching endpoints overlap.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Two classic interval questions look similar but sort **differently**:

- **Maximize non-overlapping meetings (N Meetings)**: sort by **`end` ascending**. By exchange argument, finishing earliest leaves the maximum remaining room time for every future meeting.
- **Count peak simultaneous rooms/platforms (Min Platforms)**: decouple arrivals and departures, sort **both arrays separately**, and sweep two pointers `i` (arrivals) and `j` (departures).
  - If `arr[i] <= dep[j]`, increment active count and advance `i`; else decrement and advance `j`.

![N Meetings timeline sorted by earliest finish time picking 4 non-overlapping meetings.

*Cross-link: For formal exchange-argument proofs and event sweep lines in contests, see [CP Chapter 04 — Exchange Arguments](../../cp/chapter-04/02-exchange-argument.md).*

## Common Traps

- Sorting meetings by `start` time or duration — counterexample: `[0, 100]` blocks `[1, 2], [3, 4], [5, 6]`.
- Using `>=` instead of `>` for N Meetings (or `<` instead of `<=` for Min Platforms) without checking whether touching endpoints conflict.
- Leaving `lastEnd = 0` fails if a meeting starts at time `0`! Initialize `lastEnd = INT_MIN` or pick the first meeting explicitly.

## Knowledge Check

1. On `meetings = [[0, 10], [1, 3], [4, 6]]`, what does sorting by `start` return vs sorting by `end`?
2. On `arrival = [900, 1000]`, `departure = [1000, 1100]`, why does `arr[i] <= dep[j]` give `2` platforms?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
