---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 19 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — the trap

- **[Assertions should be more debugger-oriented](https://nullprogram.com/blog/2022/06/26/)** — Chris Wellons, 2022. **What happened.** The author had the habit of taking a debugger only as the last resort. After a month of practice, one thing was still annoying: a failed `assert` stops far away from the mistake. The answer is a trap instruction. **Why it matters here.** The trap is in the source this time, and no tool has to exchange a byte. **Look for** what the program does when this trap is reached and no debugger is there.
- **[How debuggers work: Part 1](https://eli.thegreenplace.net/2011/01/23/how-debuggers-work-part-1)** — Eli Bendersky, 2011. **What happened.** The author let a tiny program run instruction by instruction and counted. The number was far larger than expected. **Why it matters here.** You have read the same surprise in this Lesson: 109,181 steps. **Look for** the number, and for the two changes that made it small.
- **[Debugging Behind the Iron Curtain](https://www.jakepoz.com/debugging-behind-the-iron-curtain/)** — Jake Poznanski, 2010. **What happened.** In 1986 a computer at a railway station crashed only on some nights. The reason was not in the program, but in what the trains carried. **Why it matters here.** It is the reason why somebody lets a program check its own bytes. **Look for** the first thing that Sergei wrote down before he had any theory.

## Lesson 02 — going on

- **[Lisping at JPL](https://flownet.com/gat/jpl-lisp.html)** — Ron Garret, 2002. **What happened.** In 1999 a program in the spacecraft Deep Space 1 had a mistake that no test on the ground had shown. The team found and repaired it while the program was 100 million miles away. **Why it matters here.** There, stopping the program and starting it again is no simple answer. **Look for** the tool that was already on board, in the part "Remote Agent".
- **[Continuing and Stepping](https://sourceware.org/gdb/current/onlinedocs/gdb.html/Continuing-and-Stepping.html)** — GDB manual. **What happened.** The page describes what each command does, up to the next stop. **Why it matters here.** One sentence about `continue` is this whole Lesson: breakpoints at the place where you stand "are bypassed". **Look for** what `continue 3` does at a breakpoint, and calculate how many stops the program makes for it.

## Lesson 03 — names and addresses

- **[Profiler adventures: resolving symbol addresses is hard!](https://jvns.ca/blog/2018/01/09/resolving-symbol-addresses/)** — Julia Evans, 2018. **What happened.** The author wanted to find one symbol in a running program and met three problems, one after the other. **Why it matters here.** The first one is this Lesson. **Look for** the third one: it is a case in which "the line with offset 0" is not enough.
- **[How does gdb work?](https://jvns.ca/blog/2016/08/10/how-does-gdb-work/)** — Julia Evans, 2016. **What happened.** The author asked `gdb` for a variable of a running program, and then did each of its steps by hand. **Why it matters here.** You see what comes after the address: types and fields, from the DWARF data. **Look for** the system calls with which `gdb` reads the memory.

## Lesson 04 — the stack

- **[The Return of the Frame Pointers](https://www.brendangregg.com/blog/2024-03-17/the-return-of-the-frame-pointers.html)** — Brendan Gregg, 2024. **What happened.** In 2004 `gcc` stopped using `rbp` as a frame pointer, to win one register. For almost twenty years, many tools showed broken lists of callers. **Why it matters here.** A small setting of a compiler decided whether your optional Task works. **Look for** the reason that was good for 32-bit processors and weak for 64-bit ones.
- **[Redis Crashes](https://antirez.com/news/43)** — Salvatore Sanfilippo, 2012. **What happened.** The author of a database got crash reports that nobody could explain. So the program learned to write down its stack and its registers, and later to test the memory of the computer too. **Why it matters here.** It is the design of this Chapter, in a program that very many people use. **Look for** the moment at which the program tests the memory, and for the reason why the first idea, to test a little all the time, was thrown away.
- **[How to rescue a broken stack trace on x64](https://devblogs.microsoft.com/oldnewthing/20130906-00/?p=3303)** — Raymond Chen, 2013. **What happened.** On Windows there is no chain of `rbp`. The author shows how to find the way back by hand when the debugger gives up. **Why it matters here.** It is the walk of the Lesson without the help of a frame pointer. **Look for** what the author uses to choose between two numbers that both look like return addresses.

## After the Tasks

- **[How debuggers work: Part 2](https://eli.thegreenplace.net/2011/01/27/how-debuggers-work-part-2-breakpoints)** — Eli Bendersky, 2011. **What happened.** The author built a breakpoint with the same calls as you. **Why it matters here.** It is your Task 1 in another form. **Look for** the program with which it is tested, and say whether it would notice that a breakpoint works only once.
- **[Writing a Linux Debugger, Part 2](https://tartanllama.xyz/posts/writing-a-linux-debugger/breakpoints/)** — Sy Brand, 2017. **What happened.** In ten parts, a small debugger with lines and variables is written in C++. **Why it matters here.** The later parts are the way from your `dbg` to a real one. **Look for** the test at the end: how does the reader find the address, and why do you not need that any more?
- **[Debugging Forks](https://sourceware.org/gdb/current/onlinedocs/gdb.html/Forks.html)** — GDB manual. **What happened.** The page explains what `gdb` does when a program makes a child, and what can happen to such a child. Read it after the Experiment, because it contains a result. **Why it matters here.** It names the last question of your Experiment. **Look for** the trick with `sleep`.
