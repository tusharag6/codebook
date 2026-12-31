---
sidebar_label: "04 · Two pointers"
mdx:
  format: md
---

# Lesson 04 — Walk from both ends

> **Chapter 05** · **Phase 1** · **Estimated time**: 20 min

## 1. Pairs under a budget
`200,000` item prices, a budget `T`. Manav must count pairs of items that cost at most `T` together. All pairs is `2 * 10^10`. Sorting helps, but how?

## 2. Why two pointers?
In a sorted list, if the cheapest and the most expensive item fit together, then the cheapest fits with **every** item between them. One comparison settles many pairs at once.

**Two pointers** means two positions that only move in one direction each. Together they move at most `n` times.

## 3. The loop
```cpp
sort(a.begin(), a.end());
long long pairs = 0;
int i = 0, j = n - 1;
while (i < j) {
    if (a[i] + a[j] <= T) {
        pairs += j - i;     // a[i] with any of i+1..j
        i++;
    } else {
        j--;                // a[j] fits with nobody
    }
}
```

Both branches discard one item for good, and both are justified. If `a[i] + a[j]` is too big, then `a[j]` is too big even with the cheapest remaining item. If it fits, all pairs `(i, k)` with `k <= j` fit.

The cost is `O(n log n)` for the sort and `O(n)` for the walk. `pairs` can reach `2 * 10^10`, so it is a `long long`.

## 4. The walk
Sorted prices `1 3 4 6 8`, `T = 9`.

![Two pointers on five sorted prices move inward, adding four pairs and then two.](../figures/05-04-two-pointers.svg "Each comparison removes one item for good")

```text
i  j   sum        action
0  4   1+8 = 9    fits: +4 pairs, i++
1  4   3+8 = 11   too big: j--
1  3   3+6 = 9    fits: +2 pairs, i++
2  3   4+6 = 10   too big: j--
2  2   stop
total 6
```

Check by hand: `1` pairs with `3 4 6 8`, and `3` pairs with `4 6`. That is six.

The same two ends answer "is there a pair with sum exactly `T`": move `i` up when the sum is small, `j` down when it is large. To report original positions, sort pairs of `(value, index)`.

A second shape of two pointers starts both at the left of **two different** lists. For two sorted lists, compare the front items, handle the smaller one, and advance its pointer. Each pointer only moves forward, so the cost is the sum of the two lengths. This is how you find common values, count how many items of one list are below each item of the other, or join two sorted logs by time. The same discarding argument applies.

## 5. Trade-offs and misconceptions
- **"It works without sorting."** The discarding argument depends on order.
- **"Each pointer loop is `O(n)`, so together `O(n^2)`."** The pointers never go back. Total moves are at most `n`.
- **"`i <= j` is the same as `i < j`."** With `<=` an item pairs with itself.
- **Trade-off:** a `set` or `map` also finds exact pairs without sorting, in `O(n log n)`, and keeps original order. Two pointers uses no extra memory and also counts ranges.

It applies only when moving a pointer changes the sum in a predictable direction. That is what sorting gives.

## 6. Knowledge Check

1. For prices `2 5 7` and `T = 9`, trace the loop and give the total.
2. Why may `a[j]` be discarded when `a[i] + a[j] > T`?
3. How would you count pairs with sum greater than `T`, using the count you already have?

## 7. Micro-exercise

Merge two sorted lists into one sorted list using one pointer in each, without calling `sort`. Test with one empty list. A good answer states the number of comparisons for lengths 4 and 3 at most.

## 8. Feedback and correction

Send code and tests with `READY`. Your instructor will ask for the values common to both lists. If your loop reads past one list, check the condition with the empty case.
