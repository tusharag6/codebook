---
sidebar_label: "02 · Exchange argument"
mdx:
  format: md
---

# Lesson 02 — Why is it safe?

> **Chapter 04** · **Phase 1** · **Estimated time**: 20 min

## 1. One room, many meetings
A room gets booking requests with start and end times. Neha must accept as many as possible without overlap. Neha's friend says "take the shortest first". Neha says "take the one that ends first". Both pass the sample. How do you settle it without submitting?

## 2. Why prove it?
Testing can show that a rule is wrong. It cannot show that it is right. A short argument can, and it usually takes three sentences.

The common form is the **exchange argument**: take any best answer, swap one of its choices for the greedy choice, and show the result is no worse.

## 3. The argument for earliest end
Let `g` be the meeting that ends first among all requests.

1. Take any best schedule. Let `f` be its first meeting.
2. `g` ends no later than `f`, because `g` ends first of all.
3. Replace `f` with `g`. Everything after `f` started at or after the end of `f`, so also after the end of `g`. Nothing now overlaps.

The new schedule has the same number of meetings, so it is also best, and it begins with `g`. Now repeat on the time left after `g`. Therefore picking earliest ends is optimal.

```cpp
sort(m.begin(), m.end(), [](auto& a, auto& b) { return a.second < b.second; });
int taken = 0, freeAt = 0;
for (auto& [s, e] : m)
    if (s >= freeAt) { taken++; freeAt = e; }
```

It assumes a meeting may start exactly when the previous one ends, and that times are not negative. Check the statement for both.

## 4. The rule that fails
Requests: `1-5`, `4-7`, `6-10`.

![Three bookings on a timeline, where taking the shortest middle one blocks the other two and earliest end fits two.](../figures/04-02-exchange-argument.svg "A shorter meeting can block two others")

```text
shortest first:  4-7 has length 3, take it. 1-5 and 6-10 both overlap. Total 1
earliest end:    1-5, then 4-7 overlaps, then 6-10. Total 2
```

The exchange step is exactly what "shortest first" cannot do. Swapping a chosen meeting for a shorter one may collide with **two** others, so the count drops.

That gives a test for your own rules: try to write step 3. If the swap can break something, look there for the counterexample.

The same method handles ordering problems. To minimise the total finishing time of jobs, put shorter jobs first. Swapping two neighbours where the longer one comes first lets the shorter one finish earlier while the pair still ends at the same time, so the total drops.

## 5. Trade-offs and misconceptions
- **"I must write a formal proof in the contest."** No. Say the swap in your head. It takes seconds once practised.
- **"Sorting by start time also works."** `1-10` starts first and blocks everything else.
- **"One counterexample test is enough proof."** Not finding one is evidence, not proof.
- **Trade-off:** proving takes time. For an easy problem where the rule is clear, stress testing from Chapter 03 may be faster.

If meetings had prices and you wanted the most money, the argument fails at once: the swap keeps the count but can lose value. That version needs dynamic programming.

## 6. Knowledge Check

1. For requests `0-3`, `2-4`, `3-6`, `5-7`, which does earliest end accept?
2. Jobs take `5, 1, 3` minutes. Compare the total of finishing times for this order and for shortest first.
3. In step 3, which fact about `g` is used, and what would break if `g` were only the shortest?

## 7. Micro-exercise

For the rule "take the meeting that overlaps the fewest others", build or argue a case where it fails, or explain why you cannot find one after trying five inputs of your own. A good answer draws the intervals and counts both results.

## 8. Feedback and correction

Send your cases with `READY`. Your instructor will state a new rule and ask for the swap. If your argument says "it feels best", write what is swapped for what.
