---
sidebar_label: "04 · When int is too small"
mdx:
  format: md
---

# Lesson 04 — The total came out negative

> **Chapter 00** · **Phase 1** · **Estimated time**: 20 min

## 1. A shop earns less than nothing

A stall sells `100,000` tickets at `50,000` paise each. Your program prints `705032704`. The true total is `5,000,000,000`. On another day, with other numbers, it prints a negative amount.

The formula is right. Where did the money go?

## 2. Why numbers have a size

A variable is a fixed number of **bits**, the 0s and 1s of memory. A fixed number of bits can hold only a fixed range of values.

| Type | Bits on contest judges | Largest value, roughly |
| --- | --- | --- |
| `int` | 32 | `2 * 10^9` |
| `long long` | 64 | `9 * 10^18` |

The exact largest `int` is `2,147,483,647`. A result beyond the range is called **overflow**. For signed types such as `int` and `long long`, overflow is undefined behaviour (Lesson 03). Often you see a wrapped, strange or negative number, but C++ does not promise even that.

## 3. Check the largest value before coding

Use the constraints. Plug the biggest allowed inputs into your formula and compare with the table.

```text
tickets <= 200,000       price <= 100,000
largest total = 2*10^5 * 10^5 = 2*10^10
int holds about 2*10^9    ->  too small
long long holds 9*10^18   ->  safe
```

Check every value you compute, including sums inside loops and values in the middle of a formula, not only the final answer.

There is one catch. C++ picks the type of a calculation from the values being combined, not from the variable that receives the result.

```cpp
int tickets = 100000, price = 50000;

long long a = tickets * price;       // wrong: int * int overflows first
long long b = 1LL * tickets * price; // right
```

`1LL` is the number one written as a `long long`. `1LL * tickets` is therefore a `long long`, and so is the next multiplication. Order matters: `tickets * price * 1LL` multiplies the two `int`s first and is still wrong.

## 4. Where the overflow happens

![The line long long a equals tickets times price computes in int and overflows before storing, while starting with 1LL computes in long long and gets 5000000000.](../figures/00-04-overflow.svg "The multiplication happens before the assignment")

A running sum has the same problem:

```text
values: 1,000,000,000 added three times

int sum        1000000000  ->  2000000000  ->  overflow
long long sum  1000000000  ->  2000000000  ->  3000000000
```

So declare the sum itself as `long long`:

```cpp
long long sum = 0;
for (int x : values) sum += x;
```

Each `x` is converted to `long long` before it is added, because `sum` is one side of the addition.

To catch overflow while testing, add `-fsanitize=undefined` to your compile command. For the ticket line it reports:

```text
runtime error: signed integer overflow: 100000 * 50000 cannot be represented in type 'int'
```

## 5. Trade-offs and misconceptions

- **"The answer variable is `long long`, so I am safe."** The type of each operation is decided by its two sides.
- **"The samples passed, so nothing overflows."** Samples are small. Overflow appears at the large limits.
- **"Use `long long` for everything."** It is a reasonable habit for sums and products. It costs twice the memory of `int`, which can matter for arrays with millions of items.

`long long` is not unlimited. A product of two values near `10^10` is near `10^20` and does not fit. Later Chapters show how to avoid building such numbers.

Decimal types such as `double` hold much larger values, but they round large integers. For exact counting, stay with integers.

## 6. Knowledge Check

1. `n <= 300,000` and each value is at most `10^6`. What is the largest sum, and which type do you need?
2. `int w = 60000, h = 60000; long long area = w * h;` Is `area` correct? Change one thing so that it is.
3. `long long r = a * b * 1LL;` with `a` and `b` both `int`. Why does the `1LL` not help?

## 7. Micro-exercise

Run it and see. Write a program that reads two integers into `int` variables and prints both `long long p = a * b;` and `long long q = 1LL * a * b;`. Feed it `3000 4000`, then `70000 70000`. Compile once with `-fsanitize=undefined`. A good answer lists all four printed numbers, the report line, and one sentence on why only one input shows a difference.

## 8. Feedback and correction

Send your numbers and sentence with `READY`. Your instructor will give you new limits and ask for the type of each variable. Show the multiplication of the maximum values each time, not a guess.
