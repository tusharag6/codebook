---
sidebar_label: "03 · Offline queries"
mdx:
  format: md
---

# Lesson 03 — Answer them in a better order

> **Chapter 11** · **Phase 1** · **Estimated time**: 20 min

## 1. Prices within budget
A shop has `200,000` items with a price and a rating. There are `200,000` questions: what is the best rating costing at most `x`? Each question alone needs a pass over all items. But all questions are known before any answer is printed. Does that help?

## 2. Why reorder?
If questions arrive one at a time and must be answered at once, the problem is **online**. If all are given first, it is **offline**: you may answer in any order and print in the original one.

Sorted by budget, each question only adds items to the previous one's set.

## 3. The method
1. Sort items by price.
2. Sort the questions by budget, remembering their original positions.
3. Walk the questions; advance an item pointer while the price fits, updating the best rating.
4. Store each answer at its original position.

```cpp
vector<int> order(q);
for (int i = 0; i < q; i++) order[i] = i;
sort(order.begin(), order.end(),
     [&](int a, int b) { return budget[a] < budget[b]; });
int j = 0, best = 0;
for (int i : order) {
    while (j < n && items[j].first <= budget[i])
        best = max(best, items[j++].second);
    answer[i] = best;
}
```

`[&]` lets the small function read variables around it. The pointer `j` never goes back, so after sorting the walk is `O(n + q)`, and `O((n + q) log(n + q))` in total.

## 4. Three items, three questions
Items (price, rating): `(3, 2)`, `(5, 7)`, `(9, 4)`. Budgets in order asked: `6, 2, 10`.

![Three budgets sorted, items added as the budget grows, and answers written back in the asked order.](../figures/11-03-offline-queries.svg "Sort the questions, then put answers back in asked order")

```text
sorted budgets   2    6    10
items added      -    3,5  9
best             0    7    7
printed in asked order: 7 0 7
```

The single best rating never falls as the budget grows, which is why one variable is enough.

When the statistic can be undone or is richer, keep a `set` or a `map` instead of one number. When items must also be **removed** as questions advance, it becomes the sliding window of Chapter 05.

The order vector is a pattern worth keeping. Sorting indexes leaves the original data untouched, so `budget[i]` and `answer[i]` still refer to the question asked in place `i`. An equivalent form stores pairs of `(budget, i)` and sorts those, which many people find easier to read. Either way, the index travels with the key. Forgetting it gives output that is correct as a set and wrong line by line, a failure the judge reports simply as a wrong answer.

## 5. Trade-offs and misconceptions
- **"Print as you compute."** Answers would come out in sorted order. Store them.
- **"Offline always applies."** Not when a question's input depends on the previous answer, which some statements do on purpose.
- **"Sort the items again per question."** Sort once.
- **Trade-off:** extra memory for the order and answers, in exchange for avoiding a complex data structure.

A sign that this may work: queries with a threshold, such as "at most x" or "before time t", and no changes between them that depend on answers.

Here a second method exists: prefix maximum over sorted items plus binary search per question, which also works online.

## 6. Knowledge Check

1. For budgets `9, 3, 4` on the example items, what is printed?
2. Why can the item pointer never need to move back?
3. A problem says each question's budget is the previous answer plus `x`. Why can you not sort?

## 7. Micro-exercise

For each of `q` values, print how many of `n` numbers are smaller than it, using sorting and a pointer. Compare with `lower_bound` per question. A good answer shows both on the same input.

## 8. Feedback and correction

Send both outputs with `READY`. Your instructor will add "and larger than y". If your answers are in sorted order, find where you used the original index.
