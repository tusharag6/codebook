---
sidebar_label: "02 · Deadlines and fractional knapsack"
mdx:
  format: md
---

# Lesson 02 — Deadlines & Fractional Knapsack

> **Chapter 12** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A truck can split grain but cannot split sealed boxes. A rule that works for a fraction may fail for an entire item. Separately, deadlines constrain when a job fits.

**Micro-exercise · 5 minutes** — Give a capacity and two items where taking the most valuable first wastes space. Repeat when fractions are permitted.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

When items or jobs compete for a **scarce budget** (capacity or unit time slots), greedy works only when the resource is **divisible** or **uniformly sized**:

- **Fractional Knapsack** (items divisible): sort by **value/weight ratio descending**. Take whole items while they fit, then take a fraction of the next item.
  - **Accuracy guardrail**: Greedy **fails** on **0/1 Knapsack** (indivisible items) and on non-canonical **Coin Change** (e.g., coins `{1, 3, 4}`, target `6` → greedy picks `4+1+1 = 3` coins, optimal is `3+3 = 2`).
- **Job Sequencing** (every job takes 1 slot `[1..deadline]`): sort by **profit descending**, and place each job in the **latest free slot `<= deadline`** so earlier slots stay open for tighter deadlines.

![Two-panel comparison showing Fractional Knapsack ratio order and Job Sequencing latest-free-slot placement.](../figures/12-02-job-seq-knapsack.svg "Placing high-profit jobs as late as their deadline allows preserves slots for tighter jobs.")

## Common Traps

- Computing `a.first / a.second` using **integer division** truncates ratios (e.g., `5/2 == 4/2 == 2`). Cross-multiply in `long long` instead.
- Placing a job in slot `1` instead of the **latest** free slot `<= deadline` blocks future deadline-`1` jobs.
- Applying greedy coin change to arbitrary denominations — always verify canonical coin structure first (otherwise use DP in Chapter 14).

## Knowledge Check

1. Give a counterexample where sorting Fractional Knapsack items by **value descending** (ignoring weight) fails.
2. On jobs `{deadline: 2, profit: 100}`, `{deadline: 1, profit: 50}`, which slot gets the `100`-profit job?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
