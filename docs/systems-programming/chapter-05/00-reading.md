---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 05 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — gaps in a struct

- **[Poke-a-hole and friends](https://lwn.net/Articles/335942/)** — LWN, 2009. **What happened.** A developer of the Linux kernel wrote a tool that finds the gaps in every struct of a finished program. **Why it matters here.** Its output is your drawing from the micro-exercise. **Look for** the same struct on a 32-bit and on a 64-bit system, and count the holes.
- **[Struct declaration](https://en.cppreference.com/c/language/struct)** — cppreference, undated. **What happened.** The reference page lists what C guarantees about a struct, and what it leaves to the compiler. **Why it matters here.** You can check each sentence of this Lesson. **Look for** what it says about a gap **before** the first field.

## Lesson 02 — linked nodes

- **[Linked lists, pointer tricks and good taste](https://github.com/mkirchner/linked-list-good-taste)** — Marc Kirchner, undated. **What happened.** Linus Torvalds once showed two ways to remove a node, and called one of them "good taste". The author explains the difference step by step. **Why it matters here.** The special case "it is the first node" disappears with a pointer to a pointer. **Look for** the drawing in which the pointer does not point to a node.
- **[C++ benchmark: std::vector vs std::list](https://baptiste-wicht.com/posts/2012/11/cpp-benchmark-vector-vs-list.html)** — Baptiste Wicht, 2012. **What happened.** The author measured cases in which the linked list should win by the textbook. Often it lost. **Why it matters here.** It is our table with three rows, with many more cases. **Look for** what must be true of the elements before the list wins.

## Lesson 03 — many files

- **[The SQLite Amalgamation](https://sqlite.org/amalgamation.html)** — SQLite documentation, undated. **What happened.** SQLite is written in more than 100 files, and a script joins them into a single one before the release. **Why it matters here.** It looks like the opposite of this Lesson, and there are good reasons for it. **Look for** the gain in speed, and who has to work with the big file.
- **[Why Include What You Use](https://github.com/include-what-you-use/include-what-you-use/blob/master/docs/WhyIWYU.md)** — include-what-you-use project, undated. **What happened.** In large projects, headers include headers that include headers. Nobody dares to remove one. **Why it matters here.** Your project has three headers, and this is how it goes on. **Look for** why removing an `#include` in one file can break a file far away.

## Lesson 04 — hashing

- **[How I cut GTA Online loading times by 70%](https://nee.lv/2021/02/28/How-I-cut-GTA-Online-loading-times-by-70/)** — t0st, 2021. **What happened.** You may have read the first half in Chapter 03. The second half is about a list of 63,000 items that is searched from the front for every new one. **Why it matters here.** It is the tool from section 1, in a famous game. **Look for** the number of comparisons, and calculate it yourself first.
- **[RFC 9923, The FNV Non-Cryptographic Hash Algorithm](https://www.rfc-editor.org/rfc/rfc9923.html)** — Fowler, Noll, Vo and Eastlake, 2026. **What happened.** The function has been used for more than 30 years, and now it has an official description. **Why it matters here.** You find the two large numbers and where they come from. **Look for** the list of cases in which you should not use it.

## Lesson 05 — growing

- **[oCERT-2011-003](https://www.ocert.org/advisories/ocert-2011-003.html)** — oCERT, 2011. **What happened.** With prepared requests, anybody could keep a web server at 100% CPU for up to several hours. All keys in them had the same hash. Many languages were affected at once. **Why it matters here.** It is the limit at the end of Lesson 04, used as an attack. **Look for** the year in which the problem was first described.
- **[Faster Go maps with Swiss Tables](https://go.dev/blog/swisstable)** — Go, 2025. **What happened.** The language Go replaced its hash table by a new kind without chains. **Why it matters here.** You can follow the first half with what you know now. **Look for** how Go avoids one long pause when a large table grows.
- **[A new hash table](https://valkey.io/blog/new-hash-table/)** — Valkey, 2025. **What happened.** This database is one big hash table, and its authors saved 20 to 30 bytes for each key by removing pointers. **Why it matters here.** Count the pointers for one key in your table. **Look for** the drawing of the old version. It should look familiar.

## After the Tasks

- **[uniq.c](https://github.com/openbsd/src/blob/master/usr.bin/uniq/uniq.c)** — OpenBSD, since 1989. **What happened.** A whole tool in one short file. **Why it matters here.** You can now read every line of it. **Look for** how many lines it keeps in memory at the same time, and compare that with `tally`.
- **[hashtable.h](https://github.com/torvalds/linux/blob/master/include/linux/hashtable.h)** — Linux kernel. **What happened.** The kernel uses hash tables with a fixed number of buckets, and with chains whose links lie inside the records. **Why it matters here.** It leaves out something that your table has. **Look for** the comment that says so, and think about why it is a good choice there.
