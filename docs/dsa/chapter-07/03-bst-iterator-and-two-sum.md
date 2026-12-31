---
sidebar_label: "03 · BST iterator and two sum"
mdx:
  format: md
---

# Lesson 03 — Lazy BST Iterator & Two Sum IV

> **Chapter 07** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A catalogue has too many entries to copy. An iterator is a paused traversal that can resume on demand. The saved path represents unfinished work.

**Micro-exercise · 5 minutes** — Draw a balanced tree with keys 1 through 7. Pause after yielding 2, list outstanding ancestors and explain which nodes must never appear twice.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

An **inorder iterator** pauses recursion explicitly using a `std::stack<TreeNode*>` holding only the current left spine (`O(H)` space instead of `O(N)`).

- `push_all(node)` walks down `node->left` pushing every node onto the stack.
- `next()` pops `top`, calls `push_all(top->right)`, and returns `top->val`.
- **Two Sum IV on a BST**: pair a **forward iterator** (`left` spine, smallest-up) with a **reverse iterator** (`right` spine, largest-down). You get sorted two-pointers in **`O(N)` time and `O(H)` space**!

![Stack-based BST iterator showing push_all down the left spine and popping a node to push its right child left spine.](../figures/07-03-bst-iterator.svg "Every node is pushed once and popped once, making next() amortized O(1).")

## Common Traps

- Calling `next()` when `has_next()` is false (UB on `st.top()`).
- In Two Sum IV, forgetting the **`l < r`** stop condition lets the forward and reverse pointers cross and pair a node with itself (`2 * node->val == k`).
- Assuming `next()` is worst-case `O(1)` — a single call can take `O(H)`, while **amortized** cost across calls is `O(1)`.

## Knowledge Check

1. Why is the amortized time of `next()` `O(1)` even though `push_left(cur->right)` contains a `while` loop?
2. In Two Sum IV with `target = 10` and a BST containing `[5]`, what bug happens if you loop `while (l <= r)` instead of `while (l < r)`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
