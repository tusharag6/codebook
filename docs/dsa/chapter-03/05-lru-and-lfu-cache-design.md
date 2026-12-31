---
sidebar_label: "05 · LRU and LFU cache design"
mdx:
  format: md
---

# Lesson 05 — LRU & LFU Cache Design

> **Chapter 03** · **Phase 1** · **Estimated time**: 5–10 min for recall · 20–30 min for a first pass

## First attempt

A cache has two seats. Yesterday’s most popular file might also be the least recently used. A policy defines what counts as an access and how ties are resolved.

**Micro-exercise · 5 minutes** — Trace A,A,B,C in two seats under recency and frequency rules. Then add a tie and state a deterministic policy.

Before reading on, predict one boundary case. Try the Knowledge Check from memory if the idea is familiar.

## Revision · what must stay true

An **LRU (Least Recently Used) Cache** needs `O(1)` lookup **and** `O(1)` reordering/eviction. Neither a hashmap nor a linked list can do both alone:

- `unordered_map<int, Node*>` gives `O(1)` average key → node lookup.
- A **doubly linked list with permanent `head` and `tail` sentinels** gives `O(1)` unlink and insert-at-front with zero null checks.
- **Invariant**: most-recently-used sits right after `head`; least-recently-used sits right before `tail`.
- **LFU Cache extension**: keep `freq -> DLL` buckets plus `minFreq`. When moving a node from frequency `f` to `f + 1`, increment `minFreq` **only** when bucket `f` was `minFreq` and just became empty.

![LRU cache pairing unordered_map keys to doubly linked list nodes between MRU head sentinel and LRU tail sentinel.](../figures/03-05-lru-cache.svg "Sentinels eliminate every empty-list and single-node edge case during unlink and pushFront.")

## Common Traps

- Calling `put(existingKey, newVal)` without **updating the value and promoting the node** (or worse, treating it as a new insert and triggering a bogus eviction).
- Erasing from the map in the wrong order: read `victim->key` and `map.erase(victim->key)` **before** `delete victim` (use-after-free caught by ASan).
- Forgetting a destructor `~LRUCache()` to `delete` all remaining nodes and sentinels leaks memory under LeakSanitizer.
- In `LRUCache`, evicting when `capacity == 0` without guarding `if (cap == 0) return;`.

## Knowledge Check

1. On `LRUCache(2)`: `put(1,1)`, `put(2,2)`, `get(1)`, `put(3,3)`. Which key is evicted and why?
2. Why does a singly linked list fail to give `O(1)` LRU updates?

## Feedback and correction

Send your first attempt and Knowledge Check with `READY`. Include the first step you could not justify. Your instructor will check that step and ask you to change one input before moving on. If the idea holds but the C++ stalls, request a small syntax drill.
