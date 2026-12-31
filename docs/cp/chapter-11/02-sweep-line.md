---
sidebar_label: "02 · Sweep line"
mdx:
  format: md
---

# Lesson 02 — Walk through time

> **Chapter 11** · **Phase 1** · **Estimated time**: 25 min

## 1. The busiest minute
A restaurant has `200,000` customers, each with an arrival and a leaving time up to `10^9`. Abe needs the most people present at once. An array indexed by minute would be a billion entries. Only the moments when something changes matter. How are they processed?

## 2. Why events?
The count changes only at arrivals and departures, so there are `2n` interesting moments. A **sweep line** processes such **events** in order of time, keeping a running state.

It is the difference array of Chapter 05 for coordinates too large to index.

## 3. Events and sorting
```cpp
vector<pair<int,int>> ev;          // (time, change)
for (int i = 0; i < n; i++) {
    int a, b;
    cin >> a >> b;
    ev.push_back({a, +1});
    ev.push_back({b, -1});
}
sort(ev.begin(), ev.end());
int now = 0, best = 0;
for (auto& [t, d] : ev) {
    now += d;
    best = max(best, now);
}
```

Cost `O(n log n)`.

**Ties need a decision.** Pairs sort by time, then by change, so at equal times `-1` comes before `+1`: someone leaving at `10` is gone before someone arriving at `10`. If the statement counts both as present, process arrivals first.

## 4. Four guests
Intervals `(1, 5)`, `(2, 8)`, `(5, 9)`, `(6, 7)`.

![Eight arrival and leaving events in time order with a running count peaking at three.](../figures/11-02-sweep-line.svg "Only arrivals and departures can change the count")

```text
time    1   2   5   5   6   7   8   9
change +1  +1  -1  +1  +1  -1  -1  -1
now     1   2   1   2   3   2   1   0
```

The maximum is `3`, between minutes 6 and 7.

Other questions fit the same loop:

- Total time with at least one guest: while `now > 0`, add the gap from the previous event.
- Each person's wait or room: keep a priority queue of busy rooms by end time (Lesson 01) and reuse the earliest if it is free.
- Number of overlapping pairs: on each arrival, add `now` before increasing it.

Compare with the slow method for checking. For every guest, count how many intervals contain their arrival moment, and take the largest count. The busiest moment always begins at some arrival, so this finds the same maximum in `O(n^2)` steps. It is too slow for `200,000` guests and perfect as the brute force of a stress test from Chapter 03, especially on tiny times such as 1 to 5, where many arrivals and departures coincide and tie mistakes show up at once.

For touching intervals, write the tie rule as a comment next to the sort so that it is not changed by accident.

## 5. Trade-offs and misconceptions
- **"Sort by start time only."** Ends must be events too.
- **"Ties do not matter."** They change the answer exactly when intervals touch.
- **"Use a map from time to change."** It works: add changes into the map and walk it. It merges equal times, which hides the tie order, so use it only when net change is what you need.
- **Trade-off:** sorting events is simple and handles huge coordinates. A difference array is faster when coordinates are small.

State the invariant: after processing all events up to time `t`, `now` is the number of people present just after `t`.

## 6. Knowledge Check

1. Two guests are `(1, 4)` and `(4, 6)`. What maximum does the code give, and what if arrivals went first?
2. For the four guests, how long is at least one person present?
3. Why is a difference array unsuitable here?

## 7. Micro-exercise

Given meeting intervals, print the fewest rooms needed and check it against the busiest moment from the sweep. Test with touching meetings. A good answer shows they agree and states your tie rule.

## 8. Feedback and correction

Send code and tests with `READY`. Your instructor will ask which room each meeting uses. If your two numbers differ on touching meetings, compare the tie rules.
