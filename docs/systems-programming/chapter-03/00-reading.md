---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 03 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — addresses

- **[Pointers](https://beej.us/guide/bgc/html/split/pointers.html)** — Brian Hall, "Beej's Guide to C", undated. **What happened.** A well-known free book explains the topic that most beginners fear, with many small examples. **Why it matters here.** A second explanation in other words often helps. **Look for** the part about passing pointers to functions, and compare it with the closing time.
- **[Learning C with gdb](https://www.recurse.com/blog/5-learning-c-with-gdb)** — Alan O'Donnell, 2012. **What happened.** The author used a debugger to ask C questions, and not to find bugs. **Why it matters here.** You can print the type, the size and the address of anything without writing a line of code. **Look for** the experiment that shows how an array differs from a pointer. It also prepares Lesson 02.

## Lesson 02 — arrays

- **[Preliminary Post Incident Review](https://www.crowdstrike.com/en-us/blog/falcon-content-update-preliminary-post-incident-report/)** — CrowdStrike, 2024. **What happened.** A security program received a new data file, read outside of its memory, and Windows computers around the world crashed. **Why it matters here.** One read past the end was enough. **Look for** the check that should have stopped the file, and why it did not.
- **[Incident report on memory leak caused by Cloudflare parser bug](https://blog.cloudflare.com/incident-report-on-memory-leak-caused-by-cloudflare-parser-bug/)** — Cloudflare, 2017. **What happened.** A pointer jumped over the end of an array, and pages of some customers contained private data of others. **Why it matters here.** The loop compared with `==` where `>=` would have caught it. **Look for** why the old mistake became visible only after a change elsewhere.
- **[The Heartbleed Bug](https://heartbleed.com/)** — Codenomicon and Google, 2014. **What happened.** Anybody could ask a server for more bytes than there were, and it sent what lay behind. **Why it matters here.** There was no crash and no trace. **Look for** what the finders could steal from their own server.

## Lesson 03 — C strings

- **[How I cut GTA Online loading times by 70%](https://nee.lv/2021/02/28/How-I-cut-GTA-Online-loading-times-by-70/)** — t0st, 2021. **What happened.** A player wondered why a famous game needed six minutes to start, and found that it counted the length of one huge text again and again. **Why it matters here.** It is the expensive `strlen` from section 5, in a game that millions of people play. **Look for** how the author found it without the source code. The second problem belongs to Chapter 05.
- **[Strings](https://beej.us/guide/bgc/html/split/strings.html)** — Brian Hall, "Beej's Guide to C", undated. **What happened.** The same book on strings. **Why it matters here.** It shows the two ways to use text in quotes side by side. **Look for** what happens when you change the wrong one. The page contains a solution to a part of Task 1, so read it after that Task.

## Lesson 04 — the stack

- **[Where the top of the stack is on x86](https://eli.thegreenplace.net/2011/02/04/where-the-top-of-the-stack-is-on-x86/)** — Eli Bendersky, 2011. **What happened.** Programmers kept arguing about whether the stack grows up or down, so the author drew it. **Why it matters here.** The figures show the return address, which our drawing leaves out. **Look for** which end is called "top", and why.
- **[How to look at the stack with gdb](https://jvns.ca/blog/2021/05/17/how-to-look-at-the-stack-in-gdb/)** — Julia Evans, 2021. **What happened.** The author wrote too long a text into an array and looked at the bytes that ran over the end. **Why it matters here.** You see frames as real memory. **Look for** the message that ends the program, and what has to be damaged before it appears.

## Lesson 05 — dead variables

- **[Eliminating Memory Safety Vulnerabilities at the Source](https://security.googleblog.com/2024/09/eliminating-memory-safety-vulnerabilities-Android.html)** — Google, 2024. **What happened.** In 2019, 76 percent of the security holes in Android were memory mistakes. Five years later it was 24 percent. **Why it matters here.** Dangling pointers and reads past the end belong to this group. **Look for** why the number fell although the old code was not rewritten.
- **[Lifetime](https://en.cppreference.com/c/language/lifetime)** — cppreference, undated. **What happened.** A reference page states the rule in a few exact sentences. **Why it matters here.** Practise reading exact language on something you already understand. **Look for** the sentence about a pointer to an object whose lifetime has ended.

## Lesson 06 — the debugger

- **[How to get a core dump for a segfault on Linux](https://jvns.ca/blog/2018/04/28/debugging-a-segfault-on-linux/)** — Julia Evans, 2018. **What happened.** A program crashed on a server, and the author spent a week learning how to look at it afterwards. **Why it matters here.** The kernel can save the memory of a crashed program into a file, and `gdb` opens it. **Look for** what the author had to switch on first.
- **[What does debugging a program look like?](https://jvns.ca/blog/2019/06/23/a-few-debugging-resources/)** — Julia Evans, 2019. **What happened.** The author found that hardly anybody describes how people really search for bugs, and collected advice and open questions. **Why it matters here.** Our rule was "first the guess, then the place". **Look for** what others do before they have a guess.

## After the Tasks

- **[cut.c](https://github.com/openbsd/src/blob/master/usr.bin/cut/cut.c)** — OpenBSD, since 1989. **What happened.** A `cut` that has been in daily use for decades. **Why it matters here.** You can read all of it. **Look for** how it stores the wanted fields, and what it does with a line of any length.
- **[Yes C is unsafe, but…](https://daniel.haxx.se/blog/2017/03/30/yes-c-is-unsafe-but/)** — Daniel Stenberg, 2017. **What happened.** The author of `curl` defends that this tool is written in C, although a part of its security holes came from C. **Why it matters here.** You now know the traps yourself. **Look for** the best argument against the author, and whether the text answers it.
