---
sidebar_label: "05 · Maps"
mdx:
  format: md
---

# Lesson 05 — How many times?

> **Chapter 02** · **Phase 1** · **Estimated time**: 20 min

## 1. The most ordered dish
A canteen logs one dish name per sale. Meena must print the most sold dish. There are names, not numbers, so there is no array position for "dosa". How do you count by name?

## 2. Why a map?
An array is indexed by `0, 1, 2, ...`. A **map** is indexed by any value that can be ordered: a word, a large number, a pair. Each **key** has one **value** attached to it.

Counting is its most common use: the key is the item and the value is how often it appeared.

## 3. The operations
```cpp
map<string, int> sold;
sold["dosa"]++;                  // missing keys start at 0
sold["idli"] += 3;
if (sold.count("vada")) { }      // checks without creating
for (auto& [dish, times] : sold)
    cout << dish << ' ' << times << '\n';
```

A loop visits keys in sorted order. `[dish, times]` names the key and value of each entry.

Each operation costs `O(log n)` for `map`, where `n` is the number of keys. `unordered_map` is `O(1)` on average, with the same worst case warning as `unordered_set`.

One trap: **reading** `sold["vada"]` creates the key with value `0`. Use `count` or `find` when you only want to look.

## 4. Finding the best seller
Sales: `dosa idli dosa vada idli dosa`.

![Six sales are counted into a map, giving dosa three, idli two and vada one.](../figures/02-05-maps.svg "The key is the item and the value is its count")

```text
sale    dosa  idli  vada
dosa    1
idli    1     1
dosa    2     1
vada    2     1     1
idli    2     2     1
dosa    3     2     1
```

```cpp
string best;
int most = 0;
for (auto& [dish, times] : sold)
    if (times > most) { most = times; best = dish; }
```

The answer is `dosa` with `3`. Because keys are visited in order and the test is `>`, a tie keeps the alphabetically first dish. If the statement asks for a different tie rule, this is the line to change.

The cost is `O(n log k)` for `n` sales and `k` different dishes.

Compare this with the set of Lesson 04. A set can say that `vada` was sold, and a map can also say how many times. If you only ever write `1` as the value and never read it, you wanted a set. If you find yourself keeping two sets to separate "seen once" from "seen twice", you wanted a map. Both structures store each key only once, however many times it arrives.

## 5. Trade-offs and misconceptions
- **"A map is just a bigger array."** An array access is one step. A map access is about `log n` steps and uses more memory. When keys are small integers such as letters, use an array: `int count[26] = {}`.
- **"Keys keep the order I added them."** They are sorted.
- **"Looking up a missing key is free."** With `[]` it adds an entry. A loop of such lookups can grow the map a lot.
- **Trade-off:** sorting all names and counting runs gives the same counts with no map, and is a good alternative when you read everything first.

A map can hold other containers: `map<string, vector<int>>` collects a list of values under each name. That is how you group items.

## 6. Knowledge Check

1. After `map<int,int> m; m[5]++; if (m[9] == 0) {}`, what is `m.size()`?
2. With sales `tea coffee tea coffee`, what does the best-seller code print, and why?
3. You must count letters `a` to `z` in a string of `10^6` characters. Map or array? Give the step counts.

## 7. Micro-exercise

Read `n` pairs of name and score, then print each name with its total score, highest total first, ties by name. Use a map to total and a vector of pairs to sort. A good answer shows input with one name appearing three times.

## 8. Feedback and correction

Send the run with `READY`. Your instructor will ask for the average instead of the total and what else you must store. If your output is in name order, you skipped the second sort.
