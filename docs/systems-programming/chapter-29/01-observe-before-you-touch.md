---
sidebar_label: "01 · Observe before you touch"
mdx:
  format: md
---

# Lesson 01 — Observe before you touch

> **Chapter 29** · **Phase 1** · **Estimated time**: 25 min

## 1. Repaired at 07:52, broken again at 12:10

`desk` is the program behind the parcel desk on `web-04`. On Monday morning it refuses every customer. Its log says one thing, again and again:

```text
/srv/parcels/4002.txt: Too many open files
```

Tomas starts it again at 07:52, and it works. He writes "fixed" into the notes. At 12:10 it refuses every customer again. Now Ines asks three questions. Which files were open? How many were allowed? Were there more every hour, or all at once? Tomas can answer none of them. The answers existed until 07:52.

## 2. What did the restart destroy?

Take the third question. The kernel keeps a list of open descriptors for each process, and `/proc/PID/fd` shows it (Chapters 06 and 13). Here is a small copy of `desk`, with a limit of 64 descriptors, that makes the same mistake every second. PID 8 is still running:

```text
$ ls /proc/8/fd | tail -n 1
lr-x------ 1 root root 64 2026-12-24 18:55 9 -> /srv/parcels/4002.txt
$ grep 'open files' /proc/8/limits
Max open files            64                   64                   files
$ kill 8
$ ls /proc/8/fd
ls: /proc/8/fd: No such file or directory
$ tail -n 1 /srv/desk.log
/srv/parcels/4000.txt: Too many open files
```

After the `kill`, the log still says **that** it failed. It never said **why**, and the place that could have told you is gone with the process.

So the first rule of a night on call: **a restart is a repair and an eraser at the same time.** Look first, if you can. If you cannot, know what you are giving away.

## 3. What disappears first?

Everything that you can look at has a lifetime. Start with the shortest one:

| Evidence | Where | Gone after |
| --- | --- | --- |
| What a process does at this moment | `/proc/PID/syscall`, its registers | a moment |
| What it holds: descriptors, memory, threads, CPU time | `/proc/PID` | the end of the process |
| Who is connected, which locks are held | `/proc/net/tcp`, `/proc/locks` | the end of the process, or soon after |
| Files in memory (`tmpfs`, often `/run` and `/tmp`) | the folder | a restart of the computer |
| Files and logs on the disk | the folder | somebody deletes or overwrites them |

People who examine break-ins call this the **order of volatility**. Volatile means: it goes away by itself. You collect the volatile things first, and the disk can wait.

That gives you a **snapshot**: a small file that you make before you change anything. It takes one or two minutes, because you do not think yet. You only save:

```text
$ ps > before.txt
$ for p in 8; do ls /proc/$p/fd; cat /proc/$p/status /proc/$p/limits; done >> before.txt
```

Take the list from `ps` twice, some seconds apart. One picture shows a state. Two pictures show a direction.

## 4. Looking can be touching

![Four bands, one for each kind of evidence, over a time line with a restart of the program and a restart of the computer. The current call lasts moments. Descriptors, memory and CPU time end at the first restart. Files in memory end at the second. Files on the disk go on.](../figures/29-01-lifetimes.svg "The two dashed lines cut off everything that ends to their left. A log on the disk is what remains, and it only holds what somebody chose to write.")

Most commands of your Fieldkit only read. Some do more than they seem to. Put them into three groups:

1. **They only read.** `ps`, `ls`, `du`, `pmap`, `nm`, `grep`, and `cat` on an ordinary file or on most files in `/proc`.
2. **They disturb for a moment.** `strace`, `dbg` and `prof` stop the process again and again. Chapter 18 measured the price. If a process is already too slow, this can be too much for the people who wait for it.
3. **They change what you came to see.** A `cat` on a pipe takes the bytes out of it, and then nobody else gets them. A tool that repairs a file while it opens it has removed the damage before you have seen it. Even your own `before.txt` needs room, and the disk may be the thing that is full.

For the third group there is one answer: **make a copy at another place, and work on the copy.**

## 5. Trade-offs and misconceptions

The people at the counter do not want a snapshot. They want their parcel. Google's book about running services is very clear here: in a large outage, first make the system work again as well as possible, and look for the cause afterwards. Both rules fit together if you agree on a price before the night comes. For example: "Two minutes of looking. Then restart, whatever we know."

- **"The restart helped, so it was only bad luck."** A restart sets memory, descriptors, connections and locks back to the beginning. It helps against nearly every fault that grows, and explains none of them.
- **"It will come back, then I will look."** `desk` came back after 258 minutes. A fault that needs three weeks costs you three weeks.
- **"I will remember what I typed."** At four in the morning you will not. Let the shell write the time beside each command. The server of this Chapter does that for you.

**Limit.** A snapshot shows what you thought of saving. If the cause lies in something that nobody looked at, you still need the next failure. Then add that thing to the list. Teams keep such a list and let it grow.

## 6. Knowledge Check

1. A web shop answers nobody. You have 90 seconds before the restart. Put these four in the order in which you save them, and give the reason for the first and the last: the log on the disk, the list of descriptors of the process, a list in `/run`, the call in which it waits right now.
2. `desk` on `web-04` may have 1,024 descriptors. Assume that it starts with 4 and loses them at an even pace. It ran from 07:52 to 12:10. How many seconds pass between two lost ones? Which single command, typed twice, would have shown Tomas at 08:30 that it will happen again?
3. Two programs talk through a pipe, and the second one seems to receive nothing. A colleague types `cat /proc/PID/fd/0` for the second program "just to look". Say what may happen to the data, and give a way to look that takes nothing away.

## 7. Micro-exercise

Write your own snapshot script, `snap.sh`, at most ten lines. It gets one PID and prints everything that you want to keep about this process before a restart. Try it on a `sleep 1000 &` of your own. Then end the `sleep`, and run the script again with the same PID. A good answer has the script, the time it needs (measure it with `time`), and a list of the lines that you could not get any more after the end. Keep the script, because you will need it in Task 1.

## 8. Feedback and correction

Send your script and answers with `READY`. The instructor will name a fault and ask which line of your script would have shown it. If your script writes into the folder of the broken service, or if it does something to the process, say what that could cost on a bad night.
