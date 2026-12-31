---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 22 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — sleeping until somebody calls

- **[Thread pool work scheduling](https://docs.libuv.org/en/v1.x/threadpool.html)** — libuv documentation. **What happened.** libuv is the library under Node.js. The page describes the threads that wait there for file operations. **Why it matters here.** Your JavaScript programs have had sleeping threads all the time. **Look for** the number of threads that you get without asking, and for the variable that changes it.

- **[pthread_cond_init(3)](https://man7.org/linux/man-pages/man3/pthread_cond_init.3.html)** — Linux manual pages. **What happened.** One page describes all calls of this Lesson, with a short example that waits until x is greater than y. **Why it matters here.** You can now read the contract that your queue builds on. **Look for** what happens to a signal if no thread is waiting.

## Lesson 02 — wake-ups

- **[Spurious wake-ups in Win32 condition variables](https://devblogs.microsoft.com/oldnewthing/20180201-00/?p=97946)** — Raymond Chen, 2018. **What happened.** An engineer at Microsoft explains in a few paragraphs why a thread may wake up for nothing. **Why it matters here.** The first reason is step 4 of your table. **Look for** the second reason, and say why the system may count carelessly in one direction, but never in the other.
- **[Be Aware of the Traps of Condition Variables](https://www.modernescpp.com/index.php/c-core-guidelines-be-aware-of-the-traps-of-condition-variables/)** — Rainer Grimm, 2018. **What happened.** The author shows a small C++ program that sometimes stands still. **Why it matters here.** It is the error of section 4 in another language. **Look for** the program without a condition, and find the moment at which the call gets lost.

## Lesson 03 — bounded queues

- **[Queues Don't Fix Overload](https://ferd.ca/queues-don-t-fix-overload.html)** — Fred Hebert, 2014. **What happened.** The author had seen many teams repair a slow system with a queue, again and again. He explains with drawings of a bathroom sink why the trouble comes back. **Why it matters here.** It is the courier's story for whole companies. **Look for** the two choices that remain, and compare them with your table in section 5.
- **[Avoiding insurmountable queue backlogs](https://aws.amazon.com/builders-library/avoiding-insurmountable-queue-backlogs/)** — David Yanacek, Amazon. **What happened.** An engineer collects what Amazon does when a queue has become too long. **Why it matters here.** A queue has two ways of being, short and hopeless. **Look for** what they do with an entry that is already old when a thread takes it. You need this idea for the design.
- **[Applying Back Pressure When Overloaded](https://mechanical-sympathy.blogspot.com/2012/05/apply-back-pressure-when-overloaded.html)** — Martin Thompson, 2012. **What happened.** The author describes how large trading and web systems behave under too much load. **Why it matters here.** It contains the formula of section 3 with other words. **Look for** who gets the "no" at the end of the chain.

## Lesson 04 — thread pools

- **[Summary of the Amazon Kinesis Event](https://aws.amazon.com/message/11201/)** — Amazon, 2020. **What happened.** Every server of a large system kept a thread for each of the other servers. In November 2020 a few more servers were added. All of them went over the limit for threads at the same time, and many other services failed with them. **Why it matters here.** One thread per partner works, until the number of partners changes. **Look for** what the engineers suspected first, and how many hours it took to be sure.
- **[Pod Lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/)** — Kubernetes documentation. **What happened.** The page describes how a program on a server gets the message that its time is over. **Why it matters here.** These are the seconds in which your pool has to finish. **Look for** the part about termination, and write down the order of the steps.

## Lesson 05 — order and the number of threads

- **[Preserve order of input files without sacrificing parallelism](https://github.com/BurntSushi/ripgrep/issues/152)** — ripgrep, since 2016. **What happened.** A user asks for your Task 3. A long and sometimes sharp discussion with the author begins. **Why it matters here.** You see what an honest "no" costs, and what a "yes" would cost. **Look for** one argument about memory, and decide who convinces you.
- **[About Pool Sizing](https://github.com/brettwooldridge/HikariCP/wiki/About-Pool-Sizing)** — HikariCP. **What happened.** A pool of connections to a database was made smaller, and the answers became about 50 times as fast. **Why it matters here.** It is section 4 with a real narrow place. **Look for** the reason why a program that waits for disks can use more threads than cores.
- **[How we scaled nginx and saved the world 54 years every day](https://blog.cloudflare.com/how-we-scaled-nginx-and-saved-the-world-54-years-every-day/)** — Ka-Hing Cheung, Cloudflare, 2018. **What happened.** A web server moved the reading of files into a thread pool. At first, nothing became faster. **Why it matters here.** They had the right idea and the wrong narrow place. **Look for** the call that was still blocking.

## After the Tasks

- **[pool.c](https://github.com/facebook/zstd/blob/dev/lib/common/pool.c)** — zstd, Meta. **What happened.** The tool `zstd` makes files smaller with many threads. This is its pool, about as long as your two files together. **Why it matters here.** You can read all of it now. **Look for** the names of the two condition variables, and for the place where the pool ends.
- **[Operating Systems: Three Easy Pieces, Chapter 30](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-cv.pdf)** — Remzi and Andrea Arpaci-Dusseau. **What happened.** A free textbook builds your Task 1 in several broken steps. **Why it matters here.** Each broken version is one of the errors from Lesson 02. **Look for** the figure in which all threads sleep, and say which one word or variable is missing.
