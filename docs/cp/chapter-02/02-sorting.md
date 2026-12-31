---
sidebar_label: "02 · Sorting"
mdx:
  format: md
---

# Lesson 02 — Put neighbours together

> **Chapter 02** · **Phase 1** · **Estimated time**: 20 min

## 1. The closest two
A shop has `200,000` prices. Priya must report the smallest difference between any two of them. Comparing every pair is `2 * 10^10` steps, which Chapter 01 showed is hopeless. Which pairs can be skipped?

## 2. Why sort?
In a random list, any item might be closest to any other. After sorting, the closest value to an item is right beside it. So only neighbours need checking.

**Sorting** arranges items in order. Many problems that look like "compare everything with everything" become one pass over a sorted list.

## 3. Using std::sort
```cpp
sort(v.begin(), v.end());             // small to large
sort(v.rbegin(), v.rend());           // large to small
reverse(v.begin(), v.end());          // flip the current order
```

`begin()` and `end()` mark the range: from the first item up to, but not including, the position after the last.

The C++ reference guarantees `O(n log n)` comparisons. For `200,000` items that is about `3.6 * 10^6`, which is quick.

Strings sort in **lexicographic order**, the order of a dictionary: compare the first letters, and if equal the next ones. So `"app"` comes before `"apple"`, and `"10"` before `"9"`.

## 4. The closest prices
Prices `40 12 33 15 70`.

```cpp
sort(p.begin(), p.end());
int best = p[1] - p[0];
for (int i = 2; i < n; i++)
    best = min(best, p[i] - p[i - 1]);
```

![Five unsorted prices become sorted, and only the four neighbouring gaps are compared, the smallest being three.](../figures/02-02-sorting.svg "After sorting, the closest pair is always a neighbouring pair")

```text
sorted       12  15  33  40  70
gaps            3   18   7   30
smallest     3
```

Five items give four neighbour gaps. Why is that enough? Take any two items that are not neighbours, such as `12` and `33`. The item between them, `15`, is closer to each end than they are to each other. So a pair with something in between can never be the unique closest pair.

The code assumes `n >= 2`. It also assumes each difference fits in `int`, which holds for prices between `0` and `10^9`, but not for values from `-2 * 10^9` to `2 * 10^9`.

The whole solution costs `O(n log n)` for the sort plus `O(n)` for the pass, so `O(n log n)`.

When you meet a new problem, ask what sorted order would give you. It helps when the question is about closeness, about ranges of values, or about taking the smallest or largest first. It does not help when the answer depends on which items were next to each other in the input, such as the longest rise over consecutive days. Sorting would destroy exactly the information you need there. Decide that before adding the sort line.

## 5. Trade-offs and misconceptions
- **"Sorting keeps track of where items were."** It does not. If the answer needs original positions, sort pairs of `(value, position)`.
- **"Equal items stay in their old order."** `sort` promises nothing about that. `stable_sort` does.
- **"Sort inside the loop to keep things ordered."** `n` sorts cost `O(n^2 log n)`. Sort once, or use a `set` from Lesson 04.
- **Trade-off:** sorting destroys the input order. Keep a copy if you need both.

Another common use: after sorting, equal values are adjacent, so you can count them or drop repeats in one pass.

## 6. Knowledge Check

1. Sorted prices are `5 9 9 20`. What is the smallest gap, and what does it tell you about the list?
2. Sort the strings `"3"`, `"12"`, `"100"` as strings. In what order do they come out, and why?
3. You need the positions, in the input, of the two closest prices. What would you sort?

## 7. Micro-exercise

Read `n` words and print them sorted from Z to A, then print the pair of neighbouring words in sorted order that share the longest starting part. Run it on five words of your own, including one that is a prefix of another. A good answer shows input and both outputs.

## 8. Feedback and correction

Send the run with `READY`. Your instructor will ask for the largest gap between neighbours instead and whether sorting still helps. If you compared all pairs, count the steps for `200,000` words.
