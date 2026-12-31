---
sidebar_label: "05 · Patterns from small cases"
mdx:
  format: md
---

# Lesson 05 — Ask the computer for the pattern

> **Chapter 04** · **Phase 1** · **Estimated time**: 20 min

## 1. A formula nobody gave
`n` players stand in a circle and every second one leaves until one remains. Dev must print the survivor for `n` up to `10^18`. Simulating that many steps is impossible. Where would a formula come from?

## 2. Why tabulate?
Some problems have a simple answer that is hard to see by thought alone. A slow program on small inputs prints a table, and the pattern is often visible in it.

This is experiment, not proof. It turns "I have no idea" into "I have a guess to check".

## 3. The routine
1. Write the slowest obviously correct solver.
2. Print `n` and the answer for `n = 1` to `30`.
3. Look at differences, parity, powers of two, repeats.
4. Guess a rule.
5. Check the rule against the solver up to a larger `n`.
6. Only then submit.

```cpp
int survivor(int n) {
    vector<int> p(n);
    for (int i = 0; i < n; i++) p[i] = i + 1;
    int at = 0;
    while (p.size() > 1) {
        at = (at + 1) % p.size();
        p.erase(p.begin() + at);
    }
    return p[0];
}
```

`%` wraps the position around the circle. After erasing, `at` already points to the next player.

## 4. Reading the table
![A table of circle sizes one to ten with survivors, restarting at one at each power of two.](../figures/04-05-patterns-from-small-cases.svg "The answer restarts at 1 at every power of two")

```text
n     1  2  3  4  5  6  7  8  9  10
ans   1  1  3  1  3  5  7  1  3  5
```

Observations, in the order a solver would notice them: all answers are odd. The answer returns to `1` at `n = 1, 2, 4, 8`, the powers of two. Between them it rises by `2`.

Guess: with `p` the largest power of two not above `n`, the answer is `2 * (n - p) + 1`.

Check `n = 10`: `p = 8`, so `2 * 2 + 1 = 5`. It matches. Then run the comparison for `n` up to `1000`.

```cpp
long long p = 1;
while (p * 2 <= n) p *= 2;
cout << 2 * (n - p) + 1 << '\n';
```

The loop runs about 60 times for `10^18`. The product `p * 2` stays below `2 * 10^18`, which fits in `long long`.

Why does a doubling pattern appear here? When the circle has a power of two players, one full pass removes every second player, the circle halves, and the same player is first again. That is a reason, not only an observation. When you can find such a reason for a guessed rule, your confidence rises far more than it would from another hundred matching rows. Look for it after the guess, and before you rely on the guess.

## 5. Trade-offs and misconceptions
- **"Ten rows prove it."** A rule can change at a larger size. Check far beyond the rows used to guess.
- **"If I see no pattern, the method failed."** Try another view: differences between rows, answers grouped by remainder, or in binary.
- **"Hard-code the table."** It only works if the limit is as small as the table.
- **Trade-off:** tabulating takes minutes of contest time. Use it when the problem is short to state, has one or two numbers as input, and asks for one number.

Keep the slow solver until the fast one is accepted. A wrong verdict then has a tool ready: compare them.

## 6. Knowledge Check

1. Using the rule, what is the answer for `n = 13`? Show `p`.
2. Which values of `n` below 40 give the answer `1`?
3. The rule matched for `n <= 10` only. Name one check to run before trusting it for `10^18`.

## 7. Micro-exercise

Write a slow solver that counts how many numbers from `1` to `n` have an odd number of divisors, print the table for `n = 1` to `30`, and guess a rule. A good answer states the rule and why those numbers are special.

## 8. Feedback and correction

Send your table and guess with `READY`. Your instructor will ask you to check the guess at a size you did not print. If your guess only fits the last rows, test it on the first ones.
