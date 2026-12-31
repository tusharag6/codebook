---
sidebar_label: "02 · How sure are you"
mdx:
  format: md
---

# Lesson 02 — Three points better, or three coins

> **Chapter 30** · **Phase 1** · **Estimated time**: 45 min

## 1. PulseShop incident

A cheaper model scores 87 where the current one scored 84, on 100 cases. The manager wants to ship it today. Run another 100 cases and it may score 81.

## 2. Why can you not read the difference?

Your 100 cases are a **sample**: a few questions taken from all the questions shoppers may ask. Another sample gives another number. Toss a fair coin 100 times and you might see 53 heads, then 46. The coin did not change.

The question is whether the difference between two versions is larger than that wobble.

## 3. Compare case by case

Run both versions on the **same** cases and look at how each case changed. This is a **paired** comparison. A hard question is hard for both versions, so its difficulty cancels out. Comparing two separate sets of cases would mix up "the model is better" with "the questions were easier".

```text
case   old   new   change
1      0.5   1.0   +0.5
2      1.0   1.0    0.0
3      1.0   0.5   −0.5
4      0.0   1.0   +1.0
```

The **mean** change is `(0.5 + 0 − 0.5 + 1.0) ÷ 4 = 0.25`. It looks like a gain. How much would it wobble with other cases?

### The spread

The **standard deviation**, called the spread here, says how far the changes typically lie from their mean. Four steps:

```text
change − mean      0.25    −0.25    −0.75     0.75
squared          0.0625   0.0625   0.5625   0.5625
sum              1.25
divide by n − 1  1.25 ÷ 3 = 0.417
square root      0.645
```

Squaring makes distances above and below count alike. Dividing by `n − 1` instead of `n` corrects for the fact that the mean was computed from the same few values.

### The standard error

The mean of many values wobbles less than one value does. The **standard error** says how much:

```text
standard error = spread ÷ square root of n = 0.645 ÷ √4 = 0.323
```

As a rough rule for many cases, take the mean plus and minus **two** standard errors. That range is an **interval**. Built this way, it contains the true value in about 95 of 100 samples.

```text
2 × 0.323 = 0.646, about 0.65
interval      0.25 − 0.65  to  0.25 + 0.65   =   −0.40 to +0.90
```

The mean says better. The interval says it could be much worse. Four cases settle nothing.

Because of the square root, halving the standard error needs **four** times as many cases. With 400 similar cases the error is ten times smaller than with 4, since `√400 ÷ √4 = 10`.

## 4. Decide the limit first

Before the run, write how much drop you accept, say 0.02.

![Three intervals against a line for the worst acceptable drop. One lies wholly to the right, one crosses the line, one lies wholly to the left.](../figures/30-02-intervals.svg "The interval, compared with your limit, decides what you may claim.")

| Interval | Claim |
| --- | --- |
| wholly above −0.02 | not worse than allowed |
| wholly below −0.02 | worse, reject |
| across −0.02 | cannot tell, get more cases |

"Not shown to be worse" is not "shown to be equal".

### Cut by group

Report each category, such as returns or compatibility. A gain on 80 easy cases can hide a loss on 20 about children's products. Small groups have wide intervals, so some will say "cannot tell". That is information, and a reason to collect cases there.

One warning: with 20 categories and a "95 of 100" rule, about 1 category may look worse or better by chance alone. This is the **multiple comparisons** problem. Treat a lone surprise as a question to check, not a proven fact.

Report speed and money too: the 95th percentile (Chapter 01), and **cost per passing answer**. If 100 attempts cost ₹50 and 80 pass, that is `50 ÷ 80 = ₹0.625`.

### What "95 of 100" means

Imagine drawing a new set of cases 100 times and building the interval each time. In about 95 of those sets, the interval would contain the true average change over all possible questions. It is a statement about the **method**. It does not mean that this one interval is 95% certain, and it cannot repair cases that do not resemble real questions.

### A larger example

Forty cases, summarised: the mean change is `+0.06` and the spread of the changes is `0.30`.

```text
standard error = 0.30 ÷ √40 = 0.30 ÷ 6.32 = 0.047
two of them    = 0.095   (from the unrounded 0.0474)
interval         0.06 − 0.095  to  0.06 + 0.095  =  −0.035 to +0.155
```

With an allowed drop of 0.02, the interval crosses `−0.02`. A mean gain of 6 points on 40 cases still does not show that the new version is safe to ship.

### Planning the number of cases

You can turn the formula round before collecting cases. Decide how narrow each side of the interval should be, guess the spread from a small first run, and solve:

```text
cases needed = (2 × spread ÷ wanted half width)²

spread 0.30, wanted 0.05:   (2 × 0.30 ÷ 0.05)² = 12² = 144 cases
spread 0.30, wanted 0.02:   (2 × 0.30 ÷ 0.02)² = 30² = 900 cases
```

Small differences are expensive to see. If 900 judged cases are more than you can afford, say plainly that your set can only detect larger changes. That is a better report than a confident number that rests on 40 cases.

### Read the changed cases

Before trusting any interval, list the cases that went down and read them. Ten minutes of reading may show that all five losses are about one product type, or that the grader marked a correct, shorter answer as wrong. A statistic tells you how large a difference is compared with the noise. It never tells you why, and it cannot tell that the grader is at fault. Keep the list of losses with the release note, so the next person knows what was accepted and why.

## 5. Trade-offs and misconceptions

**Assumptions and limits.** "Two standard errors" is a large-sample rule, reasonable from about 30 cases. With 4 cases the statisticians' correct factor is about 3.2, not 2, so the real interval is over half as wide again. The Chapter's Task uses 2 for simplicity, which is why it also demands a minimum number of cases. If no case changed at all, the spread is 0 and the rule claims a certainty it has not earned. Related questions also count for less than their number suggests.

- **"87 is bigger than 84."** It is, in this sample.
- **"Test until it looks good."** Stopping when the result pleases you inflates it. Fix the number of cases first.
- **"No clear difference, so equal."** Perhaps your set was too small to see one.
- **"More cases fix bad cases."** They only measure the wrong thing more precisely.

## 6. Knowledge Check

1. The changes are `+1, +1, −1, −1`. Give the mean, and say whether these four cases support any claim.
2. The interval is −0.03 to +0.05 and your allowed drop is 0.02. What do you claim and do?
3. You have 100 cases and the standard error is 0.02. About how many similar cases give 0.01?
4. Every case passes in both versions, 5 cases in total. What is the interval by the rule, and why should you distrust it?

## 7. Micro-exercise

Toss a coin 10 times for "version A" and 10 for "version B", write both scores, repeat three times, and say how large a gap chance alone produced.

## 8. Feedback and correction

Send your answers and coin results with `READY`. The instructor will give you a category with 6 cases and ask what you may promise.
