---
sidebar_label: "04 · Constructive answers"
mdx:
  format: md
---

# Lesson 04 — Build one, any one

> **Chapter 04** · **Phase 1** · **Estimated time**: 20 min

## 1. No single right output
The task: print an ordering of `1..n` in which every neighbouring pair differs by at least `2`, or print `NO`. Zoya's output does not match the sample, and Zoya assumes it is wrong. The judge accepts it. How can two different outputs both be correct?

## 2. Why constructive problems?
A **constructive** problem asks you to produce an object that obeys some rules. Often many objects do. The judge runs a **checker**, a program that tests your output against the rules.

You do not search for the sample's answer. You find a **pattern** that obeys the rules for every `n`.

## 3. How to find a pattern
1. Write down the rules as checks.
2. Solve `n = 1, 2, 3, 4, 5` by hand.
3. Look for a structure that extends: odds then evens, two ends moving in, repeating blocks.
4. Say why the structure obeys each rule for any `n`.
5. Find which small `n` have no answer.

A check for "it is an ordering of `1..n`" and the difference rule:

```cpp
vector<int> seen(n + 1, 0);
for (int i = 0; i < n; i++) {
    assert(p[i] >= 1 && p[i] <= n && !seen[p[i]]);
    seen[p[i]] = 1;
    if (i > 0) assert(abs(p[i] - p[i - 1]) >= 2);
}
```

`assert` stops the program with a message if the condition is false. Use it on your own machine.

## 4. A different example worked through
Task: fill a row of `n` lights with colours `R`, `G`, `B` so that neighbours differ and `R` appears as often as possible.

![Rows of one to five lights alternating red and green, with red on every other position.](../figures/04-04-constructive-answers.svg "Solve small sizes by hand and look for what extends")

```text
n = 1    R
n = 2    R G
n = 3    R G R
n = 4    R G R G
n = 5    R G R G R
```

Pattern: alternate, starting with `R`. Why is it valid? Neighbours are different by construction. Why is it the most? Any two neighbouring positions hold at most one `R`, so `n` positions hold at most half, rounded up: `(n + 1) / 2`. The construction reaches exactly that.

That is the usual shape of a complete answer: a pattern, and a **bound** showing nothing better exists.

```cpp
for (int i = 0; i < n; i++) cout << (i % 2 == 0 ? 'R' : 'G');
```

## 5. Trade-offs and misconceptions
- **"My output differs from the sample, so it is wrong."** Read whether any valid answer is accepted.
- **"A pattern that works for `n = 4` works for all."** Check odd and even `n` separately, and the smallest ones.
- **"Random shuffling until valid is fine."** It can loop forever when no answer exists, and you cannot argue its time.
- **Trade-off:** a brute force that lists all valid answers for `n <= 8` finds which `n` are impossible and suggests patterns, at the cost of a few minutes.

If an `n` has no answer, the statement says what to print. Copy the wording exactly, including capital letters.

## 6. Knowledge Check

1. In the lights example, how many `R` appear for `n = 7`, and what is the bound for `n = 8`?
2. Why is it not enough to show a pattern is valid when the problem asks for the most `R`?
3. For the ordering task in section 1, explain why `n = 2` has no answer.

## 7. Micro-exercise

Print a row of `n` digits from `{1, 2, 3}` where neighbours differ and the total is as small as possible. Give the pattern, the total for even and odd `n`, and a checker. A good answer argues the bound in one sentence.

## 8. Feedback and correction

Send pattern and checker with `READY`. Your instructor will require the first and last to differ as well. If your pattern fails for a circle with odd `n`, say which pair.
