---
sidebar_label: "03 · Parity and invariants"
mdx:
  format: md
---

# Lesson 03 — What never changes

> **Chapter 04** · **Phase 1** · **Estimated time**: 20 min

## 1. A million moves?
A game starts with numbers on a board. A move takes two of them, erases both, and writes their difference. Ira is asked whether the final single number can be `0`, starting from `1, 2, 3, 4, 5`. Trying all move sequences is slow. Is there a shortcut?

## 2. Why look for what stays fixed?
An **invariant** is a property that no allowed move can change. If the start has it and the goal does not, the goal is unreachable, however many moves you try.

The most common one is **parity**: whether a number is even or odd.

## 3. Finding the invariant
Here, look at the **sum**. Replacing `a` and `b` by `a - b` (larger minus smaller) changes the sum from `... + a + b` to `... + a - b`. The change is `2b`, an even number.

So the parity of the sum never changes. The final number is the whole sum of the board, so it has the same parity as the starting sum.

```cpp
long long sum = 0;
for (int x : a) sum += x;
cout << (sum % 2 == 0 ? "possible parity" : "never zero") << '\n';
```

For negative numbers `sum % 2` can be `-1`, so compare with `== 0`, not `== 1`.

An invariant proves what is **impossible**. To claim something is possible you must also show how to do it.

## 4. The board, move by move
![A sequence of boards under the difference move, each with an odd sum, ending at one.](../figures/04-03-parity-and-invariants.svg "The sum changes by an even amount, so its parity is fixed")

```text
board              sum    parity
1 2 3 4 5          15     odd
move 5 and 4: 1 2 3 1      7    odd
move 3 and 2: 1 1 1        3    odd
move 1 and 1: 0 1          1    odd
move 1 and 0: 1            1    odd
```

Every row is odd, so `0` cannot be reached from `1 2 3 4 5`. No search was needed, and the same holds for a board of `200,000` numbers, at the cost of one pass.

Other useful invariants:

- **Sum modulo 3**: the remainder after division by 3, when each move changes the sum by a multiple of 3.
- **Count of odd numbers**, or whether it is even.
- **Colour of a chessboard cell**: a knight always moves to the other colour, so after an odd number of moves it cannot be back on the start colour.

## 5. Trade-offs and misconceptions
- **"Even sum means zero is reachable."** Not by parity alone. For `10, 2` the single move leaves `8`, although the sum is even.
- **"Invariants are for puzzles."** Many "print YES or NO" problems are exactly this.
- **"I should simulate to be safe."** Simulation of all sequences grows like a factorial.
- **Trade-off:** guessing the invariant from small cases is quick but can mislead. Check the reason: what does one move do to the quantity?

A method: write the change one move makes, as algebra. Whatever that change always divides by is your invariant.

## 6. Knowledge Check

1. A move adds `1` to two different numbers. Can `1, 2` become two equal numbers? Use the difference or the sum.
2. A move adds `3` to one number. Which invariant applies to the sum, and can a sum of `4` become `12`?
3. A knight starts on a dark square. What colour is it after 7 moves?

## 7. Micro-exercise

Numbers are all `1` except one `2`, and a move adds `1` to any two. Decide for `n = 2, 3, 4, 5` whether all can be made equal, using the sum's parity, then confirm two cases by hand. A good answer gives the rule in terms of `n`.

## 8. Feedback and correction

Send the rule and your two cases with `READY`. Your instructor will change the move to add `1` to three numbers. If you only tried examples, state what one move does to the sum.
