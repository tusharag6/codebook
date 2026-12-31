---
sidebar_label: "06 · Find the first difference"
mdx:
  format: md
---

# Lesson 06 — Where does it first go wrong?

> **Chapter 01** · **Phase 1** · **Estimated time**: 20 min

## 1. Nine lines of output, one wrong
Hassan's bank program should print the balance after each transaction. The last line is wrong. Hassan stares at the whole program for a quarter of an hour. The bug showed itself on the third transaction. How could Hassan have gone straight there?

## 2. Why compare step by step?
A wrong final answer says only that some step failed. A program that keeps state goes wrong at one particular moment, and everything after it inherits the damage.

**Debugging** is finding that first moment. You compare what the program does with what you expect, step by step, until they differ.

## 3. The method
1. Take the smallest input you can find that fails.
2. Trace it by hand, writing the state after each step.
3. Print the same state from the program with `cerr`.
4. Read both lists top to bottom. Stop at the first line that differs.
5. Explain that one step before changing anything.

```cpp
cerr << "i=" << i << " x=" << x << " balance=" << balance << '\n';
```

`cerr` goes to your screen and is not part of the answer, as in Chapter 00.

## 4. The bank trace
The rule: a withdrawal larger than the balance is refused and costs a fee of `2`, only if the balance has at least `2`. Start `10`, transactions `+5`, `-4`, `-20`, `+1`.

```cpp
for (int x : tx) {
    if (balance + x >= 0) balance += x;
    else balance -= 2;
}
```

This is correct when the balance is at least `2`. Now use start `1` with the single transaction `-20`.

![With a balance of one and a withdrawal of twenty, the expected balance stays one but the program prints minus one.](../figures/01-06-find-the-first-difference.svg "Stop at the first line where expected and actual differ")

```text
step   expected   program prints
-20    1          -1
```

The first difference is at the refusal when the balance is `1`. The program charges a fee it should not. The fix is in that branch only:

```cpp
else if (balance >= 2) balance -= 2;
```

The first input, start `10`, never reached that case. To find such inputs, read each condition in the statement and build a case on **both sides** of it: balance `1`, `2` and `3`.

A second tool is the **sanitizer** from Chapter 00, which names the line for bad indexes and overflow. Use it first: it costs one compile.

## 5. Trade-offs and misconceptions
- **"I will just reread the code."** You tend to read what you meant. Printed values show what happened.
- **"Change something and resubmit."** A change without a failing input cannot be checked, and may add a second bug.
- **"Print everything."** Thousands of lines hide the difference. Use a small input and print one line per step.
- **Trade-off:** a step debugger such as `gdb` can stop at any line and costs nothing to add, but takes practice. Printing is enough for programs of this size.

Remove the `cerr` lines before submitting. Printing inside a large loop can cause Time Limit Exceeded.

## 6. Knowledge Check

1. A trace matches for steps 1 to 4 and differs at step 5. Which steps' code paths should you inspect first, and why not step 1?
2. In the fixed program, what is the final balance for start `2`, transactions `-9`, `-9`?
3. Why is a failing input of 4 numbers more useful than one of 4,000?

## 7. Micro-exercise

This loop should print the running maximum of a list: `int best = 0; for (int x : a) { best = max(best, x); cout << best << ' '; }`. Find an input where the first printed value is already wrong, write expected and actual lines for it, and fix the start value. A good answer uses only values allowed by `-100 <= x <= 100`.

## 8. Feedback and correction

Send your input and the two lines with `READY`. Your instructor will hand you a failing program and watch which line you check first. If your answer starts with a code change, produce the failing input first.
