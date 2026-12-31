---
sidebar_label: "04 · Studio workflow"
mdx:
  format: md
---

# Lesson 04 — Studio `g++` Workflow & Local Testing

> **Chapter 00** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A program builds but fails on the judge. Compilation checks that C++ can be translated. A test checks one observed result. A sanitizer instruments the program to catch certain invalid operations while it runs.

**Micro-exercise · 5 minutes** — Run `make -Bn test` in Chapter 00. Identify one compiler command and one test invocation. Explain why neither result proves correctness.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Every Chapter in this Track ships **TODO starter headers** (`src/*.hpp`) and **sample test harnesses** (`tests/*.test.cpp`) compiled in WSL 2 Ubuntu with:

```text
g++ -std=c++20 -O2 -Wall -Wextra -fsanitize=address,undefined -fno-sanitize-recover=all
```

AddressSanitizer (ASan) checks memory accesses. UndefinedBehaviorSanitizer (UBSan) can detect errors such as signed overflow. They inspect executed paths. A vector may reserve space for ten elements while holding only two. Accessing the third is invalid even when the checker stays quiet. Try checked access with `at()` while debugging.

![Four-step loop: edit starter .hpp, run CHECK with ASan/UBSan, submit on real judge, log cue and invariant in notes.md.](../figures/00-04-studio-loop.svg "Local sample tests check your interface and edge cases; final judgment happens on the real judge.")

## Terminal Quick Commands (WSL 2)

```bash
make test                       # run every required test in this Chapter
make test T="stl_frequency"     # run one test binary
```

## Common Traps

- Passing `CHECK` here **only** runs the curated sample cases — never treat it as a full hidden judge suite.
- Leaving `TODO_STUB("...")` in place shows `Unfinished TODO` in the CHECK panel instead of a crash.
- Ignoring `-Wall -Wextra` warnings (like signed/unsigned comparisons or unused variables) hides real logic bugs.

## Knowledge Check

1. Your function passes samples on LeetCode's default run button but fails with `signed integer overflow` in Studio. Which compiler flag caught it?
2. Why does Studio keep `tests/*.test.cpp` read-only and require final submission on the real judge?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
