---
sidebar_label: "02 · Inorder kth and pred succ"
mdx:
  format: md
---

# Lesson 02 — Inorder Kth Smallest & Pred/Succ

> **Chapter 07** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

An ordered catalogue must answer both rank and nearest-price questions. Rank counts entries. A neighbour query compares values and must specify whether equality qualifies.

**Micro-exercise · 5 minutes** — For keys 1,3,8,12 mark rank three and the neighbours of 8 and 9. Distinguish strictly above from at least.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

The **inorder traversal** of any valid BST visits keys in **strictly ascending sorted order**.

- **Kth Smallest**: walk inorder (recursive or iterative stack) and stop the instant your counter hits `k`. Time `O(H + k)`, space `O(H)`.
- **Predecessor & Successor (`O(H)`)**:
  - **Successor** (smallest key `> target`): when `cur->val > target`, record `succ = cur` and go **left** to look for a tighter candidate; else go **right**.
  - **Predecessor** (largest key `< target`): mirror image — when `cur->val < target`, record `pred = cur` and go **right**; else go **left**.

![Sorted BST inorder sequence and branch walk highlighting how moving left updates successor and moving right updates predecessor.](../figures/07-02-bst-inorder-predsucc.svg "Every left turn from a node larger than key tightens the successor candidate in O(1).")

## Common Traps

- For **Successor**, using `>=` instead of `>` accidentally returns `key` itself instead of the strictly greater element.
- Flattening the entire BST into a `vector<int>` for Kth Smallest wastes `O(N)` memory when `k` is tiny.
- Confusing **strict** predecessor/successor (`<` / `>`) with floor/ceil (`<=` / `>=`).

## Knowledge Check

1. What single operator changes **BST Successor** into **BST Ceil**?
2. On a BST with root `6`, left child `4`, right child `8` (and right child of `8` equal to `10`), trace `succ` updates when searching for `key = 9`.

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
