---
sidebar_label: "05 · Byte order"
mdx:
  format: md
---

# Lesson 05 — 1,000 users or 3.9 billion

> **Chapter 02** · **Phase 1** · **Estimated time**: 20 min

## 1. The number that exploded

A server writes its number of users into a file, 4 bytes for one `uint32_t`. This evening it has 1,000 users. A small network box reads the file and reports 3,892,510,720 users. That is about half of all the people on earth. The file is not damaged. Both programs are correct, and each of them passed its tests.

## 2. Why can four bytes be read in two ways?

One byte holds numbers up to 255. A bigger number is cut into several bytes. When you write a number on paper, the big end comes first: in 1,000 the thousands stand on the left. Everybody agreed on that long ago.

Memory has no left and right. It has positions: 0, 1, 2, 3. Somebody had to decide which part of the number goes to position 0, and the makers of processors decided differently.

## 3. Little end first, or big end first

1,000 in hex is `3e8`. With four bytes that is `00 00 03 e8`. Each byte is worth 256 times the one to its right:

```text
00 × 16,777,216  +  00 × 65,536  +  03 × 256  +  e8 (232) × 1
                                 =  768       +  232           = 1,000
```

- **Little-endian**: the byte that is worth least goes first. In memory: `e8 03 00 00`. Your computer and nearly all phones work this way.
- **Big-endian**: the byte that is worth most goes first. In memory: `00 00 03 e8`. Some network devices do it, and the Internet's own protocols use this order. It is therefore also called **network byte order**.

Only the order of the **bytes** changes. The digits inside a byte stay as they are, and a single byte has no byte order at all.

## 4. Follow the four bytes

`fwrite` writes a piece of memory into a file, exactly as it lies there:

```c
#include <stdint.h>
#include <stdio.h>

int main(void)
{
    uint32_t users = 1000;
    fwrite(&users, sizeof users, 1, stdout);
    return 0;
}
```

`&users` means "the place where `users` lies", and `sizeof users` is its size, 4. The `1` says how many such pieces to write. The next Chapter explains the `&`.

```text
$ ./users | xxd
00000000: e803 0000                                ....
```

The box reads the same four bytes and takes the first as the most valuable:

```text
e8 (232) × 16,777,216  +  03 × 65,536  +  0  +  0
     3,892,314,112     +     196,608              =  3,892,510,720
```

![The number 1,000 as four bytes. The server puts e8, 03, 00, 00 at the positions 0 to 3. The network box gives the byte at position 0 the highest value and gets 3,892,510,720.](../figures/02-05-order.svg "Nothing was changed on the way. The two sides disagree about what position 0 is worth.")

**Take the bytes and build the number yourself.** If you know the order in the file, you can calculate the value without asking which processor you have. For a number of **two** bytes in little-endian order:

```c
unsigned value = bytes[0] + bytes[1] * 256u;
```

This line says what the file means. It gives the same result on every computer. The array should be `unsigned char`. You know from Lesson 03 what a negative byte would do to the sum.

You will often see the same thing written with bits: `bytes[1] << 8` moves the bits 8 places to the left, which multiplies by 256. And `|` puts two patterns together. Both ways are fine. Remember from Lesson 02 that a small type grows to an `int` in a calculation. A byte that is multiplied by a very large number can leave the range of `int`, and then you need an unsigned type before you multiply.

## 5. Trade-offs and misconceptions

Little-endian has a small advantage for the processor: the lowest byte is always at the same place, whatever the size of the number. Big-endian is easier for people who read dumps. Neither is better. What matters is that a format **states** its order. A photo in PNG format uses big-endian, and the sizes in a ZIP file are little-endian.

- **"`xxd` shows the bytes swapped" is wrong.** `xxd` shows them in the order in which they lie. Your memory is little-endian.
- **Text has no such problem in UTF-8.** It is a row of single bytes, and the rule fixes their order.
- **"I only use my own computer" is not enough.** Files travel, and your format may be read in ten years by a machine nobody has built yet.
- **Swapping bytes twice looks like a repair.** If a number is wrong in the output, find the side that breaks the format's rule. Do not add a swap in the middle.

**Limit.** Writing memory straight into a file, as `fwrite` did here, is convenient and ties the file to one kind of computer. Chapter 05 shows a second reason to avoid it.

## 6. Knowledge Check

1. Write 70,000 as four bytes in little-endian and in big-endian order.
2. A file contains `2c 01`. Which two numbers can this be? You know that it holds the weight of a letter in grams. Which order do you believe, and what would make you certain?
3. A program calculates the value from the bytes, as in section 4. A colleague suggests a test "for a big-endian computer". Is such a test needed? Give a reason.

## 7. Micro-exercise

Write a program that writes the numbers 1, 256 and 65,536 as `uint32_t` with `fwrite`, and look at the output with `xxd`. Predict the 12 bytes first. Then write 1 as a `uint64_t` and as a `uint16_t`, and predict again. A good answer shows predictions beside results, and explains why the byte `01` moves to another place for each of the first three numbers.

## 8. Feedback and correction

Send your bytes and answers with `READY`. The instructor will give you four bytes and an order and ask for the number. If you turned round the digits inside a byte, such as `8e` for `e8`, write the boxes down first and move only whole boxes.
