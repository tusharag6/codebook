---
sidebar_label: "04 · Greedy scheduling heaps"
mdx:
  format: md
---

# Lesson 04 — Greedy Scheduling with Priority Queues

> **Chapter 08** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

Two identical jobs need a cooling gap. The most abundant job might be forbidden at the current time. Separate the question of eligibility from preference.

**Micro-exercise · 5 minutes** — Schedule A,A,B with two full intervening slots between A jobs. Mark every forced idle slot and repeat with another B.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

When repeated items must satisfy a **cooldown gap `n`** (Task Scheduler, Reorganize String), always schedule the **highest remaining frequency** task that is currently ready — leaving the heaviest task for last forces extra idle slots.

- **Max-heap + cooldown queue**: track `time`. Each tick, pop the top count from `maxHeap`, decrement it, and if `cnt > 0`, push `{cnt, time + n}` into a FIFO `cooldown` queue. When `cooldown.front().ready_time == time`, push it back into `maxHeap`.
- **Closed-form check (`Task Scheduler`)**: let `maxF` be the highest frequency and `countMax` the number of tasks tied at `maxF`. Answer is **`max((int)tasks.size(), (maxF - 1) * (n + 1) + countMax)`**!

![Task Scheduler timeline showing max-frequency frame slots A _ _ A _ _ A with cooldown n=2 and idle fill.](../figures/08-04-task-scheduler.svg "Other tasks fill the idle gaps between the max-frequency anchor frames; if there are enough, zero idle ticks occur.")

*Cross-link: For contest exchange-argument greedy proofs paired with priority queues, see [CP Chapter 11 — Priority Queues](../../cp/chapter-11/01-priority-queues.md).*

## Common Traps

- Forgetting `std::max((int)tasks.size(), frames)`: when there are many distinct tasks, all slots fill with zero idles and `frames < tasks.size()`.
- In the simulation approach, jumping `time` without keeping `ready_time` consistent skips or double-executes cooldown tasks.
- Mixing up **total slots** `(maxF - 1) * (n + 1) + countMax` with `maxF * (n + 1)` (which wrongly counts an extra cooldown tail after the very last task).

## Knowledge Check

1. On `tasks = ['A','A','A','B','B','B']` with `n = 0`, what does `(maxF - 1) * (n + 1) + countMax` give, and why does `std::max(tasks.size(), frames)` save the answer?
2. When a problem asks to actually **output** the valid task sequence (not just its length), which approach do you need: the formula or the max-heap + cooldown queue?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
