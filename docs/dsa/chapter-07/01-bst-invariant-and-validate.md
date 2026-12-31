---
sidebar_label: "01 · BST invariant and validate"
mdx:
  format: md
---

# Lesson 01 — BST Invariant, Bounds & LCA

> **Chapter 07** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A catalogue branches by price. Every earlier turn imposes a restriction on all later prices. Checking only the immediate parent forgets restrictions from above.

**Micro-exercise · 5 minutes** — Place 12 as the right child of 5 in the left subtree of 10. Check every local comparison and the entire path. State a duplicate policy.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

A BST invariant is **global**, not local: **every** node in the left subtree must be `< root`, and **every** node in the right subtree must be `> root`.

- **Validate BST**: pass strict `(low, high)` bounds downward as `long long` (starting at `LLONG_MIN`, `LLONG_MAX`) — or `TreeNode*` pointers — so `INT_MIN` and `INT_MAX` nodes never cause false negatives.
- **LCA in BST (`O(H)`)**: walk down from `root`. While both `p` and `q` are strictly less than `cur`, go left; while both are strictly greater, go right. The **first split node** (including `cur == p` or `cur == q`) is the LCA.

![Invalid BST where node 4 hides in the right subtree of 5 violating ancestor bound low 5, plus BST split point for LCA.](../figures/07-01-bst-bounds.svg "Local parent checks miss node 4 under 6 because 4 is less than 6 yet violates root 5.")

## Common Traps

- Checking only `node->left->val < node->val < node->right->val` accepts illegal trees like `root=5, right=6, right->left=4`.
- Using `int` sentinels `INT_MIN` / `INT_MAX` rejects a valid single-node tree containing `INT_MIN` or `INT_MAX` with `<=` / `>=`.
- Ignoring that skewed BSTs degrade `O(H)` to `O(N)`.

## Knowledge Check

1. On `root = [INT_MAX]`, what happens if you validate with `int lo = INT_MIN, hi = INT_MAX` and `if (val <= lo || val >= hi) return false;`?
2. In LCA of a BST, if `p = 2` and `q = 4` and `cur = 2`, why can you stop immediately and return `2`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
