---
sidebar_label: "05 · Race detector"
mdx:
  format: md
---

# Lesson 05 — 999 good runs

> **Chapter 21** · **Phase 1** · **Estimated time**: 20 min

## 1. Tested a thousand times

Tomas wants to be careful this time. He writes a small test for the counter: 100 people come in at the west door, 100 leave at the east door. In the end the hall must be empty. He runs it 1,000 times and counts the results:

```text
    999 inside: 0
      1 inside: 94
```

After 100 runs, the test would probably have been green. It is the program from Lesson 02, with the same error in every run.

## 2. The result is a bad witness

A test looks at results. With 100 rounds, the first thread is nearly always finished before the second one has even started. The result is right by luck.

You need a tool that asks another question: "**were these two accesses in an order that the program guarantees?**" This question has a clear answer also in a run that went well.

## 3. How the detector knows

**ThreadSanitizer** is such a tool, and `gcc` has it built in. You switch it on when you compile:

```text
gcc -g -fsanitize=thread small.c -o small
```

The compiler then adds a small piece of code before each access to memory that threads could share. While the program runs, this code keeps notes. For every 8 bytes of your memory it remembers the last few accesses: which thread, reading or writing, and when. "When" is not the time of day. It is a counter that each thread has for itself.

What connects the counters of two threads? Only actions that guarantee an order:

- One thread gives a lock back, and another one takes **the same** lock afterwards.
- A thread is started: everything that its creator did before comes first.
- A thread is joined: everything that it did comes before the return of `pthread_join`.

If a chain of such actions leads from one access to the other, the first one **happens before** the second one. At each access the detector compares it with its notes. Same place, two threads, at least one write, and no chain in either direction: that is a data race, and it prints a report. How much time was between them plays no role.

## 4. Reading a report

One run of Tomas's test with the detector, slightly shortened. The total was correct in this run:

```text
WARNING: ThreadSanitizer: data race (pid=184581)
  Read of size 8 at 0x555555558018 by thread T2:
    #0 out small.c:13

  Previous write of size 8 at 0x555555558018 by thread T1:
    #0 in small.c:8

  Location is global 'inside' of size 8 at 0x555555558018

  Thread T1 (tid=184593, finished) created by main thread at:
    #0 pthread_create
    #1 main small.c:19

SUMMARY: ThreadSanitizer: data race small.c:13 in out
ThreadSanitizer: reported 1 warnings
inside: 0
```

Read it in this order. **Which variable?** `inside`. **Which two lines?** 13 and 8: open both of them, and never only one. **Which threads?** T2 and T1, and T1 had already `finished`. Then ask yourself the question that repairs it: which order did I expect here, and what in the program guarantees it?

The program goes on after a report. At its end it returns the exit code 66, so a test notices the problem. In 200 runs, all 200 reported it. **Measured result.**

Now the opposite: a data race that stays hidden. Both doors write to `inside` without the lock, and take it for something else:

```text
west door:  inside = 1;  lock;  unlock;
east door:  lock;  unlock;  inside = 2;
```

If west comes first, then its `unlock` is followed by the `lock` of east. There is a chain by accident, and no report appears. If east comes first, nothing connects the two writes, and the report is there. Both runs were tried, with exactly this result.

![Run 1: west writes, then its unlock is followed by the lock of east, then east writes: ordered. Run 2: east writes first, and west writes later without any chain between the writes.](../figures/21-05-order.svg "The same program twice. Only the second run can show the error.")

## 5. Trade-offs and misconceptions

**What the detector cannot see.** The hall now has a limit of 500 people. Each door asks and then lets one person in. Both functions use the lock correctly:

```c
while (!full()) enter();     // full() takes the lock, enter() takes it again
```

With four doors, 1,000 runs ended with 500 people 983 times, and with **501** people 17 times. The detector was silent, even in a run that ended with 502. It is right: there is no data race. Between the answer of `full` and the call of `enter` the lock is free, and another door can use the last place. That is a race condition, and the invariant "never more than 500" exists only in your head. No tool can read it there.

- **"No report, so no data race" is wrong.** It means: none in the code that ran, in this order. A branch that no test enters is never checked.
- **"The report is a false alarm, the total is correct" is nearly always wrong.** Section 1 had a correct total 999 times.
- **It is not for daily use on `web-03`.** The documentation names 5 to 15 times the running time and 5 to 10 times the memory. Use it in tests, and let them do realistic work with several threads.
- **Not together with the memory checks.** `gcc` refuses `-fsanitize=thread,address`. Both tools want to manage the memory in their own way. You need two builds. In this Chapter the Makefile builds the programs with the detector, and your functions in the tests with the memory checks.
- **It does not know your files.** Two threads that disturb each other's position in a file, as in Lesson 04, get no report. That position lies in the kernel and not in your memory.

**Limit.** The detector keeps only a few accesses for each place, so in a long run it can forget one half of a race. It finds errors. It does not prove that there are none. The proof is still your sentence from Lesson 03: which lock protects which data, and which invariant holds when the lock is free.

## 6. Knowledge Check

1. `main` writes `limit = 500`, starts two threads that only read `limit`, joins them, and then writes `limit = 0`. No lock anywhere. Does the detector report something? Name the chain for each pair of accesses.
2. West protects `inside` with `lock_west`, and east protects it with `lock_east`. Tomas says: every access is protected. What will the detector say, and why?
3. A team runs all its tests with the detector and gets no report. Then a customer finds a wrong total. Give two different explanations for how both can be true.

## 7. Micro-exercise

Write three tiny programs with one extra thread each. (a) The thread writes `result = 7`, and `main` prints it after `pthread_join`. (b) The thread writes `done = 1`, and `main` waits with `while (!done) usleep(1000);`. (c) The thread and `main` each take the lock, read `places` (it is 1), give the lock back, sleep for 100 ms, and if the number was above 0, take the lock again and do `places--`. For each one, predict two things **before** you run it: is the result right, and will the detector report something? Then build with `-g -fsanitize=thread`, run each one ten times, and compare. A good answer is a table with three rows and four columns, and one sentence on each row in which a right result has a report or a wrong one has none.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will show you a report that you have not seen, and ask for the variable, the two lines and the missing order. If you wrote that the detector tries out many orders, look at section 3 again: it watches one run. What does it compare?
