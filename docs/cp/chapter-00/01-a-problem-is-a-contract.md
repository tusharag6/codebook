---
sidebar_label: "01 · A problem is a contract"
mdx:
  format: md
---

# Lesson 01 — A problem is a contract

> **Chapter 00** · **Phase 1** · **Estimated time**: 20 min

## 1. Right idea, rejected answer

Riya's first contest starts at 20:00. By 20:06 Riya has read a problem about students and buses, understood it, and written working C++. By 20:07 the judge has rejected it. The program printed `Buses needed: 4`. The judge wanted `4`.

A **judge** is the program on the contest website that runs your code and checks what it prints. It does not read your code for good intentions. So what exactly does it expect from you?

## 2. Why read for the contract?

In college code, a person often runs your program and understands a friendly message. A judge compares text. An extra word, a missing number or a different order makes the answer wrong.

A problem statement therefore works like a **contract**: you are told what you will receive, what you must print, and how large the values can be. If your program keeps that contract on every allowed input, it passes. A program that works only on the inputs you imagined does not.

## 3. The five parts of a statement

Here is a small problem. We will use it for the whole Lesson.

```text
School trip
The school has n students. One bus holds at most k students.
Find the smallest number of buses that can carry everyone.

Input:  one line with two integers n and k
Output: print one integer, the number of buses
Constraints: 1 <= n <= 1000, 1 <= k <= 50

Sample input        Sample output
10 3                4
```

1. **Story.** Students and buses. It helps you picture the task, and most of its words do not matter to the code.
2. **Input.** Two integers, `n` first and `k` second. The order is part of the contract.
3. **Output.** One integer. No label, no sentence.
4. **Constraints.** The guaranteed smallest and largest value of each input. You may rely on them, and you must handle both ends.
5. **Samples.** One or more example inputs with their correct output. They show the format. They do not cover every case.

Real statements also give a **time limit** and a **memory limit**: how long your program may run and how much memory it may use. For example, the CSES problem *Weird Algorithm* gives 1.00 s and 512 MB. Chapter 01 teaches how to use these.

## 4. Turning the story into a calculation

Before writing code, cross out the story and write one line:

```text
given n and k, print n divided by k, rounded up
```

![The school trip statement split into story, input, output and constraints, which become one line saying given n and k print n divided by k rounded up.](../figures/00-01-contract.svg "Only the input, output and limits reach your code")

Now check the sample by hand, with `n = 10` and `k = 3`:

```text
bus 1 takes 3 students, 7 wait
bus 2 takes 3 students, 4 wait
bus 3 takes 3 students, 1 waits
bus 4 takes 1 student,  0 wait
answer: 4
```

In C++, `10 / 3` is `3`, because dividing two integers drops the remainder. So plain division loses the last bus. One fix is to add `k - 1` before dividing:

```cpp
int buses = (n + k - 1) / k;   // (10 + 3 - 1) / 3 = 12 / 3 = 4
```

Then check the case where nothing is left over: `n = 9`, `k = 3` gives `11 / 3 = 3`. Correct, three full buses.

This trick assumes `n >= 0`, `k >= 1`, and that `n + k - 1` fits in an `int`. The constraints above guarantee all three. Lesson 04 shows what happens when a value does not fit.

## 5. Trade-offs and misconceptions

- **"My output is correct if it contains the answer."** The judge checks the whole output, not whether the answer appears somewhere in it.
- **"If the sample passes, I am done."** A program that always prints `4` passes the sample above.
- **"Friendly prompts are good practice."** `Enter n:` is useful for a human and fatal for a judge.
- **Trade-off:** two minutes spent on the contract feel slow in a contest. Misreading costs more, because you only learn about it after writing all the code.

Some problems accept several correct answers, or decimal answers within a small error. The statement says so. Assume exactness unless it does.

## 6. Knowledge Check

1. For the school trip problem, what should your program print for `n = 50`, `k = 50`, and for `n = 1`, `k = 50`? Show the division.
2. A statement says `1 <= n <= 100`. Your program crashes when `n = 0`. Is that a bug in your submission? Explain.
3. A program prints the two input values first and then the correct answer on the next line. What does the judge see, and what happens?

## 7. Micro-exercise

Open [CSES Missing Number](https://cses.fi/problemset/task/1083). Do not code. Write four lines: what the input contains, what to print, the largest value of `n`, and one sentence describing the task with no story words. A good answer also lists the numbers present in the sample and says which one is absent.

## 8. Feedback and correction

Send your answers and your four lines with `READY`. Your instructor will change the rounding rule or the limits and ask what breaks. If you wrote `n / k` anywhere, trace it with a remainder before moving on.
