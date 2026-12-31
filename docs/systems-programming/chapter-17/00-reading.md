---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 17 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — four steps

- **[Division](https://xania.org/202512/06-dividing-to-conquer)** — Matt Godbolt, 2025. **What happened.** The author of a website that shows the assembly of any C code wrote one short article per day in December. This one is about dividing by 512. **Why it matters here.** You saw a division disappear. He explains the price that the compiler avoids. **Look for** the reason why the compiler writes four instructions where you expected one, and the word in the C code that makes three of them unnecessary.

- **[You can't fool the optimiser](https://xania.org/202512/03-more-adding-integers)** — Matt Godbolt, 2025. **What happened.** The author wrote four functions that add two numbers, each in a stranger way than the one before, one with a loop and one that calls itself. The compiler made the same single instruction of all four. **Why it matters here.** After step 2 nobody can say how the source looked. **Look for** how the compiler notices that they are equal. It has no list of silly ways to add.

## Lesson 02 — ELF

- **[How is a binary executable organized? Let's explore it!](https://jvns.ca/blog/2014/09/06/how-to-read-an-executable/)** — Julia Evans, 2014. **What happened.** The author opened a small program in a text editor, saw nonsense with a few words in it, and then took it apart with tools. **Why it matters here.** It is the walk of the Lesson with another program. **Look for** the difference between a symbol, a section and a segment. The last one comes in Lesson 05.
- **[PSA: don't run 'strings' on untrusted files](https://lcamtuf.blogspot.com/2014/10/psa-dont-run-strings-on-untrusted-files.html)** — Michal Zalewski, 2014. **What happened.** `strings` prints the readable texts in a file. Security people used it as the harmless first look at an unknown program. The author fed it with damaged files, and it wrote to a memory address that stood in the file. **Why it matters here.** This is the reason for the damaged files in the tests of Task 1. **Look for** the thing that `strings` did with the file although nobody needed it.

## Lesson 03 — linking

- **[Library order in static linking](https://eli.thegreenplace.net/2013/07/09/library-order-in-static-linking)** — Eli Bendersky, 2013. **What happened.** The author explains one confusing error from the beginning, and then builds two libraries that need each other. **Why it matters here.** It continues where the Lesson stops. **Look for** the quiz after the first circle. Answer it with a list of wanted names.
- **[Linkers part 1](https://www.airs.com/blog/archives/38)** — Ian Lance Taylor, 2007. **What happened.** Somebody who wrote his first linker in 1988 worked on a new one, noticed that few programmers know what a linker does, and started a series of articles. **Why it matters here.** Finding names is a large part of the work, as in section 3 of the Lesson. **Look for** where his first linker kept all the names, and the one goal that all his linkers share.

## Lesson 04 — shared libraries

- **[Glibc change exposing bugs](https://lwn.net/Articles/414467/)** — LWN, 2010. **What happened.** People with a new Linux version heard broken sound on websites. Nobody had touched the player. The C library had a faster `memcpy`, and the player used it in a way that the manual page forbids. The report was closed as "not a bug". **Why it matters here.** A shared library was improved, and old programs broke. **Look for** the rule that the player ignored. Then decide who should repair what.
- **[Debugging a weird 'file not found' error](https://jvns.ca/blog/2021/11/17/debugging-a-weird--file-not-found--error/)** — Julia Evans, 2021. **What happened.** A program in a container did not start: file not found. `ls` showed the file. **Why it matters here.** It is one of the three failures, found step by step. **Look for** the tool that finally showed the missing name, and the two different repairs.
- **[Issue 43246](https://github.com/nodejs/node/issues/43246)** — Node.js, 2022. **What happened.** The makers of Node.js moved to a newer build computer for version 18. After that, the finished program did not start on several older Linux systems that were still in use. **Why it matters here.** You know Node, and now you can read this discussion. **Look for** the version of the C library that was needed, and compare it with yours: `ldd --version`.
- **[backdoor in upstream xz/liblzma](https://www.openwall.com/lists/oss-security/2024/03/29/4)** — Andres Freund, 2024. **What happened.** An engineer wondered why logging in with `ssh` took half a second longer than before. He followed the time into a small compression library, and found hidden code in it that somebody had placed there on purpose. **Why it matters here.** The code stepped in while the dynamic linker was filling the table of addresses. **Look for** the list of conditions under which it stays quiet. You know one of the variables from the Lesson. Why would the author of the code avoid it?

## Lesson 05 — loading

- **[How programs get run: ELF binaries](https://lwn.net/Articles/631631/)** — David Drysdale, 2015. **What happened.** The article follows the kernel from `execve` to the first instruction of the program. **Why it matters here.** It is section 3 of the Lesson from the other side. **Look for** what the kernel does when it finds a `PT_INTERP` entry, and skip the parts with too much code.
- **[Teensy ELF Executables](https://www.muppetlabs.com/~breadbox/software/tiny/teensy.html)** — Brian Raiter. **What happened.** The author wanted the smallest program that Linux still starts, and threw away one part of the file after the other. **Why it matters here.** You see which fields the kernel really reads. **Look for** the moment when the section headers disappear, and the size at the end.

## After the Tasks

- **[Breakpad symbol files](https://chromium.googlesource.com/breakpad/breakpad/+/master/docs/symbol_files.md)** — Breakpad, a library for crash reports. **What happened.** Programs on the computers of users have no symbols. So the makers keep a text file with addresses, sizes and names at home, and translate each report there. **Why it matters here.** It is the plan of this Chapter's design. **Look for** the record `FUNC`. Which three of its fields are in your `symbol`, and from where are the addresses counted?
- **[nm.c](https://github.com/openbsd/src/blob/master/usr.bin/nm/nm.c)** and **[elf.c](https://github.com/openbsd/src/blob/master/usr.bin/nm/elf.c)** — OpenBSD. **What happened.** The tool splits the work as you did: one file knows the format, the other sorts and prints. **Why it matters here.** Compare its checks with yours. **Look for** the word `pledge` in `nm.c`. It gives up rights at the start. Why does a tool that reads unknown files do that?
