---
sidebar_label: "03 · The question chooses the tool"
mdx:
  format: md
---

# Lesson 03 — The question chooses the tool

> **Chapter 29** · **Phase 1** · **Estimated time**: 25 min

## 1. The copy that has been running since Monday

Each night at three, `web-04` starts `copy-shop`, which copies the data of the shop. This morning a customer asks for yesterday's copy. There is none. The newest one is three days old. No log contains an error, because nothing has failed.

Tomas knows a good tool: `strace`. He starts the copy again under `strace`, and it stands still like the others. Then he tries `prof`, because that was the last thing he built. He is no wiser. He began with the tool.

## 2. What do I want to know?

Begin with a question, and the tool follows from it. When a service does not do its work, four questions come in a fixed order, because each one only makes sense after the one before:

1. **Is it there at all?** Perhaps it has ended, or was never started.
2. **Does it work, or does it wait?** Both look the same from outside: no answer.
3. **If it works: where? If it waits: for what?**
4. **Who has the other end** of the thing it waits for?

For question 2 you need two looks, some seconds apart. A process that calculates has the state `R` most of the time, and its CPU time grows (Chapter 13). A process that waits has the state `S`, and its time stands still.

## 3. For what does it wait?

A waiting process nearly always stands inside a system call. The kernel shows it in a file that you have not used before, `/proc/PID/syscall`. It contains the number of the call, its six arguments in base 16, and two addresses:

```text
$ ps
    PID    PPID S     TIME COMMAND
      8       1 S 00:00:00 /opt/run-alone /srv/backup.lock sleep 300000
      9       8 S 00:00:00 sleep 300000
     11       1 S 00:00:00 /opt/run-alone /srv/backup.lock /opt/copy-shop
$ cat /proc/11/syscall
73 0x3 0x2 0x0 0x1b6 0x0 0x0 0x7ffd9c925068 0x710ee2523a6b
```

If the process is calculating, the file contains only the word `running`. The numbers stand in `<sys/syscall.h>`, as in Chapter 18. For a waiting process you need about ten of them:

| No. | Call | It waits for | First argument |
| ---: | --- | --- | --- |
| 0, 1 | `read`, `write` | data, or room for data | the descriptor |
| 7, 232 | `poll`, `epoll_wait` | any of several descriptors | for 232 the descriptor of the `epoll` |
| 34 | `pause` | a signal | none |
| 42, 43 | `connect`, `accept` | a partner on the network | the descriptor |
| 61 | `wait4` | the end of a child | the PID, or -1 |
| 73 | `flock` | a file that somebody has locked | the descriptor |
| 202 | `futex` | another thread: a mutex or a condition | the **address** of it in memory |
| 230 | `clock_nanosleep` | time | none that helps you |

A program with threads has one such file per thread, in `/proc/PID/task/TID/syscall`. You may read them if you may also trace the process (Chapter 18, Lesson 05). On your own Ubuntu that is refused at first even for your own programs, so put `sudo` in front.

Process 11 stands in call 73, `flock`, with descriptor 3. A file lock is a note at an open file: "I am using it, please wait". What is descriptor 3? This output comes from a small copy, made a day later:

```text
$ ls /proc/11/fd/3
lr-x------ 1 root root 64 2026-12-24 18:56 /proc/11/fd/3 -> /srv/backup.lock
```

## 4. Who has the other end?

The kernel has a list of all file locks. The line with `->` is the one that waits:

```text
$ cat /proc/locks
1: FLOCK  ADVISORY  WRITE 8 00:51:2 0 EOF
1: -> FLOCK  ADVISORY  WRITE 11 00:51:2 0 EOF
```

The number behind `WRITE` is the PID. Process 11 waits for process 8, and the list from `ps` says what process 8 is: `sleep 300000`. Somebody has tried out the lock, with a sleep of 83 hours, and has forgotten it. Nothing was stopped, and no tracer was needed.

![Five boxes from left to right and down. Question: is it there, answered by ps. Does it work or wait, answered by ps twice. From there one branch goes to where does it work, answered by prof. The other goes to what does it wait for, answered by syscall and the list of descriptors, and then to who has the other end, answered by the locks, the pipes and the ports of other processes.](../figures/29-03-questions.svg "copy-shop took the lower way: there, waiting, for descriptor 3, held by process 8.")

The last question has a different source for each kind of thing:

| It waits for | The other end | You find it in |
| --- | --- | --- |
| a file lock | the process that holds it | `/proc/locks` |
| a pipe | every process with the same `pipe:[number]` | `ls` on the `fd` folders of all processes |
| a port or a connection | the process that listens there | `/proc/net/tcp`, and `nc` to try it |
| an address in memory | another thread of the same program | the memory map, and the names from `nm` |
| nothing, it calculates | nobody | your profiler |

## 5. Trade-offs and misconceptions

- **"I know `strace` best, so I start with it."** Looking where the light is good is a known mistake, and it even has a name: the streetlight method.
- **"State `S` means that something is wrong."** Nearly all healthy processes sleep nearly all the time. What counts is whether this process **should** wait at this moment, for this thing.
- **"It holds the thing, so it is the guilty one."** Process 8 did exactly what it was told. The question why the copy needs a lock, and why nobody noticed three missing copies, is still open. Lesson 04 asks it.

**Limit.** `/proc/PID/syscall` shows one moment. If a program hurries through ten waits per second, one look proves nothing. Look several times. And a process can wait inside the kernel without a call that you started, for example while a page comes from a slow disk (state `D`). Then the file may show a strange call or `-1`.

## 6. Knowledge Check

1. For each symptom, say which of the four questions is open, and name the first file or tool: a report that takes ten times longer than yesterday while the fan is loud; a port that answers "connection refused"; a program whose CPU time has not changed since yesterday.
2. A process shows `0 0x0 0x7ffe...` in `/proc/PID/syscall`. Its `fd/0` leads to `pipe:[8841]`. Describe step by step how you find out who should send the data. What does it mean if you find no other process with this pipe? Think of Chapter 11.
3. A program has three threads. Two show `202 0x5581c0de4080 ...` and one shows `230 ...`. Who waits for the same thing? What can you say about the third one, and what can you **not** conclude about who holds it?

## 7. Micro-exercise

Build two waiting processes and let a friend, or yourself tomorrow, find out what they wait for. For example: `sleep 500 | cat` in one window, and `nc -l 127.0.0.1 0` in another. Use only `ps`, `ls` and `cat` on `/proc`. A good answer has for each process one line per question: there, waits, for what, who has the other end. Mark the line where you had to guess.

## 8. Feedback and correction

Send your lines and answers with `READY`. The instructor will give you a symptom and ask for your **first** command and what you will do for each of its possible results. If your answer begins with the name of a tool, begin again with the question.
