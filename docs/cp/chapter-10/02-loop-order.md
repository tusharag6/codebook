---
sidebar_label: "02 · Loop order"
mdx:
  format: md
---

# Lesson 02 — Order or no order?

> **Chapter 10** · **Phase 1** · **Estimated time**: 25 min

## 1. Nine or three?
Vera has coins `2` and `3` and counts ways to pay `8`. One program prints `4`, another `2`, with the loops swapped. Both look reasonable. Which counts what?

## 2. Why does order matter?
`2+3+3` and `3+2+3` are the same coins in a different order. A problem may count them as different **sequences**, or as one **set of coins**. The loop order decides which you get.

## 3. The two loops
Amount outside, coin inside: every coin can be the **last** one, so orders are counted separately.

```cpp
ways[0] = 1;
for (int s = 1; s <= x; s++)
    for (int c : coins)
        if (s >= c) ways[s] = (ways[s] + ways[s - c]) % M;
```

Coin outside, amount inside: coin `c` is added only after all earlier coins, so each combination is built in one fixed order and counted once.

```cpp
ways[0] = 1;
// same update line as above, with the coin loop outside.
// Which value should the inner loop over s start from?
```

Both cost `O(x * number of coins)`. The `% M` is the modulus from Chapter 07.

## 4. Paying 8 with 2 and 3
![Two tables for paying eight with coins two and three, one counting four sequences and one counting two combinations.](../figures/10-02-loop-order.svg "Which loop is outside decides whether order counts")

```text
amount          0  1  2  3  4  5  6  7  8
sequences       1  0  1  1  1  2  2  3  4
after coin 2    1  0  1  0  1  0  1  0  1
after coin 3    1  0  1  1  1  1  2  1  2
```

Sequences of `8`: `2222`, `233`, `323`, `332`: four. Combinations: `2222` and `2 3 3`: two.

In the combination table, after processing coin `2` alone, `ways[s]` counts payments using only twos. Adding coin `3` adds those that use at least one three, on top. That is the meaning of the state: "ways using the coins seen so far".

Watch one entry being built in the combination version. When coin `3` is processed, `ways[6]` is `1`, from `222`. The update adds `ways[3]`, which by then already includes coin `3` and equals `1`, standing for the single coin `3`. So `ways[6]` becomes `2`: the payments `222` and `33`. Because the inner loop runs upward, `ways[s - c]` has already been updated for this coin, which is exactly what allows one coin to be used more than once.

A good habit is to test both loops on the smallest case where they differ, coins 2 and 3 with amount 5: the sequence version gives 2 and the combination version 1.

## 5. Trade-offs and misconceptions
- **"Swapping the loops is only a style choice."** It changes the question answered.
- **"Sort the coins first."** Neither version needs it.
- **"Use `int`."** Counts grow fast. Reduce by the modulus at each addition.
- **Trade-off:** one row is enough here because each entry depends only on smaller amounts of the same row. Writing a two-row or two-dimensional table first is a safer way to find the transition.

To decide which you need, write out the sample by hand and see whether reordered answers are listed twice.

The same pattern appears with dice: the number of ways to reach a total by throwing values 1 to 6, where order counts, uses the first form.

## 6. Knowledge Check

1. For coins `1, 2` and amount `4`, list the sequences and the combinations.
2. In the coin-outer version, why does the inner loop start at `c`?
3. A staircase with steps 1 and 2: which of the two forms is Lesson 01's?

## 7. Micro-exercise

Extend both tables of this Lesson to amount 10 by hand, then check with the programs. A good answer shows both rows and names one payment counted three times in the sequence version.

## 8. Feedback and correction

Send the rows with `READY`. Your instructor will add a coin of 4. If your combination row changed order when you changed coin order, check the intermediate rows only.
