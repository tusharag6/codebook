---
sidebar_label: "05 · Searching decimals"
mdx:
  format: md
---

# Lesson 05 — When the answer is not whole

> **Chapter 06** · **Phase 1** · **Estimated time**: 15 min

## 1. The length is 3.25
Ropes of `8, 5, 13` metres must give `7` equal pieces, and now any length is allowed, not only whole metres. The best is `3.25`. There is no "next integer" to step to. Does binary search still work?

## 2. Why it still works
The answers are still yes up to a point and no after. Only the stopping rule changes: instead of narrowing to one integer, narrow until the range is small enough for the precision asked.

A `double` is C++'s usual decimal type, with about 15 to 16 correct digits. It cannot store most fractions exactly.

## 3. A fixed number of rounds
```cpp
double lo = 0, hi = 1e9;
for (int i = 0; i < 100; i++) {
    double mid = (lo + hi) / 2;
    if (enough(mid)) lo = mid;
    else hi = mid;
}
cout << fixed << setprecision(6) << lo << '\n';
```

Each round halves the range. Starting at `10^9`, after 60 rounds the width is about `10^-9`. 100 rounds is a safe habit and costs little.

`fixed << setprecision(6)` prints six digits after the point. It needs `#include <iomanip>`.

The check counts pieces with `floor(x / len)`, the whole number of pieces.

## 4. The ropes
![Four rounds of bisection for seven rope pieces, where only a mid of three and a quarter is enough.](../figures/06-05-searching-decimals.svg "Stop after a fixed number of rounds, not at a tiny width")

```text
lo     hi     mid    pieces           enough?
0      13     6.5    1+0+2 = 3        no
0      6.5    3.25   2+1+4 = 7        yes
3.25   6.5    4.875  1+1+2 = 4        no
3.25   4.875  4.0625 1+1+3 = 5        no
```

The second round happens to hit the best length, `13 / 4`, exactly. The search cannot know that, so later rounds keep closing on it from above.

Why not `while (hi - lo > 1e-9)`? When numbers are large, two neighbouring `double` values can be further apart than `10^-9`. Then `mid` equals `lo` or `hi`, the width never shrinks, and the loop never ends. A fixed count cannot hang.

The statement usually allows an error such as `10^-6`, meaning any output that close is accepted.

Printing matters as much as searching. A statement that allows an error of `10^-6` compares your number with the true one, so print at least that many digits after the point, and a few more are harmless. Very large answers need care the other way: around `10^12`, a `double` keeps only about three or four correct digits after the point. If the required precision is finer than that, look for an integer formulation instead of adding rounds to the loop.

## 5. Trade-offs and misconceptions
- **"`double` comparisons with `==` are fine."** `0.1 + 0.2 == 0.3` is false. Compare with a tolerance.
- **"Always search decimals."** If the answer is whole in another unit, use integers: cents instead of euros.
- **"Print with `cout << x`."** The default shows six significant digits, which loses precision for large values.
- **Trade-off:** more rounds buy precision at the cost of time, and beyond about 100 nothing improves because the type has no more digits.

Check a result by putting it back into the problem. Ropes cut at `3.25` give 2, 1 and 4 pieces, seven in all. At `3.26` the longest rope gives only 3, so the total drops to six. A boundary like this is where rounding errors matter, which is why a judge accepts any answer close enough instead of demanding every digit.

## 6. Knowledge Check

1. Starting with width `1,000`, about how many rounds bring it below `10^-6`?
2. In the ropes trace, what is the next `mid` after the last row, and is it enough?
3. Why can a `while` loop on the width fail to finish for values near `10^18`?

## 7. Micro-exercise

Compute the square root of `2` by binary search, print 9 digits, and compare with `sqrt(2.0)`. A good answer shows both and the number of rounds used.

## 8. Feedback and correction

Send both outputs with `READY`. Your instructor will ask for the cube root of a negative number and what bounds you pick. If your loop never ended, replace the condition with a count.
