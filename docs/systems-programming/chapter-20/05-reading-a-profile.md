---
sidebar_label: "05 · Reading a profile"
mdx:
  format: md
---

# Lesson 05 — Two days for one percent

> **Chapter 20** · **Phase 1** · **Estimated time**: 20 min

## 1. A good piece of work

Tomas has rewritten `parse_time`. It turns a text like `2026-12-08T01:37:57` into a number, it is called 1,500,000 times, and the old code was not elegant. Two days later, the new one is clearly shorter. Best of 30 runs each:

```text
old   703.4 ms
new   702.6 ms        measured result
```

That is less than the noise. Nobody at the desk will notice it.

## 2. What could he have known on the first morning?

A profile of the old program, 2,358 samples from three runs, says that 3.0 percent of the time passes in `parse_time`. If he had made it **infinitely** fast, 97 percent would remain:

```text
703 ms × 0.97 = 682 ms          theoretical estimate
```

This was the best possible result, and it was known before the first line. So a profile answers two questions: where is the time, and **how much can I win there at most?**

## 3. Self and total

A function calls others. So there are two numbers for each:

- **Self**: samples in which the program was in this function itself.
- **Total**: samples in which it was in this function **or in anything that it had called**.

To know the total, the profiler must note more than one address per sample. It walks along the stack, as your debugger does for a backtrace. Such a sample can be written in one line, with the outermost function first, and equal lines are counted together:

```text
main;load;[other] 224
main;load 3
main;load;find_card 917
main;load;parse_line 90
main;load;parse_line;[other] 33
main;load;parse_line;parse_time 70
main;sort 459
main;sort;earlier 562
```

This form is called **folded stacks**. Take `parse_line`: self is 90. Total is 90 + 33 + 70 = 193.

| Function | Self | Total |
| --- | ---: | ---: |
| `main` | 0.0 % | 100.0 % |
| `load` | 0.1 % | 56.7 % |
| `sort` | 19.5 % | 43.3 % |
| `find_card` | 38.9 % | 38.9 % |
| `earlier` | 23.8 % | 23.8 % |
| `[other]` | 10.9 % | 10.9 % |
| `parse_line` | 3.8 % | 8.2 % |
| `parse_time` | 3.0 % | 3.0 % |

The self column adds up to 100. The total column does not, because each sample is counted for every function on its stack. A large self says "the work happens here". A large total with a small self says "the reason is somewhere below, or in how often I call it".

**The same as a picture.** In a **flame graph**, each function is a box, and it stands on the box of its caller. The width is the total.

![A flame graph of night. At the bottom main over the full width. On it load with 56.7 percent and sort with 43.3. On load stand other with 9.5, find_card with 38.9 and parse_line with 8.2. On sort stands earlier with 23.8. On parse_line stand two narrow boxes.](../figures/20-05-flame.svg "Look for wide boxes with nothing above them. There the time passes.")

The order from left to right is alphabetical. It is **not** time. The colours of most flame graphs mean nothing.

## 4. How much is possible?

For each of the 1,500,000 lines, `find_card` looks through the 1,600 guests from the beginning, until it finds the right one. A table in which the number of the card leads directly to the guest makes this almost free. What will the program gain?

Let `p` be the share of the time that you improve, and `s` how many times faster this part becomes. The rest stays as it was:

> **new time = old time × ((1 - p) + p / s)**

This is **Amdahl's law**. In words: the part that you do not touch limits the whole gain. If `s` becomes huge, only `1 - p` is left.

| Change | p | s | Whole program becomes |
| --- | ---: | ---: | --- |
| `parse_time`, twice as fast | 0.03 | 2 | 1 / (0.97 + 0.015) = 1.02 times as fast |
| `parse_time`, infinitely fast | 0.03 | ∞ | 1 / 0.97 = 1.03 times |
| `find_card`, 10 times as fast | 0.389 | 10 | 1 / (0.611 + 0.039) = 1.54 times |
| `find_card`, infinitely fast | 0.389 | ∞ | 1 / 0.611 = 1.64 times |

Tomas builds the table in half an hour. The prediction is 703 / 1.64 = 429 ms. The measurement says **382.5 ms**, 1.84 times as fast.

It is better than the law allows. So one of its assumptions was wrong. The law says that the rest stays as it was. But the other parts of `load` have become faster, too: about 125 ms before, about 75 ms after. A likely reason is in Lesson 02. The list has 1,600 × 32 = 51,200 bytes, more than the whole L1. On average, a search went through half of it. Much of everything else had to be fetched again afterwards.

## 5. Trade-offs and misconceptions

- **After each change, make a new profile.** The shares move. Now `sort` has 81 percent of the total.
- **"The widest box is the mistake" is a guess.** Perhaps this work has to be done. Ask first whether it can be left out, then whether it can happen less often, and only then whether it can be faster.
- **Recursion.** If `walk` calls itself, it stands several times in one line. For the total it counts once, or you get more than 100 percent.
- **The law is also about more processors.** If 20 percent of a program cannot be divided, then the whole will never be more than 5 times as fast, with any number of them. Chapter 21 meets this again.
- **Percent hide size.** 60 percent of 2 ms is not worth your morning. Always write the time of the whole program next to the profile.

**Limit.** The law needs parts that do not influence each other. You have just seen a case where they did, by way of the cache. It can also go the other way: a faster part takes the cache or the memory from its neighbour. The law gives you the decision, and `bench` gives you the result.

## 6. Knowledge Check

1. Calculate self and total of each function, in samples and in percent: `main;a 10`, `main;a;b 30`, `main;c;b 40`, `main;c 20`.
2. A program needs 60 s. Reading takes 45 percent, calculating 35 and printing 20. Change X makes the calculation 10 times as fast and costs four days. Change Y makes the reading twice as fast and costs one day. Give the new time after X, after Y and after both. Which one do you do first?
3. In a flame graph, `copy` stands as a narrow box in nine different places. Why is it easy to overlook, and which of the two numbers in a table shows it at once?

## 7. Micro-exercise

Draw a flame graph on paper from these folded stacks: `main;menu 5`, `main;menu;draw 15`, `main;search;read_file 20`, `main;search;match 10`, `main;search;match;lower 40`, `main;search;print;draw 10`. Let one sample be one millimetre. Then write down for `draw` and for `match` self and total in percent. At last, decide which **one** function you would look at first and how much faster the whole program can become through it at most. A good answer has boxes in alphabetical order, a calculation with the formula, and one sentence on what you would check before you begin.

## 8. Feedback and correction

Send your drawing and answers with `READY`. The instructor will give you a profile after a change and ask what the change was. If your totals add up to 100 percent, take one line of the folded stacks and count for how many functions it counts.
