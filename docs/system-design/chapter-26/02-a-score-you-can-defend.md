---
sidebar_label: "02 · A score you can defend"
mdx:
  format: md
---

# Lesson 02 — Is the new search better? Prove it

> **Chapter 26** · **Phase 1** · **Estimated time**: 40 min

## 1. PulseShop incident

Priya changes the search ranking on Wednesday. They try `usb hub` and love the result. Their colleague tries `gift for dad` and says it got worse. Both are right about one query, and the release is on Friday.

## 2. Why one query proves nothing

A change to ranking moves thousands of queries at once. Some get better and some get worse. Whoever picks the example picks the verdict. You need the same questions, asked of both versions, with the right answers written down **before** anyone looks at the results.

Think of a school exam. The teacher writes the answer key first and gives every pupil the same paper. Otherwise the marks mean nothing.

That set of questions is an **evaluation set**. Each entry is a **case**: a query and the products a person judged **relevant**, meaning they satisfy what the shopper wanted.

```text
case 1   query: "usb hub"       relevant: a, b, c, d
case 2   query: "desk lamp"     relevant: k, m
```

## 3. Recall and precision in the first k

A shopper sees about five results on a phone. The letter `k` stands for how many results you look at; here `k = 5`.

Ask: of the products that **should** be found, how many are in the first k? That share is **recall at k**.

```text
recall at k = relevant products in the first k  ÷  all relevant products
```

For case 1:

```text
relevant:             a, b, c, d
first five results:   a, x, b, y, z
found:                a and b          ->  2 ÷ 4 = 0.5
```

A second measure looks the other way. **Precision at k** asks which share of the shown results is relevant.

```text
precision at k = relevant products in the first k  ÷  k
                 2 ÷ 5 = 0.4
```

Recall punishes what is **missing**. Precision punishes **clutter**. Showing more results can only keep recall the same or raise it, and often lowers precision. With `k = 10`, suppose `c` appears at place 8: recall rises to `3 ÷ 4 = 0.75`, precision falls to `3 ÷ 10 = 0.3`.

Some cases can never reach 1. With 20 relevant products only 5 fit on the screen.

```text
best possible recall at k = smaller of (k, number relevant) ÷ number relevant
                            5 ÷ 20 = 0.25
```

Know this **ceiling**, the highest reachable value, before you call a score bad.

If a case has **no** relevant product (the shop sells nothing that fits), recall would divide by zero. Leave the case out of the average and count it separately.

## 4. The average hides a loser

The **mean** is the ordinary average: add the values and divide by how many there are. Four cases, scored for two versions, with **synthetic numbers**:

| Query | Old | New |
| --- | ---: | ---: |
| usb hub | 0.50 | 1.00 |
| desk lamp | 0.50 | 1.00 |
| laptop bag | 0.25 | 0.75 |
| hearing aid battery | 1.00 | 0.00 |

```text
old mean = (0.50 + 0.50 + 0.25 + 1.00) ÷ 4 = 2.25 ÷ 4 = 0.5625
new mean = (1.00 + 1.00 + 0.75 + 0.00) ÷ 4 = 2.75 ÷ 4 = 0.6875
```

![Recall at five for four queries in two versions. Three queries improve. The hearing aid battery query falls from 1 to 0, although the mean rises.](../figures/26-02-recall.svg "The mean went up while one shopper group lost everything.")

The mean rose by 0.125. One query now finds nothing. Report the mean **and** the worst case, or group the cases by kind (accessories, medical, gifts) and report each group.

### Keep some cases hidden

You will tune the ranking while watching these cases. Suppose `gift for dad` fails, and you add a **synonym rule** (a rule that treats two words as one, such as `dad` and `father`). It passes. After twenty such repairs the ranking fits your cases, not your shoppers. A pupil who saw the exam paper scores well and has learned little.

So split the cases in two.

- **Development cases**: you look at them while you work, as often as you like.
- **Held-out cases**: nobody looks until the final decision.

Once a held-out case changes your design, it has become a development case, and you need a fresh one.

**Assumptions and limits.** Recall needs someone to know all relevant products. In 80,000 products nobody does. You judge a sample, so a good product that no judge saw counts as irrelevant. Two judges may also disagree; write the rule for "relevant" before judging.

### Where in the first five

Recall at 5 does not care about order. These two result lists get the same score.

```text
relevant: a
list 1:   a  x  y  z  w      recall at 5 = 1
list 2:   x  y  z  w  a      recall at 5 = 1
```

A shopper on a phone would disagree. When order matters, add a second number. **Reciprocal rank** is `1 ÷ place of the first relevant product`: list 1 scores `1 ÷ 1 = 1` and list 2 scores `1 ÷ 5 = 0.2`. Its mean over all cases is called **mean reciprocal rank (MRR)**. Choose the measure from the shopper's problem. "Show me everything that fits" needs recall. "Take me to the one item I mean" needs a measure of position.

### Building the set

1. Take queries that shoppers really typed, from the search log, with personal details removed.
2. Include common ones and rare ones. A list made only of the most frequent queries never tests the unusual shopper.
3. Add the failures that support staff report.
4. Write the rule for "relevant" in a sentence or two, for example "a charger is relevant only if it fits the named phone".
5. Let a person mark each case before seeing either version's scores.

Judging takes real time. Assume 30 products to look at per query and 10 seconds per product, a **theoretical estimate**:

```text
50 queries × 30 products × 10 s = 15,000 s, a little over 4 hours
```

That is why sets start small and grow from real failures. Record which catalog and which ranking version each score came from. A score without that record cannot be compared next month.

## 5. Trade-offs and misconceptions

- **"A higher mean means ship."** It means read the losers first.
- **"Judging is a one-time job."** The catalog changes. A case that names a discontinued product punishes every version.
- **"Precision and recall move together."** Showing more results usually raises recall and lowers precision.
- **"Fifty cases is enough."** One case can move from 0 to 1, which changes a mean of 50 cases by `1 ÷ 50 = 0.02`. A gain of 0.01 is then smaller than one flip. Chapter 30 puts numbers on this.

## 6. Knowledge Check

1. A case has relevant products `m, n` and the first five results are `n, q, r, s, t`. Compute recall at 5 and precision at 5.
2. A case has 8 relevant products. What is the best possible recall at 5? What would you report so that this is not read as failure?
3. Version A has a mean of 0.70 and its worst case is 0.60. Version B has 0.74 and its worst case is 0. Which would you ship for a pharmacy shop? Say what you would check first.
4. A developer reads the held-out results, then adds a synonym rule for one of them. What has that case become, and what follows?

## 7. Micro-exercise

Write three search cases for a library that you have used, with relevant books for each, then name one book a judge could easily have forgotten and what that does to the score.

## 8. Feedback and correction

Send your answers and three cases with `READY`. The instructor will swap one query for a vague one, such as `something to read`, and ask who decides what is relevant.
