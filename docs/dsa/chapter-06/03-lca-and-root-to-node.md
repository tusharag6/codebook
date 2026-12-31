---
sidebar_label: "03 · LCA and root to node"
mdx:
  format: md
---

# Lesson 03 — Lowest Common Ancestor & Root-to-Node

> **Chapter 06** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

Two employees need their closest shared manager. The first common name near the CEO may be too high. Compare the reporting chains until they separate.

**Micro-exercise · 5 minutes** — Draw branches A–B–D and A–B–E. Repeat when the queried people are B and D. State what happens if a person is missing.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

To find the **LCA** of two nodes `p` and `q` in a general binary tree (assuming both exist in the tree):

- Base case: if `!root || root == p || root == q`, return `root`.
- Recurse on `left` and `right`.
- If **both** return non-null, `p` and `q` lie in opposite subtrees — **current `root` is the LCA**.
- Otherwise return whichever child is non-null (bubbling up the found target or already-discovered LCA).

![Binary tree illustrating LCA postorder bubble-up where left and right calls both return non-null at the split ancestor.](../figures/06-03-tree-lca.svg "The first node receiving non-null from both left and right is the unique LCA.")

## Common Traps

- Comparing `root->val == p->val` when values are not guaranteed unique — compare pointers `root == p` when given node pointers.
- Assuming a search that stops at the first target works when `p` or `q` might **not** exist in the tree: if `q` is missing, this returns `p` instead of `nullptr`. Track `foundP` and `foundQ` booleans when existence is not guaranteed.
- Stopping recursion after finding `p` is actually **correct** when both exist, because if `q` is inside `p`'s subtree then `p` itself is the LCA.

## Knowledge Check

1. If `q` is a descendant of `p`, why does returning `p` immediately on `root == p` still give the correct LCA?
2. What should a search assuming both targets exist return if `p` exists in the tree and `q` does not?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
