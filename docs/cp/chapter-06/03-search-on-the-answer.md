---
sidebar_label: "03 · Search on the answer"
mdx:
  format: md
---

# Lesson 03 — Guess the answer and check it

> **Chapter 06** · **Phase 1** · **Estimated time**: 25 min

## 1. Cutting ribbons
A shop has ribbons of lengths `8, 5, 13` metres and needs `6` pieces of equal length, whole metres. How long can each piece be? There is no list to search. Yet binary search solves it for `200,000` ribbons of up to `10^9`. What is being searched?

## 2. Why search the answer?
Finding the best length directly is awkward. Checking one length is easy: count the pieces.

If length `L` works, then every shorter length works too. So the answers, over `L = 1, 2, 3, ...`, are **yes** up to some point and **no** after. Search for that point.

## 3. The two parts
The check:

```cpp
bool enough(const vector<long long>& r, long long len, long long need) {
    long long pieces = 0;
    for (long long x : r) {
        pieces += x / len;
        if (pieces >= need) return true;   // stop early
    }
    return false;
}
```

The search for the **last** yes:

```cpp
long long lo = 0, hi = 1000000000;        // lo is always possible
while (lo < hi) {
    long long mid = lo + (hi - lo + 1) / 2;  // round up
    if (enough(r, mid, need)) lo = mid;
    else hi = mid - 1;
}
```

`lo = mid` needs the middle rounded **up**. Rounded down, `lo = 4, hi = 5` would give `mid = 4` forever.

## 4. Six pieces from three ribbons
![Lengths one to five tested for six pieces, yes for one to four and no for five.](../figures/06-03-search-on-the-answer.svg "Search the answers where yes turns into no")

```text
length   8   5   13   pieces   enough for 6?
1        8   5   13   26       yes
2        4   2   6    12       yes
3        2   1   4    7        yes
4        2   1   3    6        yes
5        1   1   2    4        no
```

The answer is `4`. With `hi = 10^9` the search takes about 30 checks, each a pass over the ribbons: `30 * 200,000 = 6 * 10^6` steps.

The early return also prevents overflow. With `len = 1`, the total could reach `2 * 10^14`, fine here, but in problems with larger counts the sum can pass `long long` if you never stop.

Separate the two parts when you write and test them. First run the check alone with lengths you can verify by hand, such as `1`, the largest ribbon, and one in between. Only then add the search. If the final answer is wrong, this tells you which half to blame. It also shows the cost: the check is a single pass, and the search calls it about thirty times, so a slow check is multiplied by thirty.

## 5. Trade-offs and misconceptions
- **"Binary search needs an array."** It needs a question whose answers change once.
- **"Set `hi` to something huge to be safe."** Derive it: no piece can be longer than the longest ribbon. A huge `hi` can overflow inside the check.
- **"If length 0 is tested, fine."** It divides by zero. Here `mid` is at least `1` because of rounding up.
- **Trade-off:** a formula, when one exists, is faster. Here sharing the total does not give it, because leftovers on one ribbon cannot join another.

Signals in a statement: "the largest length such that", "the minimum time to produce", "can you do it with at most k".

## 6. Knowledge Check

1. For ribbons `10, 10` and need `3`, what is the answer? Show the pieces for your length and the next.
2. If the shop needs `100` pieces from `8, 5, 13`, what does the code return?
3. Explain why "if `L` works then `L - 1` works" is true here.

## 7. Micro-exercise

`k` workers paint boards in order of arrival, each worker taking one hour per unit of length, and any worker may paint any whole board. For boards `4, 4, 4` and 2 workers, work out the answer to "can it be done in T hours" for `T = 4, 8, 12`. A good answer describes the check you would write.

## 8. Feedback and correction

Send your three checks with `READY`. Your instructor will ask for your bounds. If you cannot say why the answers change once, do not code yet.
