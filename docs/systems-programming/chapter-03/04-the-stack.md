---
sidebar_label: "04 · The stack"
mdx:
  format: md
---

# Lesson 04 — A box inside itself

> **Chapter 03** · **Phase 1** · **Estimated time**: 20 min

## 1. Segmentation fault at the packing station

A shipping company packs parcels into bigger parcels. A program on `web-03` answers the question "how deep is parcel 3 packed?". For two years the answer was a number such as 2. Today it is one line: `Segmentation fault`. Nobody changed the program. But this morning somebody typed the wrong number, and now the list says that parcel 2 is inside parcel 1, and parcel 1 is inside parcel 2.

## 2. Where do variables live while functions call each other?

The program contains a function that calls itself:

```c
int inside[] = {0, 0, 1, 2};    // parcel 3 is in 2, 2 is in 1, 1 is in none

int depth(int parcel)
{
    int outer = inside[parcel];
    if (outer == 0)
        return 0;
    return 1 + depth(outer);
}
```

A function that calls itself is called **recursive**. While `depth(3)` waits for `depth(2)`, it still needs its own `parcel` and its own `outer`. So there must be several variables with the name `outer` at the same time, one for each call that has not ended. Somewhere they need a place.

## 3. One frame for each call

That place is the **stack**: a piece of memory that every program receives at its start. Each call gets a part of it, called a **frame**. It contains the variables of that call and a note about where to continue afterwards, the **return address**.

- When a function is called, a new frame is added next to the last one.
- When it returns, its frame is given up. The next call will use the same place.

The last frame that was added is always the first to go, like plates on a pile. That is where the name comes from. It is also why this kind of memory is so cheap: adding or removing a frame only moves one number, the edge of the pile.

On your computer the pile grows **towards smaller addresses**. You can see that by printing the address of `outer` in each call. This is a **measured result**:

```text
depth(3): outer lies at 0x7ffc1ea440d4
depth(2): outer lies at 0x7ffc1ea440a4
depth(1): outer lies at 0x7ffc1ea44074
parcel 3 is 2 deep
```

From `d4` to `a4` are 48 bytes, and from `a4` to `74` again 48. So one frame of `depth` takes 48 bytes here.

![Four frames below each other. main at the top, then depth of 3, depth of 2 and depth of 1, each with its own parcel and outer. The addresses become smaller downwards by 48 per call. An arrow shows the direction of growth, and the returned values 0, 1, 2 go back upwards.](../figures/03-04-frames.svg "Three variables with the name outer exist at the same time, one in each frame.")

## 4. The pile has a limit

With the damaged list, `depth(2)` calls `depth(1)`, which calls `depth(2)`, and none of them ever returns. Each call adds a frame. The stack is not endless:

```text
$ ulimit -s
8192
```

That is the size in kilobytes, so 8 MB. How many frames fit? 8,388,608 / 48 is about 174,760. That is a **theoretical estimate**. A debugger, which you meet in Lesson 06, counted 174,683 waiting calls of `depth` at the moment of the crash. The estimate is good. A small part of the stack was already used for other things.

The next frame no longer fitted. The program touched memory that does not belong to it, and the kernel ended it with `Segmentation fault`. This is called a **stack overflow**. The sanitizer names it directly:

```text
ERROR: AddressSanitizer: stack-overflow on address 0x7fff77ee1fec
```

**What is the repair?** More stack only delays the crash. The list is input, and somebody can always type a wrong number. The program has to expect it: count the steps, and stop with a message when there are more steps than parcels.

## 5. Trade-offs and misconceptions

A recursive function is often the shortest description of a problem, such as "the depth is one more than the depth of the box around me". A loop uses one frame, however many steps it takes. As a rule: use recursion if the depth is small by nature, such as folders in folders. Use a loop if the input decides about the depth.

- **"Stack overflow comes only from recursion" is wrong.** A variable such as `char picture[10000000];` inside a function does not fit either.
- **A segmentation fault says nothing about recursion.** It says that the program touched memory it may not touch. A bad pointer gives the same message.
- **The compiler may do it differently.** With `-O2` this program did not crash. It ran in circles without an end, because the compiler had turned the recursion into a loop. The bug was still there and looked different.
- **"The stack" is not a container that you use, as in C++.** It is a region of memory that the compiler manages for you.

**Limit.** 48 bytes and 8 MB are true for this program, this compiler and this system. The names and the idea hold nearly everywhere.

## 6. Knowledge Check

1. `main` calls `a`, `a` calls `b`, `b` returns, and then `a` calls `c`. Draw the frames at the moment when `c` runs. Whose old place does `c` probably use?
2. A recursive function has an array of 4,000 bytes among its variables. About how many calls fit into 8 MB? Would a customer's folder tree with a depth of 30 be a problem?
3. A colleague says: "The program crashed in `depth`, line 5. So line 5 is wrong." What do you answer?

## 7. Micro-exercise

Write a recursive function that adds the numbers from 1 to `n`, and call it with 10, 1,000 and 1,000,000. Print the address of a local variable in the first two calls and calculate the size of a frame. Then estimate the largest `n` that works, and find the real limit by trying. Write the same function as a loop. A good answer shows your estimate beside the measured limit, and explains the difference with one sentence.

## 8. Feedback and correction

Send your numbers and answers with `READY`. The instructor will change the size of a local variable and ask how the limit moves. If your sum becomes negative for large values of `n`, you have met an old friend from Chapter 02. Say which one.
