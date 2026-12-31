---
sidebar_label: "03 · Reversal and k group"
mdx:
  format: md
---

# Lesson 03 — Reversal & k-Group Rewiring

> **Chapter 03** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

An editor reverses a run of linked clips. Replacing a link may disconnect the only route to the rest. Before every change identify all pieces that must remain reachable.

**Micro-exercise · 5 minutes** — Sketch A→B→C→D→E in groups of two. Mark the incoming edge, outgoing edge and incomplete final group.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

**Iterative reversal** flips every `next` arrow in one pass using three pointers (`prev`, `cur`, `nxt`) and `O(1)` extra space.

- **Reversal invariant**: at the start of every iteration, `prev` is the head of the already-reversed prefix, and `cur` is the head of the untouched suffix.
- **k-Group invariant**:
  1. Walk `k` steps ahead from `groupPrev` to verify a **full group of `k` nodes exists**; if not, stop and leave the tail intact.
  2. Reverse the `k` nodes so `cur` stops at `nextGroup`.
  3. Stitch `groupPrev->next = groupEnd`, `groupStart->next = nextGroup`, then advance `groupPrev = groupStart`.

![List 1 to 2 to 3 to 4 to 5 reversed in groups of k equals 2 showing groupPrev stitching to groupEnd and tail 5 untouched.](../figures/03-03-reversal-kgroup.svg "Save groupStart before reversing because it becomes the new tail of that group.")

## Common Traps

- Forgetting `ListNode* nxt = cur->next` before `cur->next = prev` loses the entire rest of the list.
- Reversing a leftover partial group (`< k` nodes) at the end of `reverseKGroup` — always check `k` nodes exist **before** flipping pointers.
- Forgetting to point `oldGroupHead->next` to `nextGroup` leaves a dangling pointer or creates a cycle inside the list.

## Knowledge Check

1. After reversing the links of 1 → 2 → 3, which object is the new head and where does the original head point?
2. In `reverseKGroup` with `k = 3` on `1 -> 2 -> 3 -> 4 -> 5`, what is the exact final list?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
