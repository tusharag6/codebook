---
sidebar_label: "05 · Construct and serialize"
mdx:
  format: md
---

# Lesson 05 — Construct & Serialize Binary Trees

> **Chapter 06** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A backup stores node labels in visit order. A parent with only a left child can produce the same labels as one with only a right child. The missing information is shape.

**Micro-exercise · 5 minutes** — Draw both two-node trees. Invent a format that distinguishes them and show how the reader knows when to stop.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Two rules let you convert trees to arrays/strings and back unambiguously:

- **Preorder + Inorder construction**: `preorder[preIdx++]` is always the **root** of the current subtree. Look up its position `mid` in an `inorder` hashmap in `O(1)`, then build **`[inL, mid - 1]` (left)** **before** **`[mid + 1, inR]` (right)** so `preIdx` advances in sync.
- **Serialize / Deserialize**: a single traversal **with explicit null markers (`"#"`)** uniquely identifies any binary tree. Preorder read/write with a shared cursor mirrors the tree recursion identically.

![Preorder root cursor splitting the inorder slice into left and right subtrees, plus preorder stream with hash null sentinels.](../figures/06-05-construct-serialize.svg "Without null markers one traversal is ambiguous; with hash markers one traversal is lossless.")

## Common Traps

- Passing `preIdx` by value instead of by reference (`int&`) reuses the same root forever.
- In **Inorder + Postorder**, reading `postIdx` from the **end** backward means you must build the **right subtree first**, then left.
- Serializing negative or multi-digit integers without a delimiter (`","` or `" "`) merges values like `-12` and `3`.

## Knowledge Check

1. Why does building from **Preorder + Inorder** require distinct node values?
2. If you switch from Preorder to Postorder (scanning `postIdx` backward from `n - 1`), which child subtree must be constructed first?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
