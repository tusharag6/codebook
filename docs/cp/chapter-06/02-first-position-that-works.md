---
sidebar_label: "02 · First position that works"
mdx:
  format: md
---

# Lesson 02 — Find the boundary

> **Chapter 06** · **Phase 1** · **Estimated time**: 20 min

## 1. Which copy did you find?
A sorted list of exam marks holds many equal values. Kiran needs how many students scored exactly `70`. A binary search finds one `70`, somewhere in the middle of the block. Where does the block start and end?

## 2. Why search for a boundary?
Ask a yes or no question of every position: "is this value at least `70`?" On a sorted list the answers are all **no**, then all **yes**. The interesting place is where they change.

A question whose answers change only once is **monotonic**.

## 3. The boundary loop
Find the first position where the answer is yes.

```cpp
int lo = 0, hi = n;              // n means "none"
while (lo < hi) {
    int mid = lo + (hi - lo) / 2;
    if (a[mid] >= x) hi = mid;   // mid may be the first
    else lo = mid + 1;           // mid is too small
}
// lo == hi is the first position with a[lo] >= x
```

`hi = mid` keeps `mid` as a candidate. Because `mid` rounds down, `mid < hi`, so the range still shrinks.

The library has this already:

```cpp
auto first = lower_bound(a.begin(), a.end(), x);   // first >= x
auto after = upper_bound(a.begin(), a.end(), x);   // first >  x
int count = after - first;
int position = first - a.begin();
```

These return **iterators**, places in the list. Subtracting two gives the distance between them.

## 4. Counting the seventies
Marks `55 60 70 70 70 82 90`.

![A sorted list of marks with yes or no answers for at least seventy and above seventy, giving positions two and five.](../figures/06-02-first-position-that-works.svg "The answers switch from no to yes exactly once")

```text
position     0   1   2   3   4   5   6
value        55  60  70  70  70  82  90
>= 70 ?      n   n   y   y   y   y   y     first yes: 2
>  70 ?      n   n   n   n   n   y   y     first yes: 5
count = 5 - 2 = 3
```

For `x = 75`, both boundaries are `5`, and the count is `0`. For `x = 100`, both are `7`, which is `n`: reading `a[7]` would be out of range, so check before using the position.

On a `set`, use the member function `s.lower_bound(x)`. The free function `lower_bound(s.begin(), s.end(), x)` works but takes `O(n)`.

Think of the two calls as two fences. `lower_bound` puts a fence before the first copy of `x`, and `upper_bound` puts one after the last copy. Everything between the fences equals `x`, everything left of the first is smaller, and everything right of the second is larger. If `x` is absent, both fences stand at the same spot, the place where `x` would go. Most counting questions on sorted data are a subtraction of two fence positions.

## 5. Trade-offs and misconceptions
- **"`lower_bound` returns the value `x`."** It returns the first value not smaller than `x`, which may be larger, or the end.
- **"The largest value below `x` needs another algorithm."** It is the one just before `lower_bound`, if there is one.
- **"Write the loop by hand every time."** Use the library on sorted data. Write the loop for conditions the library cannot express, which is Lesson 03.
- **Trade-off:** the library is short and correct. Its iterator arithmetic is easy to misread, so name the positions.

A loop that looks for the first yes must have answers that change once. If they flip back and forth, the result is meaningless.

## 6. Knowledge Check

1. For the marks above, where do `lower_bound` and `upper_bound` point for `x = 60`?
2. How do you find the largest mark below `70`, and what if there is none?
3. In the loop, why is `hi` initially `n` and not `n - 1`?

## 7. Micro-exercise

For a sorted list and several `x`, print how many values are in the range `[low, high]`. Use the two library calls. Test a range that contains nothing and one that contains everything. A good answer says which bound uses which call.

## 8. Feedback and correction

Send code and results with `READY`. Your instructor will ask for the closest value to `x`. If you read the end position, add the check.
