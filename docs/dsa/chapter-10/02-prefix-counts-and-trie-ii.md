---
sidebar_label: "02 · Prefix counts and trie ii"
mdx:
  format: md
---

# Lesson 02 — Prefix Counts, Trie II & Complete String

> **Chapter 10** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

An address book allows duplicate names. Removing one copy should preserve other copies and longer names. Passing through a node and ending there are different events.

**Micro-exercise · 5 minutes** — Insert on, on, one. Erase on once. Record both counts at o and n and define what happens for an absent name.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

When a problem asks **how many words** match/start with a prefix, supports **duplicate insertions and deletion**, or asks for **shortest unique prefixes**, replace `bool isEnd` with two counters:

- `cntEnd`: number of inserted words ending at this exact node.
- `cntPref`: number of inserted words passing through this node.
- **Erase invariant**: First verify `count_words_equal_to(word) > 0`; then walk the path decrementing `cntPref` at each child and `cntEnd` at the last node.
- **Distinct substrings trick**: Insert every suffix `s[i..n-1]` into a fresh Trie; **every newly created node** is one unique non-empty substring (`answer = nodes.size()` including root for `""`).

![Trie II nodes showing cntPref and cntEnd counters after inserting apple twice and app once.](../figures/10-02-trie-counts.svg "Erasing a missing word would corrupt cntPref if you do not check existence first.")

## Common Traps

- Calling `erase("missing")` without checking membership drives `cntPref` negative.
- Forgetting to include the empty string `""` when a problem defines total distinct substrings as `nodes.size()` vs `nodes.size() - 1` (always read the statement!).
- For Complete String, forgetting lexicographical tie-breaking when two valid words share the same max length.

## Knowledge Check

1. On `"aaa"`, insert all suffixes (`"aaa"`, `"aa"`, `"a"`). How many total Trie nodes exist including root?
2. For `Shortest Unique Prefix`, what value of `cntPref` tells you the prefix is unique?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
