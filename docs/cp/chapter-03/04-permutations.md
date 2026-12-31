---
sidebar_label: "04 · Permutations"
mdx:
  format: md
---

# Lesson 04 — Every order

> **Chapter 03** · **Phase 1** · **Estimated time**: 20 min

## 1. Which route is shortest?
A courier must visit `n <= 8` shops, starting and ending at the depot. Aisha has the distances between all places. Choosing the nearest shop each time gives a long route. Can every order simply be tried?

## 2. Why permutations?
A **permutation** is one ordering of all the items. There are `n!` of them: `n` choices for the first, `n-1` for the second, and so on.

`8! = 40,320` is tiny. `10!` is 3.6 million, still fine. `12!` is 479 million and usually too slow.

## 3. Two ways again
The library way starts from sorted order and steps to the next one:

`next_permutation(begin, end)` changes a sequence into the next larger ordering, and returns `false` when none is left. Sort first, use the current ordering, then call it, and repeat while it succeeds. Writing that loop is up to you.

Starting unsorted would skip the orderings before the start.

The backtracking way chooses, recurses and undoes, with an extra list of what is already used:

```cpp
void go(vector<int>& path, vector<bool>& used, int n) {
    if ((int)path.size() == n) { /* use path */ return; }
    for (int i = 0; i < n; i++) {
        // skip i if it is already used
        // mark it, add it to the path, recurse
        // then undo both
    }
}
```

**Backtracking** is this: build a candidate step by step and step back when done with a choice.

## 4. Three shops
Depot `D`, shops `A B C`. Distances: `DA 2, DB 9, DC 4, AB 3, AC 8, BC 1`.

![Six visiting orders of three shops with their route lengths, two of which are the shortest at ten.](../figures/03-04-permutations.svg "n items have n factorial orders, small enough only for small n")

```text
order     D -> ... -> D            length
A B C     2 + 3 + 1 + 4            10
A C B     2 + 8 + 1 + 9            20
B A C     9 + 3 + 8 + 4            24
B C A     9 + 1 + 8 + 2            20
C A B     4 + 8 + 3 + 9            24
C B A     4 + 1 + 3 + 2            10
```

The best length is `10`, reached twice, since one route is the other reversed.

Each route costs `n + 1` additions, so the total is about `n * n!`.

Check the two answers against each other. The route `A B C` and the route `C B A` use the same roads in opposite directions, so they must have the same length, and they do: `10`. When distances are equal in both directions you could skip half the orders. With `n = 8` that saves 20,000 cheap routes, which is not worth a condition that might be wrong. Optimise only when the count says the simple loop is too slow.

## 5. Trade-offs and misconceptions
- **"Nearest shop first is good enough."** It gives a route, not always the shortest. When the answer must be exact, search.
- **"Repeated letters are handled automatically."** `next_permutation` skips duplicates when you start sorted. The `used` list version does not: it treats equal letters as different.
- **"Backtracking is only for permutations."** It also places queens on a board or fills a puzzle, rejecting a partial placement as soon as it breaks a rule.
- **Trade-off:** `next_permutation` is short. Backtracking is longer but lets you cut off bad partial routes early.

To remove duplicates with your own version, skip a letter if the same letter was already tried at this position.

## 6. Knowledge Check

1. How many orders must be checked for 6 shops?
2. The loop starts with `order = {2, 0, 1}` without sorting. Which orders are visited?
3. In the backtracking code, what goes wrong if `used[i] = false` is left out?

## 7. Micro-exercise

Count the orderings of `1..n` in which no number is at its own position, for `n = 1` to `6`, using either method. A good answer lists the six counts and names the smallest `n` with a non-zero count.

## 8. Feedback and correction

Send the counts with `READY`. Your instructor will add a rule that two items must not be neighbours, and ask where to check it. If your counts for `n = 1` is not `0`, test the position rule.
