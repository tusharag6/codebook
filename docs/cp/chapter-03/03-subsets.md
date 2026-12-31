---
sidebar_label: "03 · Subsets"
mdx:
  format: md
---

# Lesson 03 — Take it or leave it

> **Chapter 03** · **Phase 1** · **Estimated time**: 20 min

## 1. Which coins make 11?
Ravi has `n <= 20` coins and wants to know whether some of them add up to exactly `11`. Each coin is used at most once. Pairs are not enough, since three or five coins may be needed. How do you list every group?

## 2. Why subsets?
A **subset** is any selection of the items, including none or all. For each item there are two options, in or out. So `n` items have `2^n` subsets.

For `n = 20` that is about `10^6`, easily checked. For `n = 40` it is about `10^12`, too many.

## 3. Two ways to list them
**Recursion**: decide item `i`, then the rest.

```cpp
bool reach(const vector<int>& c, int i, int sum, int target) {
    if (i == (int)c.size()) return sum == target;
    return reach(c, i + 1, sum + c[i], target)   // take
        || reach(c, i + 1, sum, target);         // skip
}
```

`||` means "or": if the first call returns `true`, the second is not made.

**Bits**: each number from `0` to `2^n - 1` written in binary marks one subset. Bit `i` equal to `1` means item `i` is in.

```cpp
for (int mask = 0; mask < (1 << n); mask++) {
    for (int i = 0; i < n; i++)
        if (mask & (1 << i)) { /* item i is taken */ }
}
```

`1 << n` is `2^n`, and `mask & (1 << i)` is non-zero when bit `i` of `mask` is set.

## 4. Three coins
Coins `5, 3, 8`, in positions `0, 1, 2`.

![Eight masks for three coins, each listing which coins are taken, with mask six summing to eleven.](../figures/03-03-subsets.svg "One bit per item, so every number is one subset")

```text
mask  binary  taken      sum
0     000     none       0
1     001     5          5
2     010     3          3
3     011     5 3        8
4     100     8          8
5     101     5 8        13
6     110     3 8        11
7     111     5 3 8      16
```

For target `11`, mask `6` succeeds. Note that binary is read from the right: the last digit is position `0`.

The bit version costs `n * 2^n` steps, because it checks each bit of each mask. The recursive version costs about `2^n`.

Choose between the two versions by what you need. The bit loop is convenient when you want to visit every subset and do something with each, such as computing a difference between two groups. The recursion is convenient when you can stop early, for example as soon as one matching subset is found, or when each choice changes a running total that the next call can use. Both visit the same `2^n` selections.

## 5. Trade-offs and misconceptions
- **"Take the largest coins first."** That guess fails: with coins `6 5 5` and target `10`, taking `6` leads nowhere. Trying every subset cannot miss.
- **"`1 << 40` works."** `1` is an `int`. Write `1LL << 40`, although a loop that long is too slow anyway.
- **"The empty subset does not count."** It has sum `0`. Check whether the statement allows it.
- **Trade-off:** recursion can prune a branch when the sum is already too large, if all values are positive. The bit loop is shorter and cannot prune.

With negative values, a sum that is too large can come back down, so that pruning would be wrong.

## 6. Knowledge Check

1. For coins `2, 7, 4`, which mask gives sum `6`, and what is it in binary?
2. How many subsets do 10 items have, and how many of them contain item 0?
3. Why is pruning on `sum > target` wrong for coins `9, -4` with target `5`?

## 7. Micro-exercise

Write a program that prints every subset of `n <= 4` letters as a line, using the bit method. Then count how many have an even number of letters for `n = 1` to `4`. A good answer lists the four counts and states the rule you notice.

## 8. Feedback and correction

Send the output with `READY`. Your instructor will ask for subsets of exactly `k` items. If your printed letters are in reverse, check which bit you treat as position 0.
