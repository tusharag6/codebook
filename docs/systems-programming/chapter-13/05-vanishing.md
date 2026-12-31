---
sidebar_label: "05 · Vanishing"
mdx:
  format: md
---

# Lesson 05 — Here a moment ago

> **Chapter 13** · **Phase 1** · **Estimated time**: 20 min

## 1. The wrong program was stopped

A script on `web-03` looks for a program that hangs, finds PID 7402, waits ten seconds for a second look, and ends it. One night the shop goes down. The log says that the script has ended 7402, and it has. But at that moment, 7402 was no longer the hanging program. It was the database, which had been started four seconds earlier.

## 2. The list is old when you hold it

`ps` cannot ask "who is here?" and get one answer. It reads the folder `/proc` and receives numbers. Then it opens the files of each number, one after the other. In the meantime, the computer goes on working. Processes end and new ones begin.

In a test, one loop started `/bin/true` again and again, and another one read the `stat` of all processes 200 times. 723 times, a number from the list had no file any more (**measured result**). This is not an exception to be repaired. It is a property of every tool that looks at living things.

## 3. The three moments

What can happen to a process between the steps of your tool?

1. **After the listing, before `open`.** The folder is gone. `open` gives -1 with `ENOENT`, "No such file or directory".
2. **After `open`, before `read`.** You hold a descriptor. For a normal file, that would be enough: Chapter 07 showed that an open file lives on. But here there is no stored content. The kernel would have to write the text now, about somebody who no longer exists. `read` gives -1 with `ESRCH`, "No such process".
3. **After one file, before the next.** You have the name from `stat`, and `cmdline` is missing. You hold half of the facts.

And there is a fourth case, the worst one, because no call fails: **the number is used again**. When a process is completely gone, its PID is free. The kernel counts upwards and begins again at the front when it reaches the limit. Then you read the facts of a stranger.

How long does that take? On this computer the limit in `/proc/sys/kernel/pid_max` is 4,194,304. A script started 1,275 processes per second (**measured result**). So `4,194,304 / 1,275 = 3,290 s`, or 55 minutes (**theoretical estimate**). Many systems still have the old limit of 32,768. There it takes `32,768 / 1,275 = 26 s`.

**What identifies a process, then?** Not the number alone. The number **together with its start time**, field 22 of `stat`: the same number cannot be given to two processes that started in the same tick, except if all numbers were used up within a hundredth of a second.

## 4. One process, watched to its end

A test program made a child, opened its `stat`, read it, ended the child, fetched its exit code with `waitpid`, and read again through the **same** descriptor:

```text
zombie or running: 1140 (gone) R 1139
open: 3  read: -1  No such process
open again: -1  No such file or directory
```

![A time line with the steps of ps above and the life of process 1140 below. ps lists the numbers, opens stat and reads. The process ends between open and read. The read answers ESRCH, and a later open would answer ENOENT.](../figures/13-05-gone.svg "The descriptor is still good. The process behind it is not.")

What should a tool do with these answers? It depends on the question that the user has asked:

| Question | The process is gone. What then? |
| --- | --- |
| "Show me what is running" | Leave it out, without a message. It is not running. |
| "Show me process 7402" | Say that there is none, and return an error code. |
| "End process 7402" | Check that it is still the same one, then act. |

The first line surprises many people, because Chapter 06 taught: report every error. But an error is something that keeps the tool from its task. The task was to show what runs. A process that has ended does not belong there, and the list without it is right. If `ps` printed a warning each time, everybody would learn to ignore its warnings.

## 5. Trade-offs and misconceptions

Could the kernel stop everything for a moment and give a perfect list? It could, and all programs would stand still while somebody looks. Nobody wants to pay for that. So all tools of this kind give a picture that is put together from many moments. It can show a child without its parent, or two processes that never existed at the same time.

- **"First check that it exists, then read" does not help.** Between the check and the reading there is a gap again. You know this pattern from `O_EXCL` in Chapter 06. Try the action itself, and look at its answer.
- **`ps -e | grep backup` finds itself.** `grep backup` is a process with the word `backup` in its command line. Sometimes it is in the list, and sometimes `ps` was faster.
- **A program that lives for 20 milliseconds is seen by nobody** who looks every two seconds. If something starts and dies all the time, count the PIDs: if they grow by thousands per minute, somebody is starting them.
- **`kill` has the same gap.** Between your last look and your signal, the process may be exchanged. Only a parent is safe: the number of its child stays reserved until it calls `wait`. For all others, newer kernels offer a **pidfd**, a descriptor that belongs to one process for ever and never to its successor.

**Limit.** The start time protects against a mistake by chance. It does not close the gap between looking and acting. A pidfd does.

## 6. Knowledge Check

1. For each of the three moments in section 3, say what a tool should do that prints a list of names and command lines.
2. A tool looks twice, 5 seconds apart, and calculates the percentage for each PID. For 812 it gets minus 4,600 %. What has happened? What would it have got if the new program had already used more ticks than the old one, and why is that worse?
3. Improve the script from section 1 with the means of this Lesson. Which gap is left?

## 7. Micro-exercise

Count how fast processes come and go on your Ubuntu. Print the last PID with `cut -d ' ' -f 5 /proc/loadavg`, wait ten seconds, print it again, and start nothing in between. Subtract, and remember that `cut` and `sleep` needed numbers too. Then run a build of an earlier Chapter in a second terminal during the ten seconds: `make clean && make`. Predict the number first. How long would it take at this speed until all PIDs are used? A good answer has two measurements, the calculation with the limit of your computer, and one sentence on what a look every ten seconds would have missed.

## 8. Feedback and correction

Send your numbers and answers with `READY`. The instructor will describe a tool that watches files in a folder and ask for its three moments. If you wrote "print an error", say what the user should do after reading it.
