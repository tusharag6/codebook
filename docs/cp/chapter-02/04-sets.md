---
sidebar_label: "04 · Sets"
mdx:
  format: md
---

# Lesson 04 — Have I seen this?

> **Chapter 02** · **Phase 1** · **Estimated time**: 20 min

## 1. A repeated ticket
A gate scans ticket numbers up to `10^9`. It must reject any number scanned before. Kai keeps a vector and searches it for each scan. With `200,000` scans the program is too slow. What structure answers "seen before?" quickly?

## 2. Why a set?
Searching a vector looks at every item, so `n` searches cost `O(n^2)`. An array indexed by ticket number would need `10^9` entries.

A **set** holds distinct values and answers membership quickly. A value is either in it or not. Adding it twice changes nothing.

## 3. The operations
```cpp
set<int> seen;
seen.insert(42);
seen.insert(42);                 // ignored
cout << seen.size();             // 1
if (seen.count(42)) { }          // 1 if present, else 0
seen.erase(42);
```

`set` keeps its values sorted. Insert, search and erase each cost `O(log n)`.

`unordered_set` stores values by a **hash**, a number computed from the value that picks a storage slot. Each operation is `O(1)` on average, but `O(n)` in the worst case, and it has no order.

`insert` also tells you whether the value was new: `seen.insert(x).second` is `true` the first time.

Because a `set` is sorted, the smallest is `*seen.begin()` and the largest is `*seen.rbegin()`. The `*` reads the value at that place. Both need a non-empty set.

## 4. Scanning tickets
Scans: `507 90 507 13 90`.

```cpp
set<int> seen;
while (n--) {
    int id;
    cin >> id;
    if (seen.insert(id).second) cout << "ok\n";
    else cout << "again\n";
}
```

![Five ticket scans enter a set, and the two repeated numbers are rejected while the set stays sorted with three values.](../figures/02-04-sets.svg "A set holds each value once and keeps them sorted")

```text
scan   set after            output
507    {507}                ok
90     {90, 507}            ok
507    {90, 507}            again
13     {13, 90, 507}        ok
90     {13, 90, 507}        again
```

`200,000` scans cost about `200,000 * 18 = 3.6 * 10^6` steps.

A set answers one question, presence. It does not remember how many times a value arrived. For that you need Lesson 05.

Notice what the program does not store. It never records where or when a number was first scanned. If the statement asked for the position of the earlier scan, a set would not be enough, and you would need to keep a value next to each number. That is the job of the next Lesson. Choose the structure from the question you must answer, not from the input shape.

## 5. Trade-offs and misconceptions
- **"A set keeps insertion order."** It keeps sorted order. For arrival order, keep a vector as well.
- **"`unordered_set` is always faster."** Inputs built to collide can push it toward `O(n)` per operation. When unsure, use `set`.
- **"I can change a value inside a set."** Values are read-only. Erase the old one and insert the new one.
- **Trade-off:** if all you need is the number of distinct values once, sorting a vector and counting changes is often faster than building a set.

A `multiset` keeps repeated values. Its `erase(value)` removes **every** copy; `erase(s.find(value))` removes one, and needs the value to exist.

## 6. Knowledge Check

1. After inserting `5, 2, 5, 9, 2` into a `set`, what is its size and in what order does a loop over it print?
2. A program checks `count` in a vector of `n` items for each of `n` queries. What is the Big-O, and what is it with a `set`?
3. Why can you not use `seen[x] = true` with an array when `x` is up to `10^9`?

## 7. Micro-exercise

Read a sentence of lowercase words ending with `end`. Print the first word that repeats, or `none`. Run it on a sentence with two different repeats and check which is reported. A good answer explains why the first repeat is not always the first word that has a copy.

## 8. Feedback and correction

Send the code and runs with `READY`. Your instructor will ask for the last new word instead. If you searched a vector, count steps for `200,000` words.
