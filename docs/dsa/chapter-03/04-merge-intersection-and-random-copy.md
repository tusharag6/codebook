---
sidebar_label: "04 · Merge intersection and random copy"
mdx:
  format: md
---

# Lesson 04 — Merge, Intersection & Copy Random Pointer

> **Chapter 03** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

Two playlists may share a tail, contain equal songs or have cross-links. Equal song titles alone cannot identify a shared object. Give each object a distinct address on paper.

**Micro-exercise · 5 minutes** — Draw two different nodes labelled 4 sharing a final node labelled 9. Describe what must be shared after a deep copy and what must be separate.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Complex multi-pointer list problems collapse into clean linear passes once you avoid extra lookup maps:

- **Merge two sorted lists**: attach smaller node to `tail->next` behind a dummy head, then link the remaining non-null list in `O(1)`.
- **Intersection of two lists**: walk `pA` along `A` then switch to `headB`; walk `pB` along `B` then switch to `headA`. Both travel `len(A) + len(B)` steps and meet at the intersection (or both hit `nullptr`).
- **Copy List with Random Pointer (`O(1)` extra space)**:
  1. **Interleave** each clone right after its original: `orig -> clone -> orig.next`.
  2. **Assign random**: `clone->random = orig->random ? orig->random->next : nullptr`.
  3. **Detach** the two lists, restoring the original list completely.

![Three-step diagram for cloning random pointer list showing interleave, random link copy via next, and detach.](../figures/03-04-random-copy.svg "Interleaving maps every original node to its clone at orig->next without a hash table.")

## Common Traps

- Forgetting to **restore** `cur->next = clone->next` in Step 3 mutates the caller's input list (rejected by LeetCode and tests).
- Dereferencing `cur->random->next` without checking `cur->random != nullptr` segfaults immediately.
- Shallow-copying `clone->random = cur->random` points the clone back into the original list instead of the cloned list.

## Knowledge Check

1. Why do `pA` and `pB` terminate at `nullptr` instead of looping forever when two lists have **no** intersection?
2. After Step 1 on `A -> B -> nullptr`, what does `cur = clone->next` advance `cur` to?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
