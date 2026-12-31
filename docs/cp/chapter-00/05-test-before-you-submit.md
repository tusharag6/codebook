---
sidebar_label: "05 · Test before you submit"
mdx:
  format: md
---

# Lesson 05 — The sample passed. Now break it.

> **Chapter 00** · **Phase 1** · **Estimated time**: 20 min

## 1. Green sample, red submission

Kabir's program finds the second highest score in a list. The sample `5 7 9` prints `7`. Kabir submits at 20:40 and gets Wrong Answer on test 4.

The judge does not show test 4. How could Kabir have found it first?

## 2. Why one sample is not enough

A sample shows the input format with an ordinary case. Hidden tests are chosen to reach the places where programs break: the smallest sizes, the largest values, repeated values and unusual orders.

A **test case you design** is an input plus the output you worked out by hand, before running the program. If you read the program's output first, you tend to believe it.

## 3. Where to look

Go through the constraints and ask for one input of each kind.

| Kind | Example for a list of scores |
| --- | --- |
| Smallest size | the shortest list allowed |
| Largest values | numbers at the top limit |
| All equal | `4 4 4` |
| Repeated answer | the best value appears twice |
| Order | already increasing, and already decreasing |
| Signs | zero or negatives, if the limits allow them |

A case outside the constraints is not needed. The judge never sends it.

## 4. Hunting Kabir's bug

The problem: `2 <= n <= 100`, scores from `0` to `100`. Print the second score after sorting from high to low, so in `9 9 5` the answer is `9`.

```cpp
int best = 0, second = 0;
for (int x : scores) {
    if (x > best) {
        second = best;
        best = x;
    }
}
cout << second << '\n';
```

Trace the sample and one more input, writing the variables after each value.

```text
input 5 7 9            input 9 5 7
x    best  second      x    best  second
5    5     0           9    9     0
7    7     5           5    9     0
9    9     7           7    9     0
prints 7, correct      prints 0, expected 7
```

![Variable values for inputs 5 7 9 and 9 5 7, where the second input never updates second.](../figures/00-05-trace.svg "A value smaller than best is thrown away")

The sample passes because its scores arrive in increasing order, so every value beats `best`. The second input fails. The missing rule: a value that does not beat `best` can still beat `second`.

```cpp
} else if (x > second) {
    second = x;
}
```

Test again: `9 9 5`. The first `9` sets `best = 9`. The second `9` is not greater, so it reaches the new branch and sets `second = 9`. Correct.

To repeat tests without retyping, keep each input in a file with its expected output:

```text
./second < t1.txt > out.txt
diff -w out.txt t1.expected
```

`>` saves the output to a file. `diff` prints the differing lines and prints nothing when the files match. `-w` ignores spaces.

## 5. Trade-offs and misconceptions

- **"Testing wastes contest time."** Two small inputs take about a minute by this estimate. A rejected submission costs more.
- **"A passing test proves the program correct."** It shows only that this input works.
- **"Large random inputs are best."** Start small. You can trace 3 values by hand, not 3,000.

When a trace and the program disagree, print the variables with `cerr` inside the loop and find the first line where they differ. That line is where to look. Chapter 03 adds a way to generate thousands of small tests automatically.

## 6. Knowledge Check

1. For the fixed program, work out the output for `0 0` and for `3 8 8`.
2. A program finds the smallest value by starting with `int low = 0;` and replacing it when `x < low`. Scores are from `1` to `100`. Which input exposes the bug?
3. Why should you write the expected output before running the program?

## 7. Micro-exercise

Design tests, no code needed. A program must count how many days were warmer than the day before, for `1 <= n <= 100` daily temperatures from `-50` to `50`. Write five inputs with expected outputs, each of a different kind from the table, and one sentence per input naming the mistake it would catch.

## 8. Feedback and correction

Send your five tests with `READY`. Your instructor will give you a buggy program and count how many of your tests catch it. If none of your inputs has `n = 1` or two equal neighbours, add them.
