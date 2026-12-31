---
sidebar_label: "03 · Page faults"
mdx:
  format: md
---

# Lesson 03 — 256 megabytes that nobody got

> **Chapter 15** · **Phase 1** · **Estimated time**: 25 min

## 1. Yes at eight, killed at noon

`door-07` has 512 MB of memory, and 400 of them are in use. Tomas writes a program for it that asks for 256 MB, "to see what happens". He expects `NULL`. But `malloc` returns an address, and the program runs. He is so pleased that he leaves it on, and during the morning it fills its 256 MB with measurements. Four hours later it is gone. No message, no segmentation fault. In the notes of the kernel, Ines finds one line: `Out of memory: Killed process`.

Who was wrong, the `malloc` at eight o'clock or the kernel at noon?

## 2. Why say yes at all?

Many programs ask for much and use little. A buffer for "at most 100 MB" usually holds 2. If the kernel had to clear and reserve real memory for each request, starting a program would be slow, and most of the memory would lie there unused.

So the kernel separates two things that sound the same: **promising addresses** and **giving memory**.

## 3. Memory comes with the first touch

When a program gets a new region, the kernel only writes a line into the map. The page table stays empty. Then this happens:

1. The program writes to an address in the region.
2. The processor finds no line in the page table, stops the instruction and calls the kernel. This event is a **page fault**.
3. The kernel looks into the memory map. The address is in a region, and writing is allowed. So this is no mistake.
4. It takes a free page frame, fills it with zeros, and writes the line into the page table.
5. The processor repeats the instruction. Now it works, and the program notices nothing except a short delay.

The fault from Lesson 02 begins in the same way. The difference is step 3: no region, or no permission, and the kernel sends `SIGSEGV` instead.

The part of a process that really is in memory at this moment is its **resident set**. Tools show its size as **RSS**. The sum of all regions is the **virtual size**, which tools call `VSZ` or `VmSize`.

## 4. Watch it happen

A program asked for 256 MB and then wrote one byte into every page of the first half, twice. **Measured result:**

| Moment | Virtual size | RSS | Page faults so far |
| --- | ---: | ---: | ---: |
| At the start | 2,768 kB | 1,624 kB | 86 |
| After `malloc` | 264,916 kB | 2,016 kB | 91 |
| Half of it touched | 264,916 kB | 133,084 kB | 32,858 |
| The same half again | 264,916 kB | 133,084 kB | 32,858 |

`malloc` cost 5 page faults. Half of 256 MB has `134,217,728 / 4,096 = 32,768` pages, and the third row shows 32,767 more faults: practically one for each page. The second round found all lines in the table and cost none.

![Bars for virtual size and resident set at three moments. The virtual size jumps to 264,916 kB at malloc and stays. The resident set grows to 133,084 kB only when half of the pages are touched.](../figures/15-03-touch.svg "The promise jumps at malloc. The memory follows with each touch.")

**The same trick makes `fork` cheap.** Chapter 10 said that the child gets a copy of all memory. Now you can say how. `fork` copies only the page table. Both processes lead to the same frames, and the kernel marks them all "read only for now". When one of them writes, a page fault comes. The kernel sees that writing is really allowed here, copies this one page, and lets the instruction run again. This is **copy-on-write**. Measured with a block of 256 MB:

```text
parent: fork took 6 ms
child:  6,553 pages changed, 6,553 faults, 23 ms       10 percent of the block
```

A child that changes nothing needs almost no memory of its own. And when it calls `exec` at once, the borrowed pages are simply given up.

## 5. Trade-offs and misconceptions

If every program used everything it was promised, there would not be enough. Linux accepts this risk. It is called **overcommit**. In the usual setting, the kernel looks at each request alone, and refuses it only if it is obviously too large. On a laptop with 7.5 GB of memory and 2 GB on the disk for unused pages, `malloc` still gave 9 GB at once and refused 10 (**measured result**). When memory really runs out, no function is there that could return `NULL`: the program is in the middle of `block[i] = 1`. So the kernel chooses a process and ends it with the signal `KILL`. It is not always the one that caused the problem.

- **"`malloc` returned an address, so the memory is there."** The address is there. Check for `NULL` anyway: limits per process and absurd sizes still produce it.
- **"A large virtual size is a problem."** It is a promise, not a use. Programs with the address sanitizer show 20 TB and run well.
- **"`free` lowers the resident set."** Sometimes. Chapter 16 shows when a block goes back to the kernel and when it does not.
- **"A page fault is an error."** Most of them are normal work. Even starting this small program took 86.

A program that must not be surprised touches its memory once at the start. Then it fails at eight o'clock, in front of a person, and not at noon.

**Limit.** The kernel may give neighbouring pages together, use pages of 2 MB, or move unused pages to the disk. Then the number of faults no longer equals the number of pages.

## 6. Knowledge Check

1. A program asks for 1 GB and then writes one byte at every 8,192nd address. How large is its resident set afterwards, about? What if it writes at every 1,024th address?
2. A process with 512 MB in memory calls `fork`, and the child writes to 25 percent of the pages. The parent only reads. How much memory do both need together, about?
3. Tomas wants to protect his program against the end at noon, and checks every result of `malloc` for `NULL`. Explain why this does not help here, and give two things that would.

## 7. Micro-exercise

Write the program from section 4. For the resident set, print the line `VmRSS` from `/proc/self/status`. For the faults, use `getrusage(RUSAGE_SELF, &use)` from `<sys/resource.h>` and its field `ru_minflt`. Get the first three rows of the table. Then change the loop so that it only **reads** each page, and add the values to a sum. Predict faults and RSS before you run it. A good answer has both tables and an idea how so many pages can be read without using memory. A hint for the idea: what does every untouched page contain?

## 8. Feedback and correction

Send your tables and answers with `READY`. The instructor will describe a program and ask for its virtual size and its resident set at three moments. If your two numbers are always equal, ask of each region: who has touched it?
