---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 21 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — threads

- **[A comic about threads](https://wizardzines.com/comics/threads/)** — Julia Evans. **What happened.** One page with drawings shows two threads that use the same memory. **Why it matters here.** It has the shared and the own parts of section 3 in one picture. **Look for** the wrong result, and say which step came too early.
- **[Measuring context switching and memory overheads for Linux threads](https://eli.thegreenplace.net/2018/measuring-context-switching-and-memory-overheads-for-linux-threads/)** — Eli Bendersky, 2018. **What happened.** The author had often heard that threads are expensive, and measured it. One test starts 10,000 threads. **Why it matters here.** You can now say what the 8 MB stack of each thread really costs. **Look for** the difference between virtual and real memory in that test, and explain it with Chapter 15.

## Lesson 02 — lost updates

- **[Tracking the Blackout bug](https://www.theregister.com/security/2004/04/08/tracking-the-blackout-bug/1431138)** — Kevin Poulsen, The Register, 2004. **What happened.** In August 2003, an alarm program in a control room in Ohio stopped without a word. Two processes had written to the same data at the same moment. The people in the room did not know that lines were failing, and about 50 million people lost their electricity. **Why it matters here.** It is a race with other causes around it, and it was found only after weeks. **Look for** the number of hours that the software had run without this error, and what the manufacturer says about more testing.
- **[Therac-25](https://en.wikipedia.org/wiki/Therac-25)** — Wikipedia. **What happened.** Between 1985 and 1987, a machine for radiation therapy gave at least six patients far too much radiation. One of the errors appeared only if an experienced operator changed the input within 8 seconds. **Why it matters here.** The order of two actions decided over life and death. **Look for** what the older models had as protection, apart from software.
- **[Operating Systems: Three Easy Pieces, Chapter 26](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-intro.pdf)** — Remzi and Andrea Arpaci-Dusseau. **What happened.** A free textbook introduces threads with a counter that is wrong. **Why it matters here.** It tells Lesson 02 again with other words and more steps. **Look for** the figure with the two threads and their registers, and compare it with your table.

## Lesson 03 — locks and invariants

- **[Race Condition vs. Data Race](https://blog.regehr.org/archives/490)** — John Regehr, 2011. **What happened.** A professor saw that even experts mix up two terms. He wrote four versions of a money transfer to show the difference. **Why it matters here.** His second version has the same error as the two halls. **Look for** the invariant that he names, and the version that has a data race and still no wrong result.
- **[Hacking Starbucks for unlimited coffee](https://sakurity.com/blog/2015/05/21/starbucks.html)** — Egor Homakov, 2015. **What happened.** A security tester moved the same 5 dollars twice between gift cards, because two requests arrived together. He told the company and paid the money back. **Why it matters here.** It is a check and an action with a gap in between. **Look for** the solution that he calls the only right one. Never try such a thing on a site that is not yours.

## Lesson 04 — splitting work

- **[Locks Aren't Slow; Lock Contention Is](https://preshing.com/20111118/locks-arent-slow-lock-contention-is/)** — Jeff Preshing, 2011. **What happened.** The author measured what happens when threads hold a lock for a longer and longer part of their time. **Why it matters here.** Tomas's loop holds it nearly all the time. **Look for** the percentage above which several threads are slower than one.
- **[Amdahl's law](https://en.wikipedia.org/wiki/Amdahl%27s_law)** — Wikipedia. **What happened.** In 1967, Gene Amdahl presented an argument about the limits of more processors. **Why it matters here.** It is the third reason why the lines in the figure bend. **Look for** the highest speed-up if 95 percent of the work can be shared.

## Lesson 05 — the race detector

- **[Introducing the Go Race Detector](https://go.dev/blog/race-detector)** — Dmitry Vyukov and Andrew Gerrand, 2013. **What happened.** The language Go got a detector built on ThreadSanitizer, and it found 42 races in Go's own library. **Why it matters here.** The report looks like yours. **Look for** the first example, and find the missing order before you read the explanation.
- **[How to miscompile programs with "benign" data races](https://www.usenix.org/legacy/event/hotpar11/tech/final_files/Boehm.pdf)** — Hans-J. Boehm, 2011. **What happened.** Many programmers believed that some data races are harmless. The author shows how a compiler can turn such code into a wrong program. **Why it matters here.** It explains why C is so strict. Difficult, so read only the introduction and one example. **Look for** what can go wrong even if two threads write the same value.
- **[Concurrency bugs should fear the big bad data-race detector](https://lwn.net/Articles/816850/)** — Marco Elver, Paul E. McKenney and others, LWN, 2020. **What happened.** The Linux kernel got a detector of its own. **Why it matters here.** It works in another way than yours. **Look for** the section on the difference between data races and race conditions.

## After the Tasks

- **[Beating C with 70 Lines of Go](https://ajeetdsouza.github.io/blog/posts/beating-c-with-70-lines-of-go/)** — Ajeet D'Souza, 2019. **What happened.** The author built `wc` step by step and ended with a version that uses all cores. **Why it matters here.** Counting words across the border of two pieces is harder than counting lines. **Look for** what each piece hands over, and compare it with your optional Task.
- **[Node.js race conditions](https://nodejsdesignpatterns.com/blog/node-js-race-conditions/)** — Luciano Mammino, 2021. **What happened.** The author shows a lost update in JavaScript, where only one thread runs your code. **Why it matters here.** It answers a part of the Transfer Exercise, so open it only after the Mastery Gate. **Look for** the reason why a mutex inside the program is not enough when several processes run.
