---
sidebar_label: "03 · Custom comparison"
mdx:
  format: md
---

# Lesson 03 — Teach sort what "first" means

> **Chapter 02** · **Phase 1** · **Estimated time**: 20 min

## 1. Ties broken the wrong way
A contest table lists name, solved count and penalty minutes. More solved ranks higher. With equal counts, the smaller penalty wins. Lin's sort puts the right teams on top but orders the ties backwards. How do you tell `sort` exactly what you mean?

## 2. Why a comparison function?
`sort` knows how to order numbers and strings. It cannot know that your record should be ranked by two fields in two different directions.

A **comparator** is a function that answers one question: must `a` come before `b`?

## 3. Writing one
```cpp
struct Team {
    string name;
    int solved, penalty;
};

bool before(const Team& a, const Team& b) {
    if (a.solved != b.solved) return a.solved > b.solved;
    if (a.penalty != b.penalty) return a.penalty < b.penalty;
    return a.name < b.name;
}

sort(teams.begin(), teams.end(), before);
```

Read it as a chain: decide on the first field that differs.

Two rules are required by the C++ reference. `before(a, a)` must be `false`. And if `a` comes before `b`, and `b` before `c`, then `a` must come before `c`. Together with a few related rules this is called a **strict weak ordering**. Breaking it, for instance by writing `<=`, is undefined behaviour and can crash.

A `pair<int,int>` already compares the first value, then the second. To sort by larger first and smaller second, store `{-solved, penalty}`.

## 4. The table, step by step
Teams: `ant 3 210`, `bee 4 300`, `cat 3 150`, `dog 3 150`.

![Four teams ranked by solved count, then penalty, then name, giving bee, cat, dog, ant.](../figures/02-03-custom-comparison.svg "Compare the next field only when the earlier ones are equal")

```text
bee vs ant     solved differs, 4 > 3          bee first
cat vs ant     solved equal, 150 < 210        cat first
cat vs dog     solved and penalty equal       "cat" < "dog"
final          bee, cat, dog, ant
```

The same ordering can be written inline as a **lambda**, a function without a name:

```cpp
sort(v.begin(), v.end(), [](int a, int b) {
    return abs(a) < abs(b);
});
```

This orders numbers by distance from zero. `-3` and `3` count as equal here, so their relative order is not defined.

Test a comparator on small pairs before trusting it. Call it on two records that differ only in the first field, then only in the second, then only in the third, and check that each call returns what the ranking rule says. Also call it on a record and itself, which must give `false`. Four lines of output catch a reversed sign much faster than reading a sorted list of fifty teams and looking for something odd.

## 5. Trade-offs and misconceptions
- **"Return `a <= b` to include ties."** It makes `before(a, a)` true and breaks the rule above.
- **"The comparator returns which is bigger."** It returns whether the first argument goes first.
- **"I need my own sorting algorithm for special orders."** You only need the comparator.
- **Trade-off:** the `{-solved, penalty}` trick is short and works for numbers. It cannot negate a string, and it is easy to misread later.

Pass large records as `const Team&` so each comparison does not copy them. A sort makes millions of comparisons.

## 6. Knowledge Check

1. With the comparator above, order `eel 4 300`, `bee 4 300` and `fox 5 999`.
2. A comparator returns `a.solved > b.solved` only. What can you say about the order of two teams with equal counts?
3. Why is `return a.penalty <= b.penalty;` wrong, even if it seems to work on the sample?

## 7. Micro-exercise

Read `n` dates as day, month, year, and print them from oldest to newest. Do it once with a comparator and once with a tuple built in the order that sorts correctly. A good answer says which order the tuple fields must have and shows the output for dates in different years.

## 8. Feedback and correction

Send both versions with `READY`. Your instructor will reverse one field's direction and ask for the change. If your comparator compares day first, test `31 1 2020` against `1 2 2019`.
