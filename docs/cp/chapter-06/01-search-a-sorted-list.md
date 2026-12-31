---
sidebar_label: "01 · Search a sorted list"
mdx:
  format: md
---

# Lesson 01 — Halve what is left

> **Chapter 06** · **Phase 1** · **Estimated time**: 20 min

## 1. Guess my number
Ana thinks of a number from 1 to 1,000,000 and answers only "higher", "lower" or "yes". Guessing `1, 2, 3, ...` can take a million turns. Ben finishes in 20. How?

## 2. Why halve?
Each guess in the middle of the remaining range throws away half of it, whichever answer comes back. `1,000,000` halved 20 times is below `1`.

**Binary search** is that method on a sorted list: `O(log n)` steps instead of `O(n)`.

## 3. The loop
The **invariant** to keep: if the target is present, it lies between `lo` and `hi`.

```cpp
int lo = 0, hi = n - 1;
while (lo <= hi) {
    int mid = lo + (hi - lo) / 2;
    if (a[mid] == target) { found = mid; break; }
    if (a[mid] < target) lo = mid + 1;
    else hi = mid - 1;
}
```

`mid + 1` and `mid - 1` remove `mid` itself, so the range shrinks every round and the loop ends. When `lo > hi` the range is empty: the target is not there.

`lo + (hi - lo) / 2` gives the same middle as `(lo + hi) / 2` but cannot overflow when both are large.

## 4. A search and a miss
Sorted list `3 8 12 17 21 30 44`, positions 0 to 6.

![Binary search for thirty in seven sorted numbers checks seventeen, then thirty.](../figures/06-01-search-a-sorted-list.svg "Every guess removes half of what was left")

```text
find 30    lo 0 hi 6  mid 3 -> 17 < 30, lo = 4
           lo 4 hi 6  mid 5 -> 30, found
find 13    lo 0 hi 6  mid 3 -> 17 > 13, hi = 2
           lo 0 hi 2  mid 1 -> 8 < 13,  lo = 2
           lo 2 hi 2  mid 2 -> 12 < 13, lo = 3
           lo 3 > hi 2, not found
```

At the end of a miss, `lo` is where the target would be inserted: position 3, between `12` and `17`. That is often the more useful answer.

For `200,000` items each search takes at most 18 rounds. With `200,000` searches that is `3.6 * 10^6` steps, plus `O(n log n)` to sort once.

Why is it safe to discard half? Because the list is sorted, `a[mid] < target` means every item at `mid` or to its left is also smaller than the target. None of them can be it. One comparison therefore rules out all of them, without looking. That is the whole reason for the speed, and it is also why an unsorted list gives wrong answers silently: the items you discard unseen may include the one you wanted.

## 5. Trade-offs and misconceptions
- **"It works on any list."** Only a sorted one. On an unsorted list it can miss a value that is there, with no error.
- **"Sort, then search, even for one question."** For a single question a plain loop costs `O(n)` and sorting costs more.
- **"`lo = mid` is fine."** With `lo = 2, hi = 3`, `mid` is `2` and nothing changes: an endless loop.
- **Trade-off:** a `set` answers the same question and allows inserting new values. A sorted vector is smaller and faster when the data does not change.

Test four cases: target at the first position, at the last, absent in the middle, and larger than everything. An empty list must not read `a[0]`: here `hi = -1` and the loop does not run.

## 6. Knowledge Check

1. Trace the search for `3` in the list above. How many rounds?
2. What is the largest number of rounds for a list of `1,000` items?
3. After searching for `50`, what are `lo` and `hi`, and what does `lo` mean?

## 7. Micro-exercise

Write the loop so that it counts its rounds, and run it on sizes `10, 1000, 100000` searching for a value larger than all. A good answer lists the counts and compares them with the number of halvings.

## 8. Feedback and correction

Send the counts with `READY`. Your instructor will give you a list with equal values and ask which one your loop finds. If your program hangs, print `lo` and `hi` each round.
