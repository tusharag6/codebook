---
sidebar_label: "03 · Reading verdicts"
mdx:
  format: md
---

# Lesson 03 — Four ways to fail

> **Chapter 00** · **Phase 1** · **Estimated time**: 15 min

## 1. Three submissions, three different words

At 20:15 Meera submits and sees **Compile Error**. At 20:18 it is **Runtime Error**. At 20:25 it is **Wrong Answer**, and Meera rewrites the whole program from nothing.

That rewrite wasted the best clue on the screen. What was each word telling Meera?

## 2. Why the judge gives a verdict

The judge does not show you a debugger, and often it does not show the failing input. It gives a **verdict**: a short label for how far your program got.

Each label rules out many causes. If you read it, you search in one place. If you ignore it, you search everywhere.

## 3. What happens to a submission

The judge does these steps in order and stops at the first failure.

1. It **compiles** your code. If that fails: **Compile Error (CE)**. No test was run.
2. It runs your program on a test input. If the program takes too long: **Time Limit Exceeded (TLE)**.
3. If the program dies, or ends with a non-zero exit code: **Runtime Error (RE)**. The **exit code** is the number `main` returns, where `0` means success.
4. It compares your output with the expected output. If they differ: **Wrong Answer (WA)**.
5. If every test passes: **Accepted (AC)**.

Using too much memory also has its own verdict on many judges, **Memory Limit Exceeded (MLE)**. Others report it as a runtime error. The exact names differ between websites.

## 4. One program, traced through the judge

![A submission passes through compile, run and compare, and each stage has its own exit verdict before Accepted.](../figures/00-03-verdicts.svg "The verdict names the stage that failed")

Meera's task: read `n` and then `n` marks, (`1 <= n <= 100`), and print the average, rounded down.

```cpp
int n;
cin >> n;
int marks[100];
int sum = 0;
for (int i = 0; i <= n; i++) {
    cin >> marks[i];
    sum += marks[i]
}
cout << sum / n;
```

```text
submission 1: CE   the line "sum += marks[i]" has no semicolon
submission 2: RE   n = 100: the loop reaches marks[100], the array ends at marks[99]
submission 3: WA   the loop now stops at i < n - 1, so the last mark is skipped
submission 4: AC   the loop runs for i < n
```

Each verdict pointed somewhere different. CE: the compiler's message and line number. RE: indexes, divisions and memory. WA: the logic and the output format.

Reading past the end of an array is **undefined behaviour**: C++ makes no promise about what happens. It can crash, print a wrong answer, or appear to work. So the same bug can show as RE on one judge and WA on another.

You can make it loud on your own machine:

```text
g++ -std=c++20 -g -Wall -Wextra -fsanitize=address,undefined avg.cpp -o avg
```

`-fsanitize` adds checks that stop the program and report the line when it breaks these rules. It slows the program, so it is for testing only.

## 5. Trade-offs and misconceptions

- **"WA means my whole approach is wrong."** Often it is one boundary or one format detail. Check those before throwing the code away.
- **"TLE means my answer is wrong."** The answer can be right and still too slow. It can also be a loop that never ends.
- **"It passed test 1, so the program is mostly right."** Test 1 is usually the sample. Later tests use the extreme values.
- **Trade-off:** resubmitting a guess is quick, but contests add a penalty for rejected submissions on many formats. A two-minute check is usually cheaper.

A verdict is evidence, not a diagnosis. It says which stage failed, not why.

## 6. Knowledge Check

1. A program prints the correct number and then ends with `return 1;`. Which verdict do you expect, and why?
2. A loop is written `while (n > 0) { steps = 1; }` with `n` never changed. Which verdict appears for `n = 5`?
3. Your solution gets WA. A friend suggests checking for a missing semicolon. Why can that not be the cause?

## 7. Micro-exercise

Find the bug. A program reads `n` scores into `vector<int> s(n)` and prints the difference between the first and last by writing `cout << s[n] - s[0];`. Name the line, the verdict you could get, the reason the verdict is not certain, and the fix. Then run your own version with the `-fsanitize` command and copy the first line of the report.

## 8. Feedback and correction

Send your answer and the report line with `READY`. Your instructor will show a new verdict and ask where you would look first. If you answered "rewrite it", pick a specific thing to check instead.
