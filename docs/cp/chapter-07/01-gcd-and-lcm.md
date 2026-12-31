---
sidebar_label: "01 · GCD and LCM"
mdx:
  format: md
---

# Lesson 01 — The largest common step

> **Chapter 07** · **Phase 1** · **Estimated time**: 20 min

## 1. Two bus timetables
Bus A leaves every `12` minutes and bus B every `18`. Both leave at 08:00. Farah must say when they next leave together, and then the same for periods near `10^9`. Listing departure times works for 12 and 18. What works for the large case?

## 2. Why the gcd?
The **greatest common divisor**, `gcd(a, b)`, is the largest number that divides both with no remainder. The **least common multiple**, `lcm(a, b)`, is the smallest positive number both divide. The buses meet every `lcm(12, 18) = 36` minutes.

The two are linked: `lcm(a, b) = a / gcd(a, b) * b`.

## 3. Euclid's method
Any number dividing `a` and `b` also divides `a - b`, and so divides the remainder `a % b`. So the pair can be shrunk without changing the gcd:

```cpp
long long gcd2(long long a, long long b) {
    while (b != 0) {
        long long r = a % b;
        a = b;
        b = r;
    }
    return a;
}
```

The numbers at least halve every two rounds, so it takes `O(log(min(a, b)))` rounds, under 100 even for `10^18`. C++ already provides `std::gcd` and `std::lcm` in `<numeric>`.

It assumes non-negative values. `gcd(a, 0)` is `a`.

## 4. The trace
![Euclid's method on forty eight and eighteen, replacing the pair until the remainder is zero, leaving six.](../figures/07-01-gcd-and-lcm.svg "Replace the pair by the smaller number and the remainder")

```text
a     b     a % b
48    18    12
18    12    6
12    6     0
6     0     stop, gcd = 6
```

Then `lcm(48, 18) = 48 / 6 * 18 = 144`.

The order of that formula matters. `a * b / g` computes `a * b` first, which for `a = b = 10^10` passes `long long`, even though the answer, `10^10`, fits. Divide first: `a / g * b`. The division is exact because `g` divides `a`.

For many numbers, fold them one at a time: `g = gcd(g, x)` starting from `0`. The gcd can only stay or fall, so you may stop once it is `1`. The lcm can only stay or rise, and it grows very fast, so check the limit after each step.

Where it appears: the largest square tile that exactly covers a `48` by `18` floor has side `6`, and `8` tiles by `3` tiles cover it.

## 5. Trade-offs and misconceptions
- **"lcm is `a * b`."** Only when the gcd is `1`. Such numbers are called **coprime**.
- **"Try every divisor from `min(a,b)` down."** It works and takes up to `10^9` steps.
- **"`a % b` is the same for negative numbers."** In C++ the remainder takes the sign of `a`. Make values positive first.
- **Trade-off:** `std::gcd` is correct and short. Write your own only to learn it, or when you need extra values from the loop.

To reduce a fraction `a/b`, divide both by their gcd. This also lets you compare directions of points without decimals: `(4, 6)` and `(6, 9)` both reduce to `(2, 3)`.

A repeating pattern of length `a` and another of length `b` line up again after `lcm(a, b)` positions, which often bounds how far a simulation must run.

## 6. Knowledge Check

1. Trace the method for `gcd(100, 35)` and give the lcm.
2. Three lights flash every `4`, `6` and `10` seconds. After how long do all three flash together?
3. Give values where `a * b / g` overflows `long long` but `a / g * b` does not.

## 7. Micro-exercise

Count the grid points strictly between `(0,0)` and `(a,b)` that lie on the straight segment joining them. Work three examples by hand, guess the rule using gcd, then check it with a loop for small values. A good answer states the rule and your three cases.

## 8. Feedback and correction

Send the rule with `READY`. Your instructor will move the start point. If your loop used decimals, rewrite the test with integers only.
