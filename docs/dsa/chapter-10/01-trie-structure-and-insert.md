---
sidebar_label: "01 · Trie structure and insert"
mdx:
  format: md
---

# Lesson 01 — Trie Structure & Arena Nodes

> **Chapter 10** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A dictionary answers whether a word exists and whether any word starts a given way. Sharing a path for related spellings saves repetition, but passing a letter does not mean a word ends there.

**Micro-exercise · 5 minutes** — Draw art, artist and arc. Mark exact word endings and test ar, art and arts.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

When many queries ask for **prefix existence**, autocomplete, or shared-prefix pruning across strings of length `L`, a hash set fails because it hashes whole strings. A **Trie (prefix tree)** processes one character per edge in **`O(L)`** time regardless of dictionary size.

- **Node invariant**: Root (`index 0`) represents `""`. Every edge `'a'..'z'` leads to the node representing `prefix + ch`. A boolean `isEnd` distinguishes a complete word (`"app"`) from a mere prefix (`"ap"`).
- **Arena storage**: Storing `std::vector<Node> nodes` (using `int` indices with `-1` as null) beats raw `new`/`delete` — zero leaks under ASan and better cache locality.

![Trie tree inserting app and apple showing shared prefix nodes and isEnd flags.](../figures/10-01-trie-structure.svg "Shared prefixes reuse the exact same path; only the end flag distinguishes app from apple.")

## Common Traps

- Calling `nodes.emplace_back()` while holding a reference `Node& r = nodes[cur];` — reallocation invalidates `r`! Always index by integer `nodes[cur]`.
- Returning `true` from `search("app")` when only `"apple"` was inserted (forgetting to check `nodes[cur].isEnd`).
- Memory blowup when alphabet is large (Unicode/arbitrary bytes) — swap `array<int, 26>` for a hash map only then.

## Knowledge Check

1. After inserting `"app"` and `"apple"`, what do `search("ap")`, `starts_with("ap")`, and `search("app")` return?
2. Why does storing `Node* ptr = &nodes[cur]` break when `nodes.emplace_back()` runs?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
