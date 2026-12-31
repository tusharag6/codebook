---
sidebar_label: "02 · Growing"
mdx:
  format: md
---

# Lesson 02 — One more, one more, one more

> **Chapter 04** · **Phase 1** · **Estimated time**: 20 min

## 1. The import that slows down

A customer sends a file with 100,000 badge numbers to `web-03`. Nobody knows the length in advance. So Tomas makes room for one number, and for each further number makes a new block that is one longer. It works. With 1,000 numbers it is instant. With 100,000 it takes four seconds, and somebody asks for a million. "Then it will be forty seconds," says Tomas. Ines shakes her head.

## 2. Why can a block not simply grow?

Behind a block there may be another block. It belongs to somebody else. So if you need more room, there are three steps: take a larger block somewhere else, copy everything into it, and free the old one.

The third number costs two copies, the fourth costs three, and the last one costs 99,999. Together these are 1 + 2 + 3 + … + 99,999, almost five billion copies for 100,000 numbers. With ten times as many numbers, the sum is not ten times but **a hundred times** larger. Tomas would wait for almost seven minutes. That is a **theoretical estimate** from four seconds.

## 3. Ask for more than you need

The idea is simple. When the block is full, do not ask for one more place. Ask for **twice** as many. Most of the time there is room, and adding is cheap. The expensive move becomes rarer the longer the list gets.

So you keep three things together:

- the address of the block;
- the **length**: how many places are in use;
- the **room**: how many places there are.

This is what `vector` in C++ and arrays in JavaScript do behind the scenes.

How much copying is left? With places for 4, 8, 16 and so on, the last move copies half of the final room, the one before it a quarter, and so on. All moves together copy less than two times the number of elements. So on average each element costs a small, fixed amount, however long the list becomes. We measured both ways, with our own copying at each move:

| Numbers | One more each time | Doubling |
| ---: | ---: | ---: |
| 1,000 | 499,500 copies | 1,020 copies |
| 10,000 | 49,995,000 copies | 16,380 copies |
| 100,000 | 4,999,950,000 copies, 4.1 s | 131,068 copies, 0.0006 s |

The copies can be calculated exactly. The seconds are a **measured result** from one run without `-O2`.

![Bars of the copies for each move. With one more each time there is a move for every new number, and the bars grow in small steps into a big triangle. With doubling there are only a few bars, at 4, 8 and 16, with wide gaps without any work between them.](../figures/04-02-growth.svg "The area of the bars is the work. On the right most additions cost nothing.")

## 4. `realloc`, and its trap

The library can do the three steps for you. `realloc(old, size)` returns a block of the new size with the old content. If there happens to be free room behind the block, it stays where it is. Otherwise it moves, and the old block is freed.

So the address **may** change. Whoever still holds the old address has a dangling pointer now. And if there is no memory, `realloc` returns `NULL` and keeps the old block. That leads to a famous mistake:

```c
list = realloc(list, size);          // wrong
```

If this fails, `list` is `NULL`. The old block still exists, but its address is lost. Do it in two steps:

```c
int *bigger = realloc(list, room * sizeof list[0]);
if (bigger == NULL) {
    fputs("out of memory\n", stderr);
    free(list);
    return 1;
}
list = bigger;
```

`realloc(NULL, size)` works like `malloc(size)`. So an empty list can start with the address `NULL` and the room 0, and there is no special case for the first number. But take care: two times 0 is still 0.

## 5. Trade-offs and misconceptions

Doubling pays with memory. Right after a move, almost half of the block is empty. During a move, both blocks exist, so the program needs three times the old size for a moment. Some libraries grow by 1.5 instead of 2 and trade a little speed for less waste.

- **"Growing by 1,000 solves it" is only a delay.** The number of moves is a thousand times smaller, but it still grows with the length. The shape of the problem is the same.
- **Pointers into the list are dangerous.** `int *first = &list[0];` is good only until the next move. Remember the position, `0`, and not the address.
- **Length and room are different numbers.** Most mistakes here come from using one for the other. Check for room **before** you store.
- **Sizes can overflow.** `room * sizeof list[0]` is a multiplication as in Chapter 02. With numbers from outside, check it.

**Limit.** The table counts copies that we did ourselves. The real `realloc` often finds free room behind the block and copies nothing. How often? The Experiment of this Chapter answers that, and the answer surprises many people.

## 6. Knowledge Check

1. A list starts with room for 3 and doubles. You add 30 numbers. At which additions does it move, what is the room at the end, and how many numbers were copied in total?
2. In a loop, somebody calls `realloc` for one more character each time, for a text of 50 characters. Is that a problem worth repairing? What would you ask first?
3. A program keeps `char *longest`, an address inside a growing block of text. It works in all tests and fails with a customer's large file. Explain it, and name a repair.

## 7. Micro-exercise

Write a program that reads numbers with `scanf` from standard input until the end, keeps all of them in a growing block, and then prints them in reverse order. `scanf("%d", &number)` returns 1 as long as it finds a number. Print a line to standard error at each move, with the old room, the new room, and whether the address changed. Test it with `seq 1 20` and `seq 1 100000` as input, and build it with the sanitizers. A good answer predicts the moves for both inputs first.

## 8. Feedback and correction

Send your program, predictions and answers with `READY`. The instructor will ask what your program does if `realloc` fails at the third move. If you wrote the result of `realloc` straight into `list`, find the block that would be lost.
