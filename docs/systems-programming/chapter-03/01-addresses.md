---
sidebar_label: "01 · Addresses"
mdx:
  format: md
---

# Lesson 01 — The door that closed at six

> **Chapter 03** · **Phase 1** · **Estimated time**: 20 min

## 1. Half past ten, says the settings file

The settings of `door-07` say that it closes at 22:30. At 18:00 it locks, with a choir inside. Tomas wrote the function that reads the settings. Its two lines `hour = 22;` and `minute = 30;` were executed, and Tomas has a photo of the debug output to prove it. But the program goes on with 18:00, as if the function had never been called.

## 2. Why did the change disappear?

Here is the program, shortened. The function should change two variables that belong to `main`:

```c
#include <stdio.h>

void read_closing(int hour, int minute)
{
    hour = 22;
    minute = 30;
}

int main(void)
{
    int hour = 18, minute = 0;
    read_closing(hour, minute);
    printf("closing at %02d:%02d\n", hour, minute);
    return 0;
}
```

It prints `closing at 18:00`. A function receives **copies** of the values. The function changed its own `hour` and its own `minute`. Then it ended, and both copies were gone. The names are the same, but they stand for different places in memory.

`return` can hand back one value. Here we need two. So the function has to know **where** the variables of `main` are.

## 3. An address is a number, a pointer is a variable for it

Think of memory as one very long row of bytes. Each byte has a number, its **address**, like the houses in a street. A variable takes up one or more bytes next to each other. Its address is the number of its first byte.

Three signs do all the work:

| You write | It means |
| --- | --- |
| `&hour` | "The address of `hour`" |
| `int *p` | "`p` is a variable that holds the address of an `int`" |
| `*p` | "The `int` that lies at that address". You can read it, and you can store into it. |

Such a variable is called a **pointer**. You said in the diagnostic check that a pointer stores an address. That is right. The new part is `*p`, which goes to that address. This is called **following** the pointer.

The star appears in two roles. In `int *p = &hour;` it belongs to the type, and the line stores an address in `p`. In `*p = 22;` it is an action, and the line stores 22 in `hour`. `p` itself does not change.

## 4. Send the address, not the value

```c
void read_closing(int *hour, int *minute)
{
    *hour = 22;
    *minute = 30;
}
```

In `main`, the call becomes `read_closing(&hour, &minute);`. To see the addresses, print them with `%p`. It expects a pointer without a type, so convert it: `(void *)&hour`.

```text
hour lies at 0x7fff39e06920, minute at 0x7fff39e06924
closing at 22:30
```

This is a **measured result**. You can read such numbers since Chapter 02: they are in hex, and `924` is 4 more than `920`, because an `int` has 4 bytes. Run it again, and you get other numbers. Linux moves the memory of a program to a new random place at each start, so that attackers cannot guess it.

![Memory as a row of boxes. In main, hour at address …920 holds 22 and minute at …924 holds 30. In the function read_closing, two pointer boxes hold the numbers …920 and …924, with arrows to the boxes of main.](../figures/03-01-pointer.svg "The function still gets copies. But a copy of an address leads to the same place.")

Look at the figure again: C did not stop copying. The function received copies of two addresses. A copy of an address is as good as the original, just as a copied street name leads to the same house.

**The pointer to nothing.** Sometimes there is no place to point to. For that there is the value `NULL`, the address 0. No variable ever lies there. You met it in Chapter 02, when `fopen` could not open a file. If you follow it, the kernel stops the program:

```text
Segmentation fault         ./nul
```

That is good luck. The mistake is loud, and it is close to its cause.

## 5. Trade-offs and misconceptions

Changing the caller's variables is powerful and harder to read. In `read_closing(&hour, &minute)` the `&` at least warns the reader. If a function has only one result, return it. If it only looks at something through a pointer, say so with `const`: a `const int *p` can be read through, but not written through.

- **A new pointer points nowhere useful.** `int *p; *p = 5;` uses a pointer without a value. That is undefined behaviour. It may hit any place in your program's memory.
- **`p = q` copies the address, `*p = *q` copies the value.** After the first, both lead to the same place. After the second, there are two places with equal content.
- **The type matters.** An address alone does not say how many bytes to read or what they mean. `int *` says "4 bytes, signed".
- **"A pointer is an `int`" is wrong.** Here a pointer has 8 bytes and an `int` has 4.

**Limit.** These addresses are not positions in the memory chips. The kernel gives each program its own numbering. Chapter 15 looks behind it.

## 6. Knowledge Check

1. Draw boxes for `int a = 3, b = 7; int *p = &a; *p = b; p = &b; *p = 10;`. What are `a` and `b` after each step?
2. `scanf("%d", &n)` reads a number from the keyboard, and `printf("%d", n)` prints one. Why does only one of them need the `&`?
3. A function should swap two numbers. Somebody wrote `void swap(int *x, int *y) { int *t = x; x = y; y = t; }`. It compiles, and nothing is swapped. Which boxes were changed? Repair it.

## 7. Micro-exercise

Write a function that receives a number of minutes, such as 135, and gives back hours and minutes through two pointers. Call it from `main` and print the result. Then print the addresses of all variables in `main`, and inside the function print the two pointers and the addresses **of the pointers**. A good answer is the program with its output and a drawing of all boxes with their addresses. Mark which boxes disappear when the function ends.

## 8. Feedback and correction

Send your drawing, the output and your answers with `READY`. The instructor will add one line to your program and ask which box changes. If you mixed up `p` and `*p`, read each line aloud as "store in p" or "go to the place in p and store there".
