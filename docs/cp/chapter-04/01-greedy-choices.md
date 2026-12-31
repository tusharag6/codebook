---
sidebar_label: "01 · Greedy choices"
mdx:
  format: md
---

# Lesson 01 — Take the best now

> **Chapter 04** · **Phase 1** · **Estimated time**: 20 min

## 1. Two cashiers, two rules
Arun gives change with coins of `1`, `5` and `10` by always taking the largest coin that fits. It is perfect every time. A shop abroad uses coins of `1`, `3` and `4`. For `6`, Arun takes `4 1 1`, three coins. The customer points out that `3 3` is two. The rule did not change. Why did it stop working?

## 2. Why greedy?
A **greedy** algorithm builds an answer by repeatedly taking the choice that looks best now, and never takes a choice back.

It is popular because it is short and fast, often one sort and one loop. Its danger is that the obvious rule is often wrong, and a wrong greedy passes small samples.

## 3. How to build one and doubt it
1. Say the rule in one sentence: "take the largest coin that does not exceed what is left".
2. Before coding, hunt for an input that breaks it.
3. If you cannot break it, find a reason it is safe (Lesson 02).

```cpp
int count = 0;
for (int c : coins) {          // sorted large to small
    count += left / c;         // take as many as fit
    left %= c;                 // what remains
}
```

`%` gives the remainder after division. This assumes a coin of `1` exists, or some amounts cannot be made and `left` stays above `0`.

The way to hunt for a counterexample is complete search from Chapter 03: on small inputs, compare the greedy result with the true best.

## 4. The coin trace
![For amount six with coins four, three and one, the greedy path uses three coins while the best path uses two threes.](../figures/04-01-greedy-choices.svg "The best-looking first coin can force a worse finish")

```text
coins 4 3 1, amount 6
greedy:  take 4, left 2;  take 1, left 1;  take 1, left 0   -> 3 coins
best:    take 3, left 3;  take 3, left 0                    -> 2 coins
```

Taking `4` looked best, but it left an amount that only small coins could fill. A choice now changes what is possible later, and the greedy rule never looks at that.

With coins `10 5 1` each coin divides the next larger one. Five `1`s can always be swapped for one `5`, and two `5`s for one `10`, each swap using fewer coins. So a best answer never holds them, and the largest-first choice is safe. For `4 3 1` no such swap exists, and you need the dynamic programming of Chapter 10.

A rule that works is usually about **order**: sort by some key, then take what you can. Much of the skill is finding the right key. "Shortest meeting first" and "earliest ending meeting first" sound similar, and only one of them is correct.

## 5. Trade-offs and misconceptions
- **"It passed the samples, so the greedy is right."** Samples rarely contain the breaking case.
- **"Greedy is always faster to write, so try it first."** Try to break it first. A wrong submission costs more than two minutes of testing.
- **"Largest first is the natural rule."** Sometimes smallest first is right. To serve most people with limited stock, serve the smallest requests first.
- **Limit:** if choices interact, as items in a fixed-size bag do, greedy by any single key usually fails.

To serve most requests from a stock of `10` with requests `7 4 3`: largest first serves `7` and `3`, two. Smallest first serves `3` and `4`, also two. With `7 4 3 2`: smallest first serves three, largest first only two.

## 6. Knowledge Check

1. With coins `7, 5, 1`, what does the greedy return for `10`, and what is best?
2. A stock is `20` and requests are `9 8 7 3 2`. How many can be served, and by which rule?
3. Why is a program that checks all combinations useful even if it is too slow for the judge?

## 7. Micro-exercise

Write the greedy coin program and a recursive brute force that tries every count. Run both for coins `1, 3, 4` on all amounts from `1` to `20`. A good answer lists every amount where they differ.

## 8. Feedback and correction

Send the list with `READY`. Your instructor will change the coin set and ask whether you expect the greedy to hold. If you only tested large amounts, start from `1`.
