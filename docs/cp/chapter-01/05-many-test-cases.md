---
sidebar_label: "05 · Many test cases"
mdx:
  format: md
---

# Lesson 05 — Many cases, one clock

> **Chapter 01** · **Phase 1** · **Estimated time**: 15 min

## 1. Right answers, too slow
Gita's problem has up to `10,000` test cases, and each has a small list. The program is linear for each case, yet it times out. At the top of each case it clears an array of size `200,000`. Why does that matter?

## 2. Why do test cases hide cost?
Chapter 00 read `t` test cases in a loop. The time limit covers **all of them together**, not each one.

So statements often add: the sum of `n` over all test cases does not exceed `200,000`. This caps your total work, as long as the work for each case depends on its own `n`.

## 3. Count the whole run
Total time is the sum over cases. Work proportional to `n` adds up to the sum of `n`. Work proportional to the **maximum** size is paid `t` times.

```cpp
int freq[200001];
while (t--) {
    int n;
    cin >> n;
    memset(freq, 0, sizeof freq);   // pays 200,001 every case
    // ... use values 1..n
}
```

`memset` sets every byte of a block of memory, here the whole array. The repair is to size the storage by this case:

```cpp
while (t--) {
    int n;
    cin >> n;
    vector<int> freq(n + 1, 0);     // pays n + 1
    // ... use values 1..n
}
```

## 4. The same input, both ways
`t = 10,000` cases, each with `n = 20`, so the sum of `n` is `200,000`.

![Clearing a two hundred thousand entry array in ten thousand cases costs two billion writes, while sizing by n costs about two hundred thousand.](../figures/01-05-many-test-cases.svg "Pay for the size of this case, not the largest possible case")

```text
clearing the fixed array   10,000 * 200,001 = 2 * 10^9 writes
sizing by n                10,000 * 21      = 210,000 writes
```

The first is about 20 seconds by the rule of thumb, a **theoretical estimate**. The second is instant. The solving code did not change.

The same trap appears with a sieve or table built inside the loop. If the table does not depend on the case, build it **once** before the loop, and only read it inside.

A second, separate problem with many cases is **leftover state**: a counter or vector declared outside the loop keeps values from the previous case. The sign is a program that is right on the first case and wrong later. Declare per-case variables inside the loop, and both problems go away.

## 5. Trade-offs and misconceptions
- **"Creating a vector each time is wasteful."** It costs the size of the case, which you are already paying to read.
- **"The sum limit lets me do `n^2` per case."** `n^2` summed over cases can still reach `4 * 10^10` if one case holds all `200,000` items.
- **"If `t` is small this does not matter."** True. With `t <= 10`, clearing `200,000` entries is 2 million writes. Check the numbers, not the habit.
- **Trade-off:** one large global array that you clear only where you wrote is fastest, but it is easy to forget a position. Prefer the local vector until a measurement says otherwise.

Watch also for values that are not bounded by `n`. If values go up to `10^9`, no array can be indexed by them. Chapter 02 shows `map`.

## 6. Knowledge Check

1. `t = 1,000`, and each case clears an array of `10^6`. How many writes is that, and does it fit in one second?
2. The sum of `n` is at most `5,000`. Is an `O(n^2)` solution per case acceptable? Consider the worst split into cases.
3. A program prints correct answers for the first case only. Name the most likely cause and where the declaration should be.

## 7. Micro-exercise

Write two programs that read `t` cases and print each case's sum, one of which also clears a `10^6` array per case. Generate a file with `t = 5000` and `n = 1`, run both with `time`, and report both **measured results**. A good answer also says how many writes the slow one made.

## 8. Feedback and correction

Send both times with `READY`. Your instructor will move a declaration in your program and ask what breaks. If the two times look equal, print something from the array so the compiler cannot drop the clearing.
