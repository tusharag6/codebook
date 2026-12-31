---
sidebar_label: "03 · Trie with backtracking grid"
mdx:
  format: md
---

# Lesson 03 — Trie + Grid Backtracking (Word Search II)

> **Chapter 10** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A letter board hides many words sharing a beginning. Exploring the same starting path once per word repeats work. A dead prefix lets you abandon that branch.

**Micro-exercise · 5 minutes** — Trace words at, ate and axe on rows AT and XE. Use orthogonal steps without cell reuse. Mark a failed prefix.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

Running Word Search separately for `W` dictionary words repeats the same DFS over the board `W` times. Insert all words into **one Trie**, then DFS the grid **once** — moving into a neighbor only when `nodes[cur].next[ch] != -1`.

- **Pruning invariant**: Dead branches (no dictionary word starts with the current path) are cut in `O(1)`.
- **Deduplication**: Store `wordIdx` (or `word`) at terminal nodes and clear it after recording the match so each word is emitted once.
- Even better: track a remaining-word counter or prune empty leaf subtrees after finding words so big boards stay fast.

![Grid DFS stepping only along edges present in the Trie to match eat and prune dead paths.](../figures/10-03-trie-grid-dfs.svg "Check the Trie edge BEFORE recursing so dead board prefixes stop immediately.")

## Common Traps

- Returning immediately when hitting a terminal node — you would miss longer words like `"oath"` and `"oaths"` sharing the same prefix!
- Forgetting to restore `board[r][c] = saved` after backtracking.
- Emitting duplicates when two different grid paths spell the same word.

## Knowledge Check

1. Why must you **not** `return;` right after pushing a matched word during DFS?
2. How does storing `wordIdx` at terminal nodes save memory compared to storing a full `std::string`?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
