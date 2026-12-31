---
sidebar_label: "03 · Difference array"
mdx:
  format: md
---

# Lesson 03 — Many updates, one pass

> **Chapter 05** · **Phase 1** · **Estimated time**: 20 min

## 1. A thousand bonuses
A company has `200,000` employees in a line and `200,000` orders of the form "add `v` to everyone from `l` to `r`". Only the final salaries are printed. Applying each order person by person takes `4 * 10^10` steps. But nobody looks at the salaries in between. Does that help?

## 2. Why record only the edges?
An order changes the value at two places relative to the neighbour on the left: it goes up by `v` at `l` and back down after `r`.

A **difference array** stores those changes. A prefix sum at the end turns changes back into values.

## 3. The two marks
```cpp
vector<long long> d(n + 2, 0);
while (q--) {
    int l, r;
    long long v;
    cin >> l >> r >> v;
    d[l] += v;          // starts here
    d[r + 1] -= v;      // stops after r
}
long long run = 0;
for (int i = 1; i <= n; i++) {
    run += d[i];
    cout << a[i] + run << ' ';
}
```

`run` is the total bonus that is active at position `i`. The array has `n + 2` slots so that `r + 1 = n + 1` is still inside it.

Each order is `O(1)`, the final pass `O(n)`, so `O(n + q)`.

It is the reverse of Lesson 01. Prefix sums make queries fast on fixed data. Difference arrays make updates fast when all queries come afterwards.

## 4. Three orders
Six positions, starting at zero. Orders: `(2, 4, +5)`, `(3, 6, +2)`, `(1, 3, -1)`.

![Three range additions marked at their ends, then summed left to right into final values minus one, four, six, seven, two, two.](../figures/05-03-difference-array.svg "Mark where a change starts and stops, then sum once")

```text
pos      1    2    3    4    5    6    7
after 1       5              -5
after 2       5    2         -5        -2
after 3  -1   5    2    1    -5        -2
run      -1   4    6    7    2    2    0
```

Check position 3: it is inside all three orders, `5 + 2 - 1 = 6`. Position 7 is outside the data, and the run there returns to `0`, which is a useful self check.

The same trick counts overlaps. For each interval add `1` at its start and `-1` after its end: the running value is how many intervals cover each point, and its maximum is the busiest point.

Why does this work? Reading left to right, the value at a position differs from the one before it only if some order starts here or stopped just before here. All other positions inherit the previous value. So the changes are few, two per order, while the affected positions may be hundreds of thousands. Storing changes is cheaper whenever updates cover long ranges. If every order covered a single position, there would be nothing to save.

## 5. Trade-offs and misconceptions
- **"I can read a value between updates."** Not without running the pass again. If queries and updates mix, you need a structure from a later Module.
- **"Subtract at `r`."** That removes the bonus from position `r` itself. Subtract at `r + 1`.
- **"Times up to `10^9` can index an array."** They cannot. Store the marks in a `map`, or sort the events (Chapter 11).
- **Trade-off:** very cheap updates, but values exist only after the final pass.

Sizes: up to `200,000` orders of `10^9` give `2 * 10^14`, so use `long long`.

## 6. Knowledge Check

1. With six positions, what do the orders `(1, 6, +3)` and `(6, 6, -3)` leave at positions 5 and 6?
2. Which two entries does the order `(4, 4, +10)` change?
3. Guests arrive and leave at times up to 100. How would you find the busiest minute?

## 7. Micro-exercise

Given `n` shifts as start and end hours from 0 to 23, both included, print the number of workers at each hour. Use a difference array and include a shift ending at 23. A good answer says why the array needs 25 slots.

## 8. Feedback and correction

Send code and output with `READY`. Your instructor will ask about shifts that pass midnight. If hour 23 is wrong, check where you subtract.
