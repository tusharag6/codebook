---
sidebar_label: "04 · Bounds and monotonic checks"
mdx:
  format: md
---

# Lesson 04 — Make the check trustworthy

> **Chapter 06** · **Phase 1** · **Estimated time**: 20 min

## 1. Off by one, or forever
Sami's answer search prints a number one too small on some inputs and hangs on others. The check function is right. The fault is in five lines of loop. How do you write them once and not think again?

## 2. Why a routine?
There are only two searches: the first yes (answers go no then yes), and the last yes (answers go yes then no). Mixing their lines is where almost all errors come from.

Decide which you have before writing the loop.

## 3. The two templates
First yes, used for "minimum time", "smallest capacity":

```cpp
while (lo < hi) {
    long long mid = lo + (hi - lo) / 2;     // down
    if (ok(mid)) hi = mid; else lo = mid + 1;
}
```

Last yes, used for "largest length":

```cpp
while (lo < hi) {
    long long mid = lo + (hi - lo + 1) / 2; // up
    if (ok(mid)) lo = mid; else hi = mid - 1;
}
```

Then choose bounds that you can defend:

- the answer is certainly inside `[lo, hi]`
- `ok` can be called on every value in the range without overflow or division by zero

## 4. Cards on a square board
Cards measure `3` by `2` and may not be turned. What is the side of the smallest square board that holds `10` of them? The check counts the cards that fit on a board of side `s`.

![Card counts on boards of side seven to eleven, nine being the first to hold ten cards.](../figures/06-04-bounds-and-monotonic-checks.svg "Know whether you want the first yes or the last yes")

```text
s = 12:  (12/3) * (12/2) = 4 * 6 = 24    yes
s = 8:    2 * 4 = 8                      no
s = 9:    3 * 4 = 12                     yes
answer 9
```

This is a first-yes search. Bounds: `lo = 1`, and `hi = 3 * 10 = 30`, the longer card side times the number of cards, since that board holds them all in one row.

With sides and card count up to `10^9`, `hi` is `10^18`. That fits in `long long`, but multiplying the two counts at `s = 10^18` does not. The check must stop before that product overflows, for example by comparing one count with `n` divided by the other.

## 5. Trade-offs and misconceptions
- **"Test the loop only on the sample."** Test `lo == hi`, an answer at `lo`, and an answer at `hi`.
- **"The check is obviously monotonic."** Say why. A larger board never holds fewer cards. If a larger value can turn a yes back into a no, binary search is wrong.
- **"Add `+1` until the sample passes."** Pick the template from the direction of the answers, then leave it alone.
- **Trade-off:** tight bounds save a few rounds and risk excluding the answer. Ten extra rounds cost nothing. A wrong bound costs the problem.

For decimal answers, run a fixed number of rounds, for example `for (int i = 0; i < 100; i++)`, instead of comparing `lo` with `hi`, since rounding may keep them apart.

## 6. Knowledge Check

1. "Smallest ship capacity that moves all crates in 5 days": which template, and what are sensible `lo` and `hi`?
2. With machines `2` and `5` and 7 pages, find the answer by testing values.
3. In the last-yes template, what happens at `lo = 7, hi = 8` if `mid` is rounded down and `ok(7)` is true?

## 7. Micro-exercise

Write an integer square root: the largest `x` with `x * x <= n`, for `n` up to `10^18`. Pick the template and a safe `hi`. A good answer explains why `hi = n` overflows in the check.

## 8. Feedback and correction

Send code and results for `n = 0, 1, 15, 16, 10^18` with `READY`. Your instructor will ask for the smallest `x` with `x * x >= n`. If you used `sqrt`, compare on the largest input.
