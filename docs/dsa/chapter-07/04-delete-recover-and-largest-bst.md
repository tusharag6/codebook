---
sidebar_label: "04 · Delete recover and largest BST"
mdx:
  format: md
---

# Lesson 04 — Delete, Recover & Largest BST

> **Chapter 07** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

Deleting a price, repairing two exchanged labels and finding the largest ordered region each use the same ordering rule with different damage. Practise deletion before repair.

**Micro-exercise · 5 minutes** — Delete a root with two children from a five-key example. List the keys that must remain and check ordering along every path.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

For **Largest BST in a Binary Tree**, a top-down validator is `O(N^2)`. Flip to **bottom-up postorder** returning a 4-field summary struct per subtree:

- `{is_bst, min_val, max_val, size}` (or use sentinel `min_val = LLONG_MAX, max_val = LLONG_MIN` for null nodes so leaves always pass!).
- Current node forms a valid BST iff **`left.is_bst && right.is_bst && left.max_val < node->val && node->val < right.min_val`**.
- **Delete Node** (3 cases): leaf → `nullptr`; 1 child → splice child; 2 children → replace value with inorder successor (leftmost of right subtree) and delete successor.

![Bottom-up postorder tuple showing null sentinel, valid subtree merge condition, and invalid subtree blocking its parent.](../figures/07-04-largest-bst.svg "Null returns min=+inf and max=-inf so any leaf satisfies -inf < leaf < +inf cleanly.")

## Common Traps

- Reversing the null sentinels (`{true, LLONG_MIN, LLONG_MAX, 0}`) breaks every leaf check because `LLONG_MAX < leaf->val` is false.
- Returning `std::max(L.size, R.size)` without updating `best` is fine **only** if callers read `size` as "largest BST inside subtree" rather than "size of this valid BST". Keeping `int& best` separates the two roles cleanly.
- In **Recover BST**, swapping **adjacent** nodes in inorder produces only **one** inversion (`prev > cur`), not two!

## Knowledge Check

1. For a leaf node with value `7`, trace `std::min(L.mn, 7)` and `std::max(R.mx, 7)` when null returns `{true, LLONG_MAX, LLONG_MIN, 0}`.
2. If node `n` fails the BST condition, why can **no** ancestor of `n` ever be a valid BST?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
