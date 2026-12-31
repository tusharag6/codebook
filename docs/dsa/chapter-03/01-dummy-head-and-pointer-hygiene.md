---
sidebar_label: "01 · Dummy head and pointer hygiene"
mdx:
  format: md
---

# Lesson 01 — Dummy Head & Pointer Hygiene

> **Chapter 03** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A train loses its first carriage. A pointer stores a location, and changing a link changes which carriage is reachable. Draw a temporary predecessor outside the train so the first carriage also has an incoming link.

**Micro-exercise · 5 minutes** — Draw X→Y→Z. Remove X, then Y on paper. Mark the object that owns each node and which links are merely borrowed.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Anytime a linked list operation might **modify, insert before, or delete the `head` node** (Remove Nth From End, Merge Two Sorted Lists, Partition, Add Two Numbers), place a stack-allocated **dummy sentinel node** before `head`.

- **Core invariant**: `dummy.next` always points to the current true head of the result list, so every node has a valid predecessor.
- **Pointer rewiring order**: save `next` **before** overwriting a link; guard dereferences left-to-right (`cur != nullptr && cur->next != nullptr`).
- Under **ASan/LSan**, unlink-and-return without leaking heap nodes you allocated internally.

![Stack dummy sentinel node pointing to head 10, node 20, node 30, and null with bypassed head arrow.](../figures/03-01-dummy-head.svg "With a dummy node, deleting head uses the exact same prev->next = prev->next->next line as any middle node.")

## Common Traps

- Returning the original `head` instead of `dummy.next` after `head` was removed or replaced.
- Dereferencing `cur->next->val` when `cur->next == nullptr` — caught immediately as SIGSEGV / UBSan null-dereference.
- Forgetting `ListNode` uses `->` for pointers and `.` for the stack-allocated `dummy`.

## Knowledge Check

1. Why is `ListNode dummy(0, head)` on the stack safer than `new ListNode(0, head)` under LeakSanitizer?
2. On a 1-node list `[5]`, what happens to `dummy.next` after removing node `5`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
