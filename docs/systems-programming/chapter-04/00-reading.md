---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 04 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — the heap

- **[Manual Memory Allocation](https://beej.us/guide/bgc/html/split/manual-memory-allocation.html)** — Brian Hall, "Beej's Guide to C", undated. **What happened.** The same free book as in Chapter 03, now on `malloc`. **Why it matters here.** A second explanation with other examples. **Look for** the part about errors, and compare it with your own first program. The part on `realloc` belongs to Lesson 02.
- **[Dynamic Memory Allocation in SQLite](https://sqlite.org/malloc.html)** — SQLite documentation, undated. **What happened.** This database runs in phones and planes, so it must survive when memory runs out. Its tests let the first `malloc` fail, then the second, then the third, until the end. **Why it matters here.** You check for `NULL`, but have you ever seen your check run? **Look for** how the test decides that it is finished.

## Lesson 02 — growing

- **[Slices: usage and internals](https://go.dev/blog/slices-intro)** — Go, 2011. **What happened.** The authors of the language Go explain their lists: an address, a length and a capacity. **Why it matters here.** It is your three values, with other names. **Look for** what happens when two lists share one block. It contains the idea of Task 1 in another language.
- **[FBVector](https://github.com/facebook/folly/blob/main/folly/docs/FBVector.md)** — Facebook, undated. **What happened.** Facebook wrote its own list for C++, because the usual one seemed wasteful at its size. **Why it matters here.** The text argues that the factor 2 is not the best choice. **Look for** the argument about reusing the old blocks, and try it with the sizes 4, 8, 16 and 32.

## Lesson 03 — who frees this?

- **[Memory safety](https://www.chromium.org/Home/chromium-security/memory-safety/)** — Chromium, undated. **What happened.** The makers of the browser counted their serious security bugs. About 70 percent were memory mistakes, and half of those were uses after `free`. **Why it matters here.** These are experts with every tool. **Look for** what they want to change besides trying harder.
- **[The effect of switching to TCMalloc on RocksDB memory use](https://blog.cloudflare.com/the-effect-of-switching-to-tcmalloc-on-rocksdb-memory-use/)** — Cloudflare, 2021. **What happened.** The memory of a program grew day after day. Everybody expected a leak, and there was none. **Why it matters here.** Freed blocks do not always go back to the kernel. **Look for** the measurement that ruled out a leak.

## Lesson 04 — reading reports

- **[How Heartbleed could've been found](https://blog.hboeck.de/archives/868-How-Heartbleed-couldve-been-found.html)** — Hanno Böck, 2015. **What happened.** The author let a program throw random input at the old version of OpenSSL, with the sanitizer switched on. After about six hours the famous bug appeared. **Why it matters here.** The report in the text has the form you know. **Look for** the four questions in it.
- **[The Valgrind Quick Start Guide](https://valgrind.org/docs/manual/quick-start.html)** — Valgrind documentation, undated. **What happened.** One page shows a program with two bugs and explains the output line by line. **Why it matters here.** It is the shortest way to a second tool. **Look for** what "definitely lost" and "probably lost" mean.

## Lesson 05 — sorting

- **[Nontransitive comparison functions lead to out-of-bounds read & write in glibc's qsort()](https://www.qualys.com/2024/01/30/qsort.txt)** — Qualys, 2024. **What happened.** Security researchers noticed an old note about crashes in `qsort`, and followed it to a mistake that was there since 1992. **Why it matters here.** The trigger is a comparator that returns `a - b`. **Look for** whom the authors of the library hold responsible. Do you agree?
- **[Changing std::sort at Google's scale and beyond](https://danlark.org/2022/04/20/changing-stdsort-at-googles-scale-and-beyond/)** — Danila Kutenin, 2022. **What happened.** Google wanted a faster sort, and thousands of tests failed, because they relied on the order of equal elements. **Why it matters here.** It is question 3 of the Lesson, in a whole company. **Look for** how they found the places that relied on it.

## After the Tasks

- **[sort.c](https://github.com/coreutils/coreutils/blob/master/src/sort.c)** — GNU coreutils, since 1988. **What happened.** The `sort` of most Linux systems grew to several thousand lines. **Why it matters here.** Yours has perhaps a hundred. **Look for** the words "temporary file", and what happens when the input is larger than the memory.
- **[Half of curl's vulnerabilities are C mistakes](https://daniel.haxx.se/blog/2021/03/09/half-of-curls-vulnerabilities-are-c-mistakes/)** — Daniel Stenberg, 2021. **What happened.** The author of `curl` counted: 51 of 98 security holes came from C. It is an honest correction of what the same author had written before. **Why it matters here.** You can name each of the five groups now. **Look for** what the team changed in the code, without leaving C.
