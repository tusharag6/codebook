---
sidebar_label: "01 · Pieces from the kernel"
mdx:
  format: md
---

# Lesson 01 — Ten thousand requests, ten calls

> **Chapter 16** · **Phase 1** · **Estimated time**: 20 min

## 1. Where are the other 9,990?

Tomas wants to know what `malloc` costs. The program calls it 10,000 times, each time for 100 bytes. Since Chapter 06 he knows how to watch a program talk to the kernel, so he uses `strace` and expects ten thousand lines. He gets ten:

```text
brk(NULL)                               = 0x62c8f2656000
brk(0x62c8f2677000)                     = 0x62c8f2677000
brk(0x62c8f2698000)                     = 0x62c8f2698000
…
brk(0x62c8f277f000)                     = 0x62c8f277f000
```

"`strace` has lost something," says Tomas. "No," says Ines. "You did not talk to the kernel. You talked to a shopkeeper."

## 2. Why not ask the kernel each time?

The kernel knows only pages of 4,096 bytes, as you saw in Chapter 15. If each request for 100 bytes went to the kernel, each would get a page of its own:

```text
one page each     10,000 × 4,096 bytes  =  40,960,000 bytes   for 1,000,000 that are needed
```

It would also be slow. **Measured result** on our computer: getting a page with `mmap`, touching it once and giving it back takes about 9 µs. A `malloc` of 100 bytes takes about 0.08 µs, even if the memory is new.

So somebody has to buy in bulk and sell in small amounts. That is `malloc`. It is **not** a system call. It is an ordinary function in the C library, and it runs inside your process. Such a piece of code is called an **allocator**. In this Chapter you write your own.

## 3. Two ways to get a piece

An allocator asks the kernel for a large **piece** and cuts **blocks** from it. Linux has two calls for that:

**`brk` moves a border.** Every process has a region called heap. You saw it in the memory map in Chapter 15. Its upper end is a border named *program break*. `brk(address)` moves this border. If it goes up, the heap becomes larger. If it goes down, the pages above it go back. There is only one border, so memory can go back only **from the upper end**.

**`mmap` makes a new region.** With `MAP_PRIVATE | MAP_ANONYMOUS` you get empty pages that belong to no file. Each region can go back alone with `munmap`, whenever you like. The price is a system call and whole pages for each one.

The allocator of our C library, glibc, uses both. Small blocks come from the heap. A block of 128 KB or more, 131,072 bytes, first gets a region of its own. glibc raises this limit while the program runs, if large blocks are freed again and again.

This is what `strace` shows for a program that asks for 1,000,000 bytes, frees them, and then does the same with 100 bytes:

```text
mmap(NULL, 1003520, PROT_READ|PROT_WRITE, MAP_PRIVATE|MAP_ANONYMOUS, -1, 0) = 0x7e698db0b000
munmap(0x7e698db0b000, 1003520)         = 0
brk(NULL)                               = 0x623fdb4fb000
brk(0x623fdb51c000)                     = 0x623fdb51c000
```

The large block came and went. For the small one, the border went up, and `free` caused no call at all. glibc keeps the place for the next request. It lowers the border only when more than 128 KB are free at the upper end.

## 4. The bill for ten thousand blocks

Back to the ten lines. `brk(NULL)` only asks where the border is. The other nine calls move it, each time by the same distance:

```text
one step     0x62c8f2677000 - 0x62c8f2656000  =  0x21000  =  135,168 bytes, or 33 pages
```

A request for 100 bytes takes 112 bytes in the heap. Lesson 02 explains the other 12. So:

```text
blocks per step     135,168 / 112           =  1,206
bytes for all        10,000 × 112           =  1,120,000
steps             1,120,000 / 135,168       =  8.3, so 9 steps
```

Nine moves and one question make ten calls.

![On the left your program with 10,000 requests for 100 bytes. In the middle malloc in the same process, which holds a heap. On the right the kernel, which gave 9 pieces of 135,168 bytes. A large block of 1,000,000 bytes goes past the heap to a region of its own.](../figures/16-01-shop.svg "The orange border of the process is crossed 9 times, not 10,000 times.")

## 5. Trade-offs and misconceptions

Buying in bulk has a price: the allocator holds memory that nobody uses at the moment. If it asks for larger pieces, it needs fewer calls and holds more unused memory.

- **"`free` gives the memory to the kernel."** It gives the block to the allocator. Only sometimes does the allocator pass something on. So a process can look large long after it has freed nearly everything.
- **"The heap is where `malloc` blocks are."** Most of them. A block of one megabyte lies in a region far away from the heap.
- **"`brk` is old, so I use it myself."** The manual page of `brk` says: avoid it, and use `malloc`. There is only one border, and the C library believes that it is the only one that moves it. Your own allocator in this Chapter therefore uses `mmap`.

**Limit.** The sizes 135,168 and 131,072 are habits of glibc on this computer. Other C libraries choose others. The idea of large pieces and small blocks is the same nearly everywhere.

## 6. Knowledge Check

1. A program asks for 50,000 blocks, and each takes 32 bytes in the heap. How many times does the border move, with steps of 135,168 bytes? How many bytes would be used if every block got a page of its own?
2. For each block, say whether glibc takes it from the heap or makes a region, and what happens at the first `free`: a photo of 3 MB, a name of 30 bytes, a table of 120,000 bytes.
3. `strace` shows system calls. Explain to Tomas why it cannot show `malloc`, and what it would show if every `malloc` were a system call.

## 7. Micro-exercise

Find the limit yourself. Write a program that calls `malloc` once for each size from 125,000 to 137,000 bytes in steps of 1,000, frees nothing, and prints a line with `write` before each call. Predict which sizes cause an `mmap`, and how many `brk` calls stand between them. Then run it with `strace`. A good answer names the first size with a region of its own, compares it with 131,072, and explains why the `mmap` line shows more bytes than you asked for.

## 8. Feedback and correction

Send your numbers and answers with `READY`. The instructor will change the size of the blocks and ask for the number of calls again. If you wrote that `free` makes the process smaller, look at the last output of section 3 and count the calls after the `free` of 100 bytes.
