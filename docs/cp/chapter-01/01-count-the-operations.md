---
sidebar_label: "01 · Count the operations"
mdx:
  format: md
---

# Lesson 01 — Count before you code

> **Chapter 01** · **Phase 1** · **Estimated time**: 20 min

## 1. Two programs, one verdict
Nisha writes a program that checks every pair of students in a list. On the sample with 5 students it answers at once. On the judge's test with `200,000` students it gets Time Limit Exceeded. The code has no bug. How could Nisha have known this before typing it?

## 2. Why count operations?
A judge stops your program after a **time limit**, often 1 or 2 seconds. You cannot time code you have not written, but you can count how much work your idea does.

An **operation** here means one cheap step: an addition, a comparison, one array access. You do not need the exact number. You need to know whether it is a thousand or a billion.

## 3. How to count
Find the innermost line and ask how many times it runs.

A single loop runs it `n` times:

```cpp
for (int i = 0; i < n; i++) sum += a[i];
```

A loop inside a loop multiplies:

```cpp
for (int i = 0; i < n; i++)
    for (int j = i + 1; j < n; j++)
        if (a[i] + a[j] == target) found++;
```

The inner line runs `n-1` times, then `n-2`, down to `0`. That totals `n(n-1)/2`, about half of `n*n`.

Loops placed one after another add their counts, so only the biggest matters.

We write the growth as **Big-O**: drop constant factors and smaller terms. `n(n-1)/2` is `O(n^2)`, read "order n squared". The single loop is `O(n)`. Halving a number until it reaches 1 takes about `log n` steps, written `O(log n)`. `log` here counts halvings: `log 200,000` is about 18.

## 4. Nisha's program in numbers
A common rule of thumb is that C++ does about `10^8` simple operations per second. This is a **theoretical estimate**, not a promise: a heavy operation such as a remainder by a variable costs more than an addition.

![Three boxes compare 10 pairs for five students with about twenty billion pairs for two hundred thousand students and a budget of about one hundred million per second.](../figures/01-01-count-the-operations.svg "Ten times more input gives a hundred times more pairs")

```text
pairs for n = 5        5 * 4 / 2            = 10
pairs for n = 200,000  200,000 * 199,999/2  = about 2 * 10^10
time at 10^8 per s     2 * 10^10 / 10^8     = about 200 s
```

The limit is 1 or 2 seconds. No compiler option closes a gap of 100 times. Nisha needs a different idea, and knows that before writing it. Chapters 02 to 06 build the usual replacements.

For input of `200,000` items, `O(n)` costs `2 * 10^5` steps and `O(n log n)` about `4 * 10^6`. Both are comfortable.

## 5. Trade-offs and misconceptions
- **"Fewer lines of code run faster."** One line such as `count(a.begin(), a.end(), x)` still visits every element. Inside a loop over `n` items it is `O(n^2)`.
- **"Big-O tells the exact time."** It tells how time grows. Two `O(n)` programs can differ by a factor of 10.
- **"The slow version is useless."** For `n <= 1000`, the pair loop does half a million steps and is the right choice. It is shortest to write.
- **Limit of the model:** memory matters too. A table with `n * n` entries for `n = 200,000` does not fit in memory at all.

Count with the **largest** allowed input. The sample says nothing about speed.

## 6. Knowledge Check

1. A program has one loop of `n` steps followed by a pair of nested loops of `n` steps each. What is its Big-O, and why does the first loop not change it?
2. About how many times does the inner line run for `n = 3000` in the pair loop shown above? Is that within one second by the rule of thumb?
3. A loop does `while (x > 1) x /= 2;` with `x = 1,000,000`. Roughly how many steps is that: 20, 1000 or 500,000? Explain.

## 7. Micro-exercise

Write the pair loop with a counter that adds 1 each time the inner line runs. Run it for `n = 1000`, `10000` and `100000` with `time ./a.out`, using `long long` for the counter. A good answer lists the three counts, the three **measured results**, and by what factor the time grew when `n` grew ten times.

## 8. Feedback and correction

Send the counts and times with `READY`. Your instructor will give you a new loop shape and ask for its count. If your time grew by about 10 instead of 100, check that the compiler did not remove the loop, and print the counter.
