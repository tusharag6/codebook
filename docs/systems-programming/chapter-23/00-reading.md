---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 23 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — atomic operations

- **[Rust Atomics and Locks, Chapter 2](https://mara.nl/atomics/atomics.html)** — Mara Bos. **What happened.** The author helps to build the standard library of Rust and has put a whole book about this subject on the web. **Why it matters here.** The names are nearly the same as in C, and the examples are small. **Look for** the example that gives out numbers and must not run over the end. It is your gym with another story.
- **[An Introduction to Lock-Free Programming](https://preshing.com/20120612/an-introduction-to-lock-free-programming/)** — Jeff Preshing, 2012. **What happened.** The author draws a map of the whole subject for beginners. **Why it matters here.** It says what lock-free really promises, and what it does not. **Look for** the question that decides whether a program is lock-free, and ask it about `take_key`.

## Lesson 02 — memory order

- **[This Is Why They Call It a Weakly-Ordered CPU](https://preshing.com/20121019/this-is-why-they-call-it-a-weakly-ordered-cpu/)** — Jeff Preshing, 2012. **What happened.** The author built a lock without the right order and ran it on a telephone. Additions were lost. **Why it matters here.** On an ordinary PC you cannot see this error. **Look for** the reason why he had to use his phone.
- **[Memory Reordering Caught in the Act](https://preshing.com/20120515/memory-reordering-caught-in-the-act/)** — Jeff Preshing, 2012. **What happened.** The two guards of section 4, as a complete program in C++. **Why it matters here.** You can build it and count for yourself. **Look for** the two ways in which the author makes the reordering disappear.
- **[Hardware Memory Models](https://research.swtch.com/hwmm)** — Russ Cox, 2021. **What happened.** One of the makers of Go explains in a long article what processors promise. **Why it matters here.** It shows as pictures why x86 and ARM behave differently. **Look for** the picture with a queue in front of the memory, and find the guards in it.

## Lesson 03 — deadlock

- **[A Rust match made in hell](https://fasterthanli.me/articles/a-rust-match-made-in-hell)** — Amos Wenger, 2022. **What happened.** A program of the author stood still. He had expected everything except one harmless line. **Why it matters here.** It needs only one thread. **Look for** the moment at which the lock is given back, and compare it with what you would have guessed.
- **[Runtime locking correctness validator](https://www.kernel.org/doc/html/latest/locking/lockdep-design.html)** — Linux kernel documentation. **What happened.** The kernel has thousands of locks. It checks their order by itself while it runs. **Why it matters here.** It is the circle report of the race detector for a whole operating system. **Look for** the section "Proof of 100% correctness", and say what exactly is proved.

## Lesson 04 — starvation

- **[Ticket spinlocks](https://lwn.net/Articles/267968/)** — Jonathan Corbet, 2008. **What happened.** On a computer with 8 cores, some threads got a lock up to a million times unfairly. The kernel then got locks with numbers. **Why it matters here.** It is section 1 in the most important program of your computer. **Look for** the two halves of the number, and for the doubts in the comments.
- **[Go, issue 13086](https://github.com/golang/go/issues/13086)** — Russ Cox, 2015. **What happened.** In a tiny program, one thread often waited more than 100 seconds for a lock that was given back 10,000 times per second. **Why it matters here.** You can follow how experts argue about fair against fast, with numbers. **Look for** the trick with a second lock, and explain why it helps.
- **[False Sharing](https://mechanical-sympathy.blogspot.com/2011/07/false-sharing.html)** — Martin Thompson, 2011. **What happened.** The author let threads count side by side in Java and drew the times. **Why it matters here.** It is your Experiment on another computer. **Look for** the way in which he keeps the numbers apart, in a language without addresses.

## Lesson 05 — bugs that appear sometimes

- **[Introducing rr Chaos Mode](https://robert.ocallahan.org/2016/02/introducing-rr-chaos-mode.html)** — Robert O'Callahan, 2016. **What happened.** A test of Firefox failed only a few times, and thousands of runs did not show it. The author changed his tool so that it chooses threads in a strange way. **Why it matters here.** It is step 3 of the method as a program. **Look for** the first attempt, and why it could not find this bug.
- **[Using TLA+ in the Real World to Understand a Glibc Bug](https://probablydance.com/2020/10/31/using-tla-in-the-real-world-to-understand-a-glibc-bug/)** — Malte Skarupke, 2020. **What happened.** Sometimes `pthread_cond_signal` of the C library did nothing. It took years until somebody found out. **Why it matters here.** The author does not wait for bad luck. He lets a tool try all orders. **Look for** what such a tool can say about a repair and a test cannot. You do not have to understand the formulas.
- **[Linux futex_wait() bug](https://groups.google.com/g/mechanical-sympathy/c/QbmpZxp6C64)** — Gil Tene, 2015. **What happened.** Programs slept for ever, "in seemingly impossible situations". The author's company had searched in its own code first. **Why it matters here.** The cause was a missing order between two steps, as in Lesson 02. **Look for** the kind of servers on which it appeared, and for the thing that was missing in one function.

## After the Tasks

- **[Common Concurrency Problems](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-bugs.pdf)** — Remzi and Andrea Arpaci-Dusseau. **What happened.** A chapter of a free textbook goes through deadlocks and other errors in real programs. **Why it matters here.** You find your three Tasks in it, with other names. **Look for** a way to prevent deadlock that you have not tried.
- **[Reader/reader blocking in reader/writer locks](https://blog.nelhage.com/post/rwlock-contention/)** — Nelson Elhage, 2019. **What happened.** One slow reader and one writer stop everybody. **Why it matters here.** It is the price of a repair in Task 3. **Look for** the picture in your head that breaks: "readers do not disturb each other".
