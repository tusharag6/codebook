---
sidebar_label: "03 · Clicks are not truth"
mdx:
  format: md
---

# Lesson 03 — The winner that wins because it won

> **Chapter 26** · **Phase 1** · **Estimated time**: 40 min

## 1. PulseShop incident

One cable gets 40% of the clicks for `hdmi cable`. A new ranking, learned from clicks, puts it first, so it gets even more clicks, so the next ranking is surer. Return requests show that it is too short for most televisions.

## 2. Why not learn from what people do?

Judging cases by hand is slow. Clicks are free, plentiful and fresh, so it is tempting to treat every click as a vote for "this is relevant". But a shopper can only click what was shown, and mostly what was shown near the top.

Each place in the result list is a **slot**: slot 1 is the top. **Position bias** means that a result gets more clicks because of where it sits, not only because of what it is. Joachims and colleagues show that training directly on such clicks carries the bias into the new ranking.

## 3. What a learned ranking is

So far you wrote the rule: count matched words. **Machine learning** means a program finds the numbers in a rule by looking at examples. The result is called a **model**.

A **feature** is a measurable fact about a product for this query. A tiny model with two features gives each product a score:

```text
score = a × (number of matched words) + b × (average rating)

with a = 2 and b = 1:
cable X   2 words, rating 3.0   ->  2×2 + 1×3.0 = 7.0
cable Y   1 word,  rating 4.8   ->  2×1 + 1×4.8 = 6.8      X ranks first
```

You did not choose `a` and `b` by taste. The program adjusts them until its order agrees with the examples. Each example has features and a **label**, the answer you want it to learn, here "clicked" or "not clicked".

```text
query       product   words  rating  label
hdmi cable  X         2      3.0     clicked
hdmi cable  Y         1      4.8     not clicked
```

This is **learned ranking**. It can weigh twenty features that no hand-written rule would balance. It also needs much data, repeats the habits of that data and is hard to explain. Google's *Rules of Machine Learning* open with the advice not to be afraid to launch a product without it.

Two words from Lesson 02 carry over. Judge a learned ranking on held-out cases, and compare it with the simple word search. That simple version is the **baseline**, the thing a new idea has to beat.

## 4. The loop

```text
rank -> show -> click -> learn from the clicks -> rank again
```

![A loop of four steps: the model ranks, shoppers see the top results, clicks are recorded, the next model learns from them. Products below the screen get no clicks and stay below.](../figures/26-03-loop.svg "A product that is never shown can never earn a click.")

A system whose output changes the data it learns from next has a **feedback loop**.

Can you correct for the slot? Think of a click as two events: the shopper **sees** the result, and then **likes** it.

```text
chance of a click = chance it is seen  ×  chance it is liked
```

A **theoretical example**: for equally good products, slot 1 is seen 4 times as often as slot 5. Cable A sits in slot 1 with 400 clicks and cable B in slot 5 with 150. Divide each count by how visible its slot is.

```text
A:  400 ÷ 4 = 100
B:  150 ÷ 1 = 150
```

After correction B is the better cable, and raw clicks say the opposite. This method has the name **inverse propensity weighting** (propensity: here, the chance of being seen).

Where does the "4 times" come from? You only learn it by sometimes showing the same products in a different order, and comparing. That costs some shoppers a slightly worse page.

### Live is not training

The model learns from yesterday's records and then works on today's requests. **Training-serving skew** is any difference between what it saw while learning and what it gets while working (**serving**). Google's guide names three causes.

| Cause | PulseShop example |
| --- | --- |
| Two pieces of code compute a feature | The training job reads price in rupees, the live service sends paise (100 paise = ₹1) |
| The data changed in between | Trained with last night's stock count, served with this second's |
| A feedback loop | The ranking learns from clicks that its own order produced |

One remedy for the first two is to write down the feature values **at the moment of serving** and train on those records.

**Assumptions and limits.** The division above assumes that seeing and liking are separate, and that the slot effect is the same for every query and device. Neither is exactly true.

### Rates, and how little they can rest on

The share of views that led to a click is the **click-through rate (CTR)**.

```text
product   shown    clicked   CTR
lamp P    1,000         50   5%
lamp Q        4          1   25%
```

Q is not five times better. One click more or less moves its rate by 25 points, while one click moves P by 0.1 of a point. A rule that sorts by raw rate will push lucky new products to the top and drop them again a day later. A common repair is to count a new product as if it already had some ordinary views, for example 100 views at 5% (5 clicks).

```text
P:  (50 + 5) ÷ (1,000 + 100) = 5.0%
Q:  ( 1 + 5) ÷ (    4 + 100) = 5.8%
```

Q is still slightly ahead, which is reasonable for something promising and unknown, and no longer wildly ahead.

### Paying to learn

To find out how slot and quality separate, and to give unseen products a chance, a system sometimes shows something other than its current best guess. This is **exploration**. Showing the best guess is **exploitation**.

A simple rule: in 1 search out of 20, place one less known product in slot 4. With a **synthetic** 17,000,000 searches a month that is 850,000 experiments, and the other 95% of searches are untouched. The cost is real: some of those shoppers see a worse page. Explore less where a bad result hurts, such as for medical items, and write down which searches were exploration so that training can treat them correctly.

## 5. Trade-offs and misconceptions

- **"A click means satisfied."** A shopper may click, read the length and leave. Purchases and returns say more, and arrive later and more rarely.
- **"More data removes bias."** A million biased clicks give a very precise wrong answer.
- **"The model knows best."** A new product has no history. Without a rule that gives it a chance, it stays unseen.
- **"Skew is a mathematics problem."** It is often two pieces of code that compute the same feature differently.

## 6. Knowledge Check

1. Slot 1 is seen 3 times as often as slot 4 for equal products. Product C in slot 1 has 90 clicks, D in slot 4 has 45. Which looks better after correction?
2. A new product is added at position 30. Predict its clicks after a month under the loop above. In a pharmacy shop, where would you not experiment with slots, and how else could a new product there get a fair chance?
3. The training job reads prices in rupees, the live service sends paise. What kind of problem is this, and how would logged serving features have helped?
4. Name one signal at PulseShop that is better than a click and say what makes it harder to use.

## 7. Micro-exercise

Pick an app that recommends things to you, draw its loop in four boxes, and write one thing it can never learn about you because it never shows it.

## 8. Feedback and correction

Send your answers and your loop with `READY`. The instructor will ask what you would log today to correct for position bias in three months.
