---
sidebar_label: "01 · Bytes and hex"
mdx:
  format: md
---

# Lesson 01 — The character you cannot see

> **Chapter 02** · **Phase 1** · **Estimated time**: 20 min

## 1. Two equal lines that are not equal

`door-07` reads its name from a small file. On your screen the file says `door 7`, and that is right. The program still answers `unknown door`. You compare the file with a working one, letter by letter. They look the same. Then you count the characters with `wc -c`. It gives 7 for the good file and 8 for the bad one. Something is in there that the screen does not show.

## 2. Why does the screen hide it?

A terminal turns numbers into pictures of letters. Some numbers have no picture. They mean "start a new line" or "move to the left". The screen obeys them, and you see nothing.

If you want to know what a file contains, you have to look at the numbers themselves. For that you need two ideas: how a computer stores a number, and how people write it down.

## 3. Bits, bytes, and a short way to write them

A **bit** is the smallest piece of memory. It is 0 or 1. Eight bits together make one **byte**, and a file is nothing more than a row of bytes.

In our usual numbers each place is worth 10 times the one to its right. In **binary** it is worth 2 times:

```text
place     128  64  32  16   8   4   2   1
bits        0   1   1   0   0   1   0   0
            64 + 32 + 4 = 100
```

Eight places give 2 × 2 × 2 × 2 × 2 × 2 × 2 × 2 = 256 patterns, so one byte holds a number from 0 to 255.

Binary is long and easy to misread. So people cut a byte into two halves of 4 bits. Each half has 16 patterns, and one digit is enough for it if you have 16 digits. This is **hexadecimal**, "hex" for short. The digits are 0 to 9, and then `a` to `f` for 10 to 15. Each place is worth 16 times the one to its right.

```text
bits      0110 0100
hex          6    4        6 × 16 + 4 = 100
```

A byte is always exactly two hex digits, from `00` to `ff`. In C and in most texts, `0x` in front marks a hex number: `0x64` is 100.

## 4. Look inside the file

`xxd` prints a file as bytes. Make both files yourself with `printf 'door 7\n' > good.txt` and `printf 'door 7\r\n' > bad.txt`. Here is the good file, then the bad one:

```text
$ xxd good.txt
00000000: 646f 6f72 2037 0a                        door 7.
$ xxd bad.txt
00000000: 646f 6f72 2037 0d0a                      door 7..
```

Each line has three parts:

1. **The offset**, how many bytes come before this line, in hex.
2. **Up to 16 bytes**, two hex digits each, written in pairs to make counting easier.
3. **The same bytes as text.** A dot stands for a byte that has no picture.

Letters are numbers too. An old table called **ASCII** gives each one its number: `d` is 100, which is `64`. A space is 32, or `20`, and the digit `7` is 55, or `37`.

![Two rows of byte boxes. The good file has 64 6f 6f 72 20 37 0a, with the letters d, o, o, r, space, 7 below and new line under the last box. The bad file has the same six bytes, then 0d and 0a.](../figures/02-01-hidden.svg "Seven bytes and eight bytes. The screen shows both rows as door 7.")

Now compare the ends. `0a` is 10, "new line". It ends every line on Linux. The bad file has `0d` before it, which is 13, "carriage return". Windows ends lines with both. Somebody edited the file on Windows, and the door is now called `door 7` plus one invisible character.

**The byte does not know what it is.** `64` is the letter `d`, the number 100, or a shade of grey in a photo. Only the program that reads it decides.

## 5. Trade-offs and misconceptions

A **text file** is a file whose bytes were meant as characters. Any other is called **binary**, although all files are made of bits. Text is easy to read and to repair. Binary is smaller, and the computer reads it faster: the number 4,000,000,000 needs 10 bytes as text and 4 as a number.

- **"Hex is another kind of data" is wrong.** `0x64`, `100` and `0110 0100` are one number, written in three ways. The memory holds bits.
- **`printf` can write both.** `%d` prints `100`, and `%x` prints `64`. `%02x` always uses two digits and fills with a zero: `0a` and not `a`.
- **A dot in the third column is ambiguous.** It can be a real dot, `2e`, or any byte without a picture. Look at the middle column.
- **`7` and 7 are different.** The character `7` is the byte 55. The number 7 is a byte that means "ring the bell".

**Limit.** `xxd` shows what is in a file. It does not tell you what the bytes were meant to be. For that you need the description of the format.

## 6. Knowledge Check

1. Write 45 in binary and in hex. Then write `0xb7` as an ordinary number, and show the sum.
2. `xxd` prints `00000010: 3432 0a` for the last line of a file. How many bytes does the file have? What does this line contain: the number 42, or something else?
3. A script copied from Windows starts with `#!/bin/sh`. Linux answers that there is no such program, although `/bin/sh` exists. Which name did Linux look for?

## 7. Micro-exercise

Make a file with your first name in it, using `printf '%s\n' … > name.txt`. **Before** you look, write the bytes you expect in hex. `man ascii` has the table, and in hex the small letters start with `a` at 61. Then check with `xxd`. Next, change one byte so that the first letter becomes a capital, by adding or taking away a number. A good answer shows your prediction, the real bytes, and the difference between a small and a capital letter in hex and in binary.

## 8. Feedback and correction

Send your bytes and answers with `READY`. The instructor will write four bytes in hex and ask for the word they spell. If you forgot the byte at the end of the line, count again with `wc -c`.
