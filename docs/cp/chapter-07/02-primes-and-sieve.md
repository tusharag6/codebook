---
sidebar_label: "02 · Primes and sieve"
mdx:
  format: md
---

# Lesson 02 — Which numbers are prime?

> **Chapter 07** · **Phase 1** · **Estimated time**: 25 min

## 1. Two hundred thousand questions
A problem asks, `200,000` times, whether a number up to `10^6` is prime. Hari tests divisors for each. Another problem gives one number up to `10^12`. The same code fits one of these and wastes time on the other. Which needs what?

## 2. Why two methods?
A **prime** has exactly two divisors, `1` and itself. `1` is not prime.

For one number, test divisors. For many small numbers, compute the answer for all of them at once, in advance.

## 3. Trial division and the sieve
Divisors come in pairs, `d` and `n / d`, and the smaller one is at most the square root of `n`:

```cpp
bool isPrime(long long n) {
    if (n < 2) return false;
    for (long long d = 2; d * d <= n; d++)
        if (n % d == 0) return false;
    return true;
}
```

For `10^12` that is at most `10^6` steps.

The **sieve of Eratosthenes** marks multiples instead:

```cpp
vector<bool> prime(N + 1, true);
prime[0] = prime[1] = false;
for (int p = 2; (long long)p * p <= N; p++)
    if (prime[p])
        for (int m = p * p; m <= N; m += p)
            prime[m] = false;
```

It costs about `O(N log log N)`, close to linear. Marking starts at `p * p` because smaller multiples were marked by smaller primes.

## 4. Sieving up to 30
![Numbers two to fifteen with composite ones crossed out by multiples of two and three, leaving primes.](../figures/07-02-primes-and-sieve.svg "Cross out multiples and what survives is prime")

```text
p = 2 marks  4 6 8 10 ... 30
p = 3 marks  9 15 21 27 (and others already marked)
p = 5 marks  25
p = 7: 49 > 30, stop
primes: 2 3 5 7 11 13 17 19 23 29
```

**Factorisation** writes a number as a product of primes: `360 = 2^3 * 3^2 * 5`. Trial division finds it by dividing out each `d` while it fits; what remains above `1` at the end is itself a prime.

The number of divisors follows: add one to each exponent and multiply. For `360`: `(3+1)(2+1)(1+1) = 24`. Each divisor chooses how many of each prime to take.

For many factorisations, make the sieve store the **smallest prime** of each number; then each number splits in `O(log n)` steps.

Follow trial-division factorisation on `360`. Divide by `2` while it fits: `180, 90, 45`. Then by `3` while it fits: `15, 5`. The next candidate is `4`, and `4 * 4 = 16` is already larger than the remaining `5`, so the loop stops and `5` is taken as the last prime. The loop bound shrinks as the number shrinks, which is why composite numbers with small factors finish very quickly. A large prime is the slowest input.

## 5. Trade-offs and misconceptions
- **"Test divisors up to `n`."** Up to the square root is enough and far faster.
- **"Sieve up to `10^12`."** The memory does not exist. Sieve up to the square root and use those primes.
- **"`d * d` cannot overflow."** With `int d` and `n` near `2 * 10^9` it can. Use `long long`.
- **Trade-off:** a sieve to `10^7` uses a few megabytes and pays off only with many queries.

Counting divisors of **every** number up to `N` is a different loop: for each `d`, add one to each multiple of `d`. That is about `N log N`, because `N/1 + N/2 + ... + N/N` grows that way.

## 6. Knowledge Check

1. Which divisors does `isPrime(49)` try, and where does it stop?
2. Factorise `84` and give its number of divisors.
3. Why is it safe to start crossing out multiples of `7` at `49`?

## 7. Micro-exercise

Print all primes between `L` and `R` with `R - L <= 100` and `R <= 10^12`, using trial division, and time it for `R = 10^12`. A good answer estimates the step count first and compares with the **measured result**.

## 8. Feedback and correction

Send estimate and time with `READY`. Your instructor will widen the range to `10^6` numbers and ask what you change. If you sieved from 0, compute the memory it needs.
