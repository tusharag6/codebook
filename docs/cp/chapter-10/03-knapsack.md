---
sidebar_label: "03 · Knapsack"
mdx:
  format: md
---

# Lesson 03 — What goes in the bag?

> **Chapter 10** · **Phase 1** · **Estimated time**: 25 min

## 1. A bag with a weight limit
A courier's bag holds `7` kg. Each parcel has a weight and a fee, and may be taken once. Wes takes parcels by best fee per kilogram and earns less than a friend who chose by hand. There are `2^100` choices for 100 parcels. What can be stored?

## 2. Why does greedy fail?
A high-value item can leave space that nothing fills. The choice of one parcel affects what else fits, the warning sign from Chapter 04.

This is the **knapsack problem**: choose items, each at most once, to maximise value within a capacity.

## 3. State and transition
`best[w]` = the greatest value with total weight at most `w`, using the items processed so far.

For each new item of weight `wt` and value `val`: either leave it, or take it and add `val` to the best for the remaining capacity.

```cpp
vector<long long> best(W + 1, 0);
for (int i = 0; i < n; i++)
    for (int w = W; w >= wt[i]; w--) {
        // the better of: leave item i, or take it
    }
```

The inner loop runs **downwards**. Then `best[w - wt]` still holds the value from before this item. Running upwards would read a value that already includes it, taking the item twice.

Cost `O(n * W)`, memory `O(W)`.

## 4. Three parcels, 7 kg
Parcels (weight, fee): `(3, 40)`, `(4, 50)`, `(5, 65)`.

![A knapsack table over capacities zero to seven updated for three parcels, ending at ninety.](../figures/10-03-knapsack.svg "Go downwards so each item is used once")

```text
capacity        0  1  2  3   4   5   6   7
after (3,40)    0  0  0  40  40  40  40  40
after (4,50)    0  0  0  40  50  50  50  90
after (5,65)    0  0  0  40  50  65  65  90
```

The answer is `90`, from the 3 and 4 kg parcels. By fee per kilogram the order is `3` kg (13.3), `5` kg (13), `4` kg (12.5): greedy takes the first, then nothing else it prefers fits, ending at `40`.

To recover **which** items were taken, keep the table for every item and walk backwards: if the value changed when item `i` was added, it was taken.

Trace the downward update for parcel `(4, 50)`. At capacity `7`, the choice is between leaving it, `40`, and taking it: `best[3] + 50 = 40 + 50 = 90`. `best[3]` has not yet been touched in this round, so it describes only earlier parcels. At capacity `4`, the choice is `40` against `best[0] + 50 = 50`. Capacities below `4` cannot hold the parcel and are not visited, which is why the loop stops at `wt[i]`.

## 5. Trade-offs and misconceptions
- **"`O(n * W)` is polynomial, so always fast."** It grows with the capacity **number**. With `W = 10^9` it is hopeless, and you need another method.
- **"The loop direction is a detail."** Upwards solves a different problem, where each item can be used any number of times.
- **"Initialise with `-1`."** Here `0` is right: taking nothing is allowed.
- **Trade-off:** one row saves memory and loses the record of choices.

If the values are small and the weights huge, swap them: store the smallest weight for each total value.

When the question is whether some exact total can be reached, store `true` or `false` per total and combine with "or".

## 6. Knowledge Check

1. Add a parcel `(2, 30)` to the example. What is the new `best[7]`?
2. With the inner loop upwards and only `(3, 40)`, what is `best[7]`?
3. For `n = 100` and `W = 100,000`, how many steps is this, and does it fit in one second?

## 7. Micro-exercise

Given coin values, each usable once, print every total from 0 to 20 that can be made. Run it with `3, 5, 11`. A good answer lists the totals and shows that the loop goes downwards.

## 8. Feedback and correction

Send the totals with `READY`. Your instructor will allow unlimited coins. If `6` appears with each coin once, check the direction.
