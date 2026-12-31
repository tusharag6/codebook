---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 16 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — pieces from the kernel

- **[brk(2)](https://man7.org/linux/man-pages/man2/brk.2.html)** — Linux manual pages. **What happened.** This old call only moves a border, and its own manual page advises against it. **Why it matters here.** You have seen the ten lines of `strace`. **Look for** the advice in the notes, and explain it with one sentence from the Lesson.
- **[Improving Python's Memory Allocator](https://www.evanjones.ca/memoryallocator/)** — Evan Jones. **What happened.** Python has its own shopkeeper for small objects. It never gave memory back to the system, so a program stayed as large as at its worst moment. The author changed that. **Why it matters here.** It is the question of the Experiment, in another language. **Look for** the trick with `fork` that people used before.

## Lesson 02 — headers

- **[Memory Allocation](https://samwho.dev/memory-allocation/)** — Sam Rose, 2023. **What happened.** The author built an allocator into a web page. You move a slider and see each block come and go. **Why it matters here.** Read up to "In-line bookkeeping" now, and the rest after Lesson 04. It shows an idea that you can use in Task 1, so try your own drawing first. **Look for** what the author says about `malloc(0)`.
- **[malloc_usable_size(3)](https://man7.org/linux/man-pages/man3/malloc_usable_size.3.html)** — Linux manual pages. **What happened.** glibc has a function that tells how many bytes a block really has. The second column in section 2 comes from it. **Why it matters here.** The page is short, and its largest part is a warning. **Look for** what you must do before you use the extra bytes.

## Lesson 03 — holes

- **[The effect of switching to TCMalloc on RocksDB memory use](https://blog.cloudflare.com/the-effect-of-switching-to-tcmalloc-on-rocksdb-memory-use/)** — Dmitry Vorobev, Cloudflare, 2021. **What happened.** After a change of the database, a service grew for days, although it did not use the memory. The team replaced the allocator, not the program. **Why it matters here.** Its drawings show your holes. **Look for** the one small object that keeps 140 KB from going back.
- **[Three kinds of memory leaks](https://blog.nelhage.com/post/three-kinds-of-leaks/)** — Nelson Elhage, 2018. **What happened.** The author explains why "it needs more and more memory" can have three different reasons, and only one of them is a missing `free`. **Why it matters here.** The example for the third kind is nearly the program from section 1. **Look for** the way to tell the kinds apart with two numbers.
- **[Mesh](https://arxiv.org/abs/1902.04738)** — Powers, Tench, Berger and McGregor, 2019. **What happened.** Everybody knows that C cannot push blocks together, because the program holds their addresses. Four researchers found a way with the page table. **Why it matters here.** You know both halves, from Chapter 15 and from this one. **Look for** the two programs in the summary, and think about how two virtual pages could share one frame. The paper itself is hard, the summary is enough.

## Lesson 04 — merging

- **[A Memory Allocator](https://gee.cs.oswego.edu/dl/html/malloc.html)** — Doug Lea. **What happened.** One person worked for years on an allocator that anybody could use. The one in your C library descends from it. **Why it matters here.** The part "Boundary Tags" is section 3 of the Lesson in the words of the author. **Look for** "Deferred Coalescing", and for the reason to merge later.
- **[Free-Space Management](https://pages.cs.wisc.edu/~remzi/OSTEP/vm-freespace.pdf)** — Remzi and Andrea Arpaci-Dusseau, chapter 17 of their free textbook. **What happened.** The authors follow one small heap of 4,096 bytes through a few requests and draw every header. **Why it matters here.** It is a second explanation with other numbers. It shows a part of Task 1, so make your own drawing first. **Look for** figure 17.7, and say which four neighbours should be one.

## Lesson 05 — checks and costs

- **[malloc(3) of OpenBSD](https://man.openbsd.org/malloc.3)** — OpenBSD manual pages. **What happened.** This system uses its allocator to find mistakes and to stop attacks. A list of letters switches the checks on and off. **Why it matters here.** You can now guess how most of them work. **Look for** the letter `C`, and say whether it would have caught the name with 24 letters, and when.
- **[Taming Rails memory bloat](https://www.mikeperham.com/2018/04/25/taming-rails-memory-bloat/)** — Mike Perham, 2018. **What happened.** Web workers grew to one or two gigabytes. One line in the environment made them smaller. **Why it matters here.** It is the price of a store for each thread. **Look for** the line, and say what the service pays for it.
- **[Efficient And Safe Allocations Everywhere!](https://blog.chromium.org/2021/04/efficient-and-safe-allocations-everywhere.html)** — Benoît Lizé and Bartek Nowierski, 2021. **What happened.** The makers of a browser gave it one allocator of their own on several systems. **Why it matters here.** You find size classes, thread stores and protected notes in one design. **Look for** the three layers, and compare each with a row of the cost table.

## After the Tasks

- **[Malloc tutorial](https://danluu.com/malloc-tutorial/)** — Dan Luu. **What happened.** The author writes a small `malloc` and tries it with existing programs, as you did. **Why it matters here.** Compare the header with yours. **Look for** the crash in the middle of the text, and whether your version would have had it too.
- **[Scalable memory allocation using jemalloc](https://engineering.fb.com/2011/01/03/core-infra/scalable-memory-allocation-using-jemalloc/)** — Jason Evans, 2011. **What happened.** A large website needed an allocator for many threads. The author lists goals first and then decisions. **Why it matters here.** You have made the same decisions for one thread. **Look for** the limit for the memory that goes into notes, in percent, and calculate yours for blocks of 100 bytes.
