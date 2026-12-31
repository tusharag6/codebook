---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 01 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — from text to program

- **[Hello, World!](https://beej.us/guide/bgc/html/split/hello-world.html)** — Beej's Guide to C, undated. **What happened.** The author explains the same five lines as this Lesson, and jokes about each of them. **Why it matters here.** A second explanation helps when the first did not click. **Look for** the two stages that run when you type `gcc`.
- **[curl is C](https://daniel.haxx.se/blog/2017/03/27/curl-is-c/)** — Daniel Stenberg, 2017. **What happened.** People kept asking why the download tool `curl` is not rewritten in a newer language. Its author answered them all at once. **Why it matters here.** It is a tool like yours that runs almost everywhere. **Look for** what a library in another language would force on everybody who uses it.

## Lesson 02 — what C leaves out

- **[Why Is SQLite Coded In C](https://sqlite.org/whyc.html)** — SQLite, undated. **What happened.** The team of the most widespread database explains a choice made in the year 2000. **Why it matters here.** It lists the seven functions the smallest build needs from outside. You meet several of them in this Module. **Look for** the conditions under which they would think about Rust.
- **[Yes, C is unsafe, but…](https://daniel.haxx.se/blog/2017/03/30/yes-c-is-unsafe-but/)** — Daniel Stenberg, 2017. **What happened.** The answer above started an argument, and this is the reply. **Why it matters here.** It takes the weak side of C seriously. **Look for** why he does not want a project judged by its number of known security problems.

## Lesson 03 — warnings

- **[Apple's SSL/TLS bug](https://www.imperialviolet.org/2014/02/22/applebug.html)** — Adam Langley, 2014. **What happened.** One line, `goto fail;`, stood twice. iPhones and Macs then accepted secure connections without really checking the signature. **Why it matters here.** The compilers of that day said nothing, even with `-Wall`. **Look for** the short program near the end, and compile it with your `gcc` and `-Wall -Wextra`.
- **[Compiler Options Hardening Guide for C and C++](https://best.openssf.org/Compiler-Hardening-Guides/Compiler-Options-Hardening-Guide-for-C-and-C++.html)** — OpenSSF, updated regularly. **What happened.** Several companies agreed on one list of options for safer programs. **Why it matters here.** Your Makefile uses a small part of that list. **Look for** the advice for old projects that drown in warnings.

## Lesson 04 — words from the command line

- **[Everyone quotes command line arguments the wrong way](https://learn.microsoft.com/en-us/archive/blogs/twistylittlepassagesallalike/everyone-quotes-command-line-arguments-the-wrong-way)** — Microsoft, 2011. **What happened.** On Windows a program receives one text and cuts it into words itself, so other programs have to guess how. **Why it matters here.** It shows how much work the Linux way saves you. **Look for** the test program at the start. You wrote the same one.
- **[Command Line Interface Guidelines](https://clig.dev/)** — four authors, undated. **What happened.** People who build well-known tools collected their rules. **Why it matters here.** Helpful for this Chapter's design part. **Look for** what they say about a tool that is started with no words at all.

## Lesson 05 — make and tests

- **[How SQLite Is Tested](https://sqlite.org/testing.html)** — SQLite, updated with each version. **What happened.** The database has about 156,000 lines of code and 590 times as much test code. **Why it matters here.** It shows how far the idea of a small test can go. **Look for** what they do to check the tests themselves.
- **[The Missing Semester: Shell](https://missing.csail.mit.edu/2026/course-shell/)** — MIT, 2026. **What happened.** The same lecture as in Chapter 00, whose later part is about scripts and conditions. **Why it matters here.** Rules in a Makefile are small scripts. **Look for** one thing you skipped the first time.

## After the Tasks

- **[echo.c from OpenBSD](https://github.com/openbsd/src/blob/master/bin/echo/echo.c)** — OpenBSD, since 1989. **What happened.** A system that values simple code keeps an `echo` whose main part fits on one screen. **Why it matters here.** It solves the same task as yours. **Look for** how it decides about the space, and what else it does before it starts.
- **[An update on rust-coreutils](https://discourse.ubuntu.com/t/an-update-on-rust-coreutils/80773)** — Ubuntu, 2026. **What happened.** The `echo` in your `/usr/bin` was written in Rust in recent years. **Why it matters here.** It explains why your manual page looks different from many on the web. **Look for** what the auditors examined.
