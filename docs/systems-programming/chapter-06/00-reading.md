---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 06 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — system calls

- **[strace Wow Much Syscall](https://www.brendangregg.com/blog/2014-05-11/strace-wow-much-syscall.html)** — Brendan Gregg, 2014. **What happened.** A performance engineer collected useful lines for `strace`, and measured how much it slows a program down. **Why it matters here.** You will want to use `strace` on a real server one day. **Look for** the worst case he found, and calculate how long a second would become.
- **[A zine about strace](https://jvns.ca/blog/2015/04/14/strace-zine/)** — Julia Evans, 2015. **What happened.** The author wrote a small booklet to teach people how to find errors with one tool. **Why it matters here.** It shows other uses than the one in this Lesson. **Look for** one option that you would have needed for the panel.

## Lesson 02 — descriptors

- **[open(2)](https://man7.org/linux/man-pages/man2/open.2.html)** — Linux manual pages. **What happened.** This page explains in its first paragraphs what a descriptor is and which number you get. **Why it matters here.** You can now read a page of section 2. **Look for** the term "open file description". It is the note in the kernel from the figure.
- **[Bash redirects](https://wizardzines.com/comics/redirects/)** — Julia Evans. **What happened.** One page with drawings shows what `<`, `>`, `2>` and `2>&1` do. **Why it matters here.** Each sign puts another note behind the number 0, 1 or 2. **Look for** the sign that names a descriptor instead of a file, and say which line of the table changes.

## Lesson 03 — short counts

- **[write(2)](https://man7.org/linux/man-pages/man2/write.2.html)** — Linux manual pages. **What happened.** The page describes when `write` takes fewer bytes than you offered. **Why it matters here.** It is the contract that your `write_all` builds on. **Look for** the largest number of bytes that one call can move.
- **[Worse Is Better](https://www.dreamsongs.com/WIB.html)** — Richard P. Gabriel, 1991. **What happened.** Two system builders met and argued about a call that is interrupted. One wanted the kernel to solve it. Unix gave the program an error code instead, and let it try again. **Why it matters here.** This decision is the reason for the word `EINTR` in your code. **Look for** the section "The Rise of Worse is Better", and decide whose side you take.

## Lesson 04 — buffers

- **[Why pipes sometimes get "stuck": buffering](https://jvns.ca/blog/2024/11/29/why-pipes-get-stuck-buffering/)** — Julia Evans, 2024. **What happened.** For years the author saw pipelines that printed nothing, and accepted it. A closer look at the tools then showed the reason. **Why it matters here.** It is section 5 of the Lesson with real tools. **Look for** the list of tools that do not collect their output. You are building two of them.
- **[A Little Story about the `yes` Unix Command](https://endler.dev/2017/yes/)** — Matthias Endler, 2017. **What happened.** `yes` prints the letter y for ever. The author rewrote it, and the first version was far slower than the old one. **Why it matters here.** Each step in the article removes system calls. **Look for** the size of the buffer at the end.

## Lesson 05 — writing safely

- **[PostgreSQL's fsync() surprise](https://lwn.net/Articles/752063/)** — LWN, 2018. **What happened.** The makers of a database believed that a good answer from `fsync` means that all earlier data is safe. Then they learned that the kernel could throw away data after an error, and that the message about it could get lost. **Why it matters here.** It happens between the second and the third layer. **Look for** what the developers wanted the kernel to do instead.
- **[Files are hard](https://danluu.com/file-consistency/)** — Dan Luu, 2015. **What happened.** The author collected studies about programs that write files. Most of the tested programs had errors, among them well-known databases and `git`. **Why it matters here.** It begins with your question: how do I replace the content of a file so that nobody ever finds half of it? **Look for** the most frequent wrong assumption about the order of calls.

## After the Tasks

- **[cat.c](https://github.com/openbsd/src/blob/master/bin/cat/cat.c)** — OpenBSD, since 1989. **What happened.** The tool has two ways: a fast one with raw blocks, and a slow one for options such as line numbers. **Why it matters here.** The fast one is your Task 2. **Look for** how it decides on the size of its block.
- **[cp, utils.c](https://github.com/openbsd/src/blob/master/bin/cp/utils.c)** — OpenBSD, since 1991. **What happened.** The function `copy_file` does what you have written in Task 3, and more. **Why it matters here.** Compare the order of the checks with yours. **Look for** the case that your version does not know, and that a comment calls "force mode".
