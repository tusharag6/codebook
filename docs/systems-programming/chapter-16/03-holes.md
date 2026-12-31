---
sidebar_label: "03 · Holes"
mdx:
  format: md
---

# Lesson 03 — Twenty megabytes free, ten more needed

> **Chapter 16** · **Phase 1** · **Estimated time**: 25 min

## 1. The machine that cannot count

A program on `web-04` holds 40,000 texts of 1,000 bytes. It gives back every second one. Then it needs 5,000 blocks of 2,000 bytes, 10 MB together. There should be enough. The C library can tell how much it holds, and **measured** it looks like this:

```text
40,000 blocks of 1,000          40415232 from the kernel,     95232 of them free
every second one freed          40415232 from the kernel,  20234224 of them free
and 5,000 blocks of 2,000       50417664 from the kernel,  20156656 of them free
```

20 MB were free. The program needed 10 MB. And glibc went to the kernel and fetched 10 MB **more**. Tomas suspects a bug in the library.

## 2. Free, but not in one piece

There is no bug. A block must lie in one piece, because your program calculates with addresses: `block + 1500` must still be your block. The free memory consisted of 20,000 holes with about 1,000 bytes each, and between two holes there was always a block in use. No hole had room for 2,000 bytes.

And the allocator cannot tidy up. It cannot push blocks together, because your program holds their addresses, in variables that the allocator does not know. In JavaScript the engine knows every reference, so it may move objects. In C, a block stays where it is until its `free`.

This state is called **fragmentation**: there is enough free memory, but it is cut into parts that nobody can use.

## 3. How holes are made, and which one is chosen

**Splitting.** An allocator starts with one large free piece. If you ask for 100 bytes, it does not give you the whole piece. It cuts off what you need, and the rest stays free. Without splitting, the first request would use up everything. With splitting, the memory becomes a row of blocks of all sizes, and every `free` leaves a hole of exactly the old size.

**Choosing.** Often several holes are large enough. Two simple answers:

- **First fit**: take the first one in the list that is large enough.
- **Best fit**: look at all of them, and take the smallest one that is large enough.

First fit may stop early. Best fit must look at the whole list, unless the holes are sorted in some way, and it leaves the smallest rests.

**Two kinds of waste.** The holes between blocks are *external* fragmentation. There is also waste inside a block, *internal* fragmentation: Lesson 02 showed a request for 25 bytes that took 48. If a rest is so small that nobody could ever use it, a good allocator does not cut it off. It leaves it inside the block and turns one kind of waste into the other.

## 4. The same three requests, twice

Three holes of 600, 300 and 900 bytes. Requests for 280, 600 and 850 bytes arrive. To keep the numbers simple, we leave out the headers.

```text
              first fit                      best fit
start         600    300    900              600    300    900
280           320 ←  300    900              600     20 ←  900
600           320    300    300 ←              0 ←   20    900
850           no hole is large enough          0     20     50 ←
```

First fit used the large holes for small requests. At the end `320 + 300 + 300 = 920` bytes are free, and 850 do not fit.

![Three holes as bars, for first fit and for best fit. With first fit, the request for 280 cuts the hole of 600 and the request for 600 cuts the hole of 900. No hole is left for 850. With best fit, each request finds its place.](../figures/16-03-fit.svg "Both had 1,800 free bytes at the start. The order of the choices decides.")

Is best fit always better? No. There are rows of requests in which it fails and first fit succeeds. No rule can win every time, because the allocator does not know what you will ask for next, or what you will free.

## 5. Trade-offs and misconceptions

- **"A long-running program needs more and more memory, so it has a leak."** Perhaps. Or it frees everything properly, and its memory is full of holes. A leak checker finds nothing then. The remedy is a different one.
- **"It helps to buy more memory."** It helps until the holes have grown with it.
- **"The size of a block decides about fragmentation."** Its **lifetime** matters more. Blocks that are made together and freed together leave one large hole. One small block that lives for ever, in the middle of short-lived ones, keeps its surroundings from becoming one hole.

What helps in your own programs: put things with the same lifetime into one block. Do not mix a few long-lived blocks into thousands of short-lived ones. Reuse a buffer instead of making a new one each time. An array with places of equal size has no external fragmentation at all, because each hole fits each request.

**Limit.** The example with 40,000 texts was made to show the worst case. Real programs often ask for the same few sizes again and again, and then holes are filled quickly. So measure your own program before you change it. The two numbers from section 1 are enough for a first look.

## 6. Knowledge Check

1. Two holes of 400 and 300 bytes, in this order. Requests: 200, 200, 300. Play first fit and best fit, without headers, and write the holes after each step. Which one fails, and what is left?
2. 64 blocks of 1,000 bytes lie side by side and fill a piece. Every fourth one is freed. How many bytes are free? How many blocks of 1,000 bytes fit in now, how many of 500, and how many of 1,100?
3. A service writes log lines that live for one second, and between them it makes notes about sessions that live for days. Both come from the same heap. Describe the memory after a week, and suggest an arrangement that avoids this.

## 7. Micro-exercise

Write the program from section 1. The numbers come from `struct mallinfo2 now = mallinfo2();` in `<malloc.h>`: `now.arena` is what came from the kernel for the heap, and `now.fordblks` is the free part of it. Print both with `%zu`. Get the three lines, and then change one thing: free the **first half** of the texts and not every second one. Predict the third line before you run it. A good answer has both outputs and explains the difference with the word "hole", although the same number of bytes was freed.

## 8. Feedback and correction

Send your outputs and answers with `READY`. The instructor will give you a list of holes and one request more. If you answered question 2 with "16,000 bytes, so 14 blocks of 1,100", draw the piece as a row of boxes and try to place one of them.
