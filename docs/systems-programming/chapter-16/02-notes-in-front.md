---
sidebar_label: "02 · Notes in front"
mdx:
  format: md
---

# Lesson 02 — The number in front of your block

> **Chapter 16** · **Phase 1** · **Estimated time**: 25 min

## 1. free never asks how much

Tomas begins to write an allocator and stops at the second function. `my_malloc(100)` is told that it is about 100 bytes. `my_free(address)` is told nothing except an address. "How do I know how many bytes come back?" he asks. "How does the real one know?" asks Ines, and shows him a line that nobody should write in a real program: `block[-1]`. It reads the 8 bytes **in front of** a block.

## 2. A note that travels with the block

Tomas prints what stands there for several requests:

```text
asked  usable   in front
    1      24         33
   24      24         33
   25      40         49
   40      40         49
  100     104        113
 1000    1000       1009
```

Nobody has written these numbers in Tomas's program. `malloc` wrote them, for itself. They are the answer to the question: the allocator puts a note in front of each block, and `free` goes back a few bytes from the address and reads it. Such a note is called a **header**.

Your program must never touch it. Reading `block[-1]` is undefined behaviour, and we do it here only to look.

## 3. Reading the header of glibc

**The size.** glibc writes the size of the whole block, with the header. The 33 in the first line is 32 + 1. All sizes are multiples of 16, so the last binary digits are always 0. glibc uses them for yes-or-no notes. The 1 says: "the block in front of me is in use."

**The rule.** From the table you can find how glibc calculates: add 8 bytes, round up to a multiple of 16, and take at least 32.

```text
asked 24      24 + 8 =  32    →   32
asked 25      25 + 8 =  33    →   48
asked 100    100 + 8 = 108    →  112
```

One byte more can cost 16 bytes. These are the 12 bytes from Lesson 01: `112 - 100 = 12`.

**Why 16?** You know alignment from Chapter 05: an `int64_t` should lie at a multiple of 8. `malloc` does not know what you will put into the block. So its address must be good enough for the most demanding type, and on x86-64 that is a multiple of 16. Some instructions of the processor work on 16 bytes at once and stop the program if the address does not fit.

**Where are the free blocks?** The allocator needs a list of them, the **free list**. A list needs memory, and `malloc` cannot call `malloc` for that. But there is memory that nobody needs: the inside of the free blocks. So the first bytes of a free block hold the address of the next free block. It is a linked list from Chapter 05, built inside the gaps.

## 4. A block changes hands

Two blocks of 24 bytes, one after the other. Both are filled, then `b` is freed and then `a`:

```text
a = 0x62337691d010     b = 0x62337691d030      0x20 = 32 bytes apart

in use       64 6f 6f 72 2d 30 37 20 69 73 20 6f 70 65 6e 00     door-07 is open
after free   2d b9 a6 55 35 62 00 00 8e 8d ee 5e bf e8 cd 83     notes of the allocator
```

The text in the first 16 bytes has gone. The first 8 bytes now lead to `b`. glibc mixes this address with another number, so that an attacker cannot use it easily. That is why you do not recognise it. The second 8 bytes are a mark that helps to notice a double free.

The next two calls of `malloc(24)` return `0x62337691d010` and then `0x62337691d030`. The block that came back last is handed out first.

![Two blocks in a row, each with a header of 8 bytes and 24 usable bytes. Above, both are in use. Below, both are free, and the first 8 bytes inside a lead to b. A note called first leads to a.](../figures/16-02-header.svg "The list costs nothing extra. It lives in memory that nobody uses.")

## 5. Trade-offs and misconceptions

The header makes `free` simple and fast. But it costs memory for every block, and it lies directly beside your data. If you write one byte too much, you do not damage "some memory". You damage the notes of the allocator. Lesson 05 shows what follows.

For large blocks, 8 to 16 bytes do not matter. For very small ones they do: a program that asks for one million blocks of 25 bytes needs `1,000,000 × 48 = 48,000,000` bytes for 25,000,000 bytes of data.

- **"`sizeof` or `strlen` tells me how large a block is."** Neither can. `sizeof` gives the size of the pointer. The size stands in the header, and that belongs to the allocator.
- **"`free` erases the block."** It overwrites a few bytes and leaves the rest. Passwords must be erased by you, before `free`.
- **"I got 24 usable bytes for 1, so I may use 24."** You may use what you asked for. The next version of the library may choose other sizes.

**Limit.** Not every allocator has headers. Some keep all blocks of one size in one page, and note the size once for the whole page. The optional Task goes in this direction.

## 6. Knowledge Check

1. Use the rule from section 3. How many bytes do blocks for 10, 57 and 1,200 bytes take in the heap? What stands in front of each of them, if the block before it is in use?
2. A program stores 200,000 names with 12 bytes each, and calls `malloc` for each name. How many bytes does the heap use, and how many of them are not names? Suggest a change that needs one single `malloc`.
3. A block of 100 bytes is full of the letter `x` and is freed. A forgotten pointer then prints bytes 0 to 15 and bytes 80 to 95. What will it probably show, and why is this kind of bug so hard to notice?

## 7. Micro-exercise

Write a program that asks for two blocks of the same size and prints the distance between the two addresses. Do it for the sizes 8, 24, 25, 56, 57, 200 and 1,000, and free nothing. Predict all seven distances with the rule before you run it. A good answer is a table with prediction and result. If one row does not fit, print the two addresses and think about what else asks for memory in your program: `printf` does it once, for its buffer.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will name a size and ask for the header in hexadecimal. If your distances are 8 too small, you have calculated the usable bytes and not the whole block.
