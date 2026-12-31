---
sidebar_label: "01 · Malloc"
mdx:
  format: md
---

# Lesson 01 — Room for a hundred guests

> **Chapter 04** · **Phase 1** · **Estimated time**: 20 min

## 1. Guest number 101

For a conference, `door-07` loads a guest list. Tomas chose `char names[100][32]`, room for 100 names with 32 bytes each, because "we never have more". Today the list has 212 names. The program stops with "list too long", which is at least honest. Tomas wants to write 1,000 instead. Ines asks: "And who tells you that 1,000 is enough? And why should a list with three names take 32 kilobytes?"

## 2. Which question can the stack not answer?

You know two places for variables. Both have a limit that hurts here:

- A variable on the **stack** disappears when its function returns. You saw it in Chapter 03 with the two rooms.
- The size of an array is written into the program, or known at the latest when the function starts. It cannot grow afterwards. And the whole stack has only 8 MB.

You need memory with a size that you learn **while the program runs**, and with an end that **you** decide.

## 3. Ask for a block, and give it back

Such memory comes from the **heap**, a large area from which you can request pieces. Two functions from `<stdlib.h>` do the work:

- `malloc(size)` finds a free piece of at least `size` bytes, marks it as used and returns its address. If it cannot, it returns `NULL`.
- `free(address)` gives the piece back. You pass exactly the address that `malloc` returned.

A piece is called a **block**. It has no name. The only way to reach it is the address. And the block does not disappear when a function returns. It stays until you free it, or until the program ends.

```c
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char *argv[])
{
    if (argc != 2)
        return 1;
    int count = atoi(argv[1]);
    int *seats = malloc(count * sizeof seats[0]);
    if (seats == NULL) {
        fprintf(stderr, "no memory for %d seats\n", count);
        return 1;
    }
    for (int i = 0; i < count; i++)
        seats[i] = i * 10;
    printf("last seat: %d\n", seats[count - 1]);
    free(seats);
    return 0;
}
```

`atoi` turns a text into an `int`. `malloc` counts in **bytes**, so the number of elements is multiplied by the size of one. `sizeof seats[0]` is better than `sizeof(int)`: if you change the type of `seats`, this line stays right. After that you use `seats[i]` like an array. The square brackets only need an address, as you know from Chapter 03.

If you know `new int[count]` and `delete[]` from C++, this is the same idea. But `malloc` calls no constructor, and it does not fill the block. Whatever lay there before is still there.

## 4. Two areas, seen from outside

With one more line, the program printed where its block lies. **Measured result:**

```text
$ ./seats 5
last seat: 40
on the heap: 0x5e87f4798010, on the stack: 0x7ffee0b99e58
$ ./seats 5000000
last seat: 49999990
on the heap: 0x74a0da6ed010, on the stack: 0x7fff7e806098
```

Twenty million bytes are no problem. As an array on the stack, they would have ended in a segmentation fault. The two areas are far apart. The large block lies in another region again, because the library gets big blocks from the kernel in a different way. Chapter 16 shows how.

![On the left the stack with the frame of main, which holds count and the pointer seats, 8 bytes. An arrow leads to the heap on the right, where a block of 20 bytes holds five numbers. The block has no name. Other blocks lie around it with free places between them.](../figures/04-01-heap.svg "The pointer lives on the stack and dies with its function. The block does not.")

Look at the figure and think of the moment when `main` returns without `free`. The pointer is gone, and with it the only way to the block. Inside a small tool that does not matter, because the kernel takes back all memory when a program ends. In a program that runs for weeks it matters a lot. Lesson 03 is about that.

## 5. Trade-offs and misconceptions

The stack is faster and cleans up by itself. So keep small things with a known size there, and use the heap for things whose size you learn late, that are large, or that must outlive their function. Each block also costs some extra bytes, in which the library writes down its size. Ten thousand blocks of one byte are a bad idea.

- **"`sizeof seats` tells me the size of the block" is wrong.** `seats` is a pointer, so you get 8. Nobody tells you the size later. Remember it yourself.
- **"`malloc` gives me zeros" is wrong.** Fresh blocks often contain zeros by chance, and used ones do not. `calloc(count, size)` fills the block with zeros.
- **Text needs one more byte.** `malloc(strlen(name) + 1)`. The forgotten `+ 1` is a classic.
- **`NULL` is rare and still worth a check.** Linux promises more memory than it has, so an ordinary `malloc` hardly ever fails. A size that was calculated wrongly makes it fail at once.

**Limit.** The program above trusts its user. `atoi("many")` gives 0, and then `seats[count - 1]` reads in front of the block. Input from outside must be checked before it becomes a size.

## 6. Knowledge Check

1. Where does each live, and until when: `count`, `seats`, the block behind `seats`, and the text `"last seat: %d\n"`?
2. Somebody writes `int *a = malloc(10); for (int i = 0; i < 10; i++) a[i] = 0;`. How many elements really have room? What does the sanitizer report, and in which direction from the block?
3. A function should return a new text such as `door-07`. Compare `malloc` inside the function with memory from the caller, as in Chapter 03. Who has to do what afterwards?

## 7. Micro-exercise

Write `char *copy_text(const char *text)` that returns a copy of a text in a new block. Use it in `main` on two names, change the first letter of one copy, print the original and both copies, and free both blocks. Build it with the sanitizers. Then leave out the `+ 1` on purpose, and in a second run leave out one `free`. A good answer shows the function, its output and both reports, with the line of your file that each report names.

## 8. Feedback and correction

Send your function, the reports and your answers with `READY`. The instructor will name a function and ask which of its variables belong on the heap. If you freed a copy and used it afterwards, keep that version. Lesson 03 needs it.
