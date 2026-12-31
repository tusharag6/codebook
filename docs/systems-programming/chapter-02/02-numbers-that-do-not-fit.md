---
sidebar_label: "02 · Numbers that do not fit"
mdx:
  format: md
---

# Lesson 02 — Visitor number 256

> **Chapter 02** · **Phase 1** · **Estimated time**: 20 min

## 1. The empty museum

A museum counts its visitors, and `door-07` reports the total. On a busy Saturday the counter climbs: 253, 254, 255. Then it says 0. The museum's software sees "0 visitors" and switches off the lights. About 250 people stand in the dark, and nothing is broken. The program did exactly what it was told.

## 2. Why can a counter run out?

On paper a number grows to the left as far as you like. In memory it cannot. You choose a size when you write the program, and the neighbours are already in use. The museum's counter was one byte, because "we never have more than 200 guests".

You saw in Lesson 01 that a byte has 256 patterns, and 0 is one of them. So the largest number is 255. The question is what happens at the next step.

## 3. Sizes, and what happens at the edge

C has several types for whole numbers. On your computer:

| Type | Bytes | Smallest | Largest |
| --- | ---: | ---: | ---: |
| `char` | 1 | −128 | 127 |
| `short` | 2 | −32,768 | 32,767 |
| `int` | 4 | −2,147,483,648 | 2,147,483,647 |
| `long` | 8 | about −9.2 × 10¹⁸ | about 9.2 × 10¹⁸ |

These sizes are not the same everywhere. On Windows a `long` has 4 bytes. If the size matters, use names that say it, from `<stdint.h>`: `uint8_t`, `int32_t`, `uint64_t` and so on. The number is the size in **bits**. The `u` stands for **unsigned**, which means "never negative". An unsigned type uses all its patterns from 0 upwards, so a `uint8_t` goes from 0 to 255.

Going past the edge is called **overflow**, and C treats the two families differently:

- **Unsigned numbers wrap around.** After 255 comes 0, like a car's distance counter. The rule is exact: the result is what remains after you subtract 256 as often as possible.
- **Signed numbers have no rule.** Overflow in an `int` is undefined behaviour, which you know from Chapter 01.

## 4. Watch both edges

```c
#include <stdint.h>
#include <stdio.h>

int main(void)
{
    uint8_t visitors = 254;
    for (int i = 0; i < 4; i++) {
        printf("%d\n", visitors);
        visitors = visitors + 1;
    }
    int big = 2147483647;
    big = big + 1;
    printf("%d\n", big);
    return 0;
}
```

```text
254
255
0
1
-2147483648
```

The first four lines are certain on every computer. The last line is only what happened here. Build with the sanitizers from Chapter 01, Lesson 03, and they stop you:

```text
size.c:12:9: runtime error: signed integer overflow: 2147483647 + 1 cannot be represented in type 'int'
```

![A circle for the one-byte counter: 253, 254, 255 and then back to 0, 1, 2. Beside it a straight line for int that ends at 2,147,483,647, with a question mark behind the end.](../figures/02-02-overflow.svg "Unsigned numbers go round in a circle. Behind the last int there is no rule.")

**When would it happen?** You can calculate that. A counter grows by 50 per second:

```text
uint8_t      256 / 50 per second  =  about 5 seconds
uint16_t  65,536 / 50 per second  =  about 22 minutes
uint32_t   4,294,967,296 / 50     =  about 994 days
```

These are **theoretical estimates** for a steady rate. The last one is the dangerous kind. It survives every test and fails after almost three years.

**Small types grow while you calculate.** Before C adds two small numbers, it turns both into `int`. So `visitors + 1` really is 256. The value is cut only when you store it back into one byte. This also means that a multiplication of two small values happens in `int`, and can overflow there. If you need more room, say so before the calculation: `(uint32_t)width * height`. The word in brackets is a **cast**. It converts the value to that type first.

## 5. Trade-offs and misconceptions

Bigger types cost memory. For one counter that is nothing. For 500 million measurements, 8 bytes instead of 2 are 4 GB instead of 1 GB. So the choice is worth a thought: what is the largest value that can ever occur, and what happens if I am wrong?

- **"I will notice an overflow" is wrong.** There is no message. The program continues with a wrong number.
- **"Unsigned is safer because it has a rule" is half true.** `5u - 6u` gives 4,294,967,295. The `u` marks an unsigned number. A loop that counts down to 0 with `i >= 0` never ends if `i` is unsigned.
- **Checking afterwards is too late for signed numbers.** Test before you add. If `b` is not negative, `a > INT_MAX - b` says that the sum will not fit. `INT_MAX` comes from `<limits.h>`.
- **`%d` prints an `int`.** For `long` use `%ld`, for unsigned numbers `%u`. The compiler warns about a mismatch.

**Limit.** The table describes your computer. The C standard promises only minimum sizes, such as at least 16 bits for an `int`.

## 6. Knowledge Check

1. A `uint8_t` holds 250. What does it hold after `x = x + 10`? And after `x = x - 251`, starting again from 250? Show the calculation.
2. A program measures how long the computer has been running, in thousandths of a second, in a `uint32_t`. After how many days does it return to 0? Name one line of code that would then go wrong.
3. Somebody computes the average of two `int` values with `(a + b) / 2`. Both are positive. For which values does it fail, and how can you rewrite it so that no step overflows?

## 7. Micro-exercise

Write a program that finds the largest `uint16_t` by adding 1 until the number gets smaller. Print the last value before the drop and count the steps. Then try the same with an `int`, first normally and then with `-O2`, and last with the sanitizers. Stop it with Ctrl+C if it does not end. A good answer reports all runs, and explains why the first program is allowed to work this way and the second one is not.

## 8. Feedback and correction

Send your runs and answers with `READY`. The instructor will give you a counter with a rate and ask for the day on which it fails. If your answer to question 1 is 260, write down how many patterns eight bits have and count on from 255.
