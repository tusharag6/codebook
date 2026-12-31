---
sidebar_label: "05 · The price of looking"
mdx:
  format: md
---

# Lesson 05 — Three seconds instead of none

> **Chapter 18** · **Phase 1** · **Estimated time**: 20 min

## 1. "Not on web-03. Not at ten in the morning."

Tomas's tracer works, and he wants to try it on the busy server. Ines says no. He thinks she does not trust his code. "I would not take the real one either," she says, and shows him two measurements with the real `strace`:

| Program | Alone | Under `strace` |
| --- | ---: | ---: |
| reads 20,000 times one byte | 0.017 s | 3.17 s |
| calculates in a loop | 0.44 s | 0.44 s |

One program became 186 times slower. The other one did not notice anything.

## 2. What costs so much?

The number of calls is the difference. The second program hardly makes any. So calculate the price of one call:

`3.17 s - 0.017 s = 3.153 s` and `3.153 s / 20,000 = 158 µs`

A µs is a millionth of a second. Without a tracer, one of these reads costs less than 1 µs. This is a **measured result** from one computer in WSL 2, which is a virtual machine. On other computers the price is different, often lower. The shape stays: **you pay per call, not per second.**

## 3. Where the 158 µs go

Think of Lesson 01, and follow one call. The tracee stops at the entry. The kernel wakes the tracer, and the tracer gets the processor. It asks for the registers, perhaps for memory, writes a line, and says "go on". The kernel wakes the tracee. It does its work and stops at the exit, and everything happens again.

So each call contains two stops, and each stop contains two changes from one process to the other, plus several system calls of the tracer itself. The one byte that the program wanted is the smallest part.

**Showing less is not the same as stopping less.** With `strace -e trace=openat` you see only one kind of call. For the 20,000 reads, this still took between 2.9 and 3.2 seconds. The kernel stopped the program at every `read`, and `strace` then decided to print nothing.

A newer option, `--seccomp-bpf`, gives the kernel a small filter. The kernel then stops the program only for the calls you want. The same run took about 0.025 seconds. The filter needs `-f`, and works only for programs that `strace` itself starts.

![Two time lines for one read. Alone it is a tiny mark of less than 1 microsecond. Under strace the time is filled with the entry stop, the tracer, the work, the exit stop and the tracer again, 158 microseconds together.](../figures/18-05-price.svg "The work itself is the thin blue line. All the rest is stopping and waking.")

## 4. Who may look?

Whoever can trace a program can read its memory, and with it every password and key. `ptrace` can even **change** memory and registers. So the kernel asks who you are. Tomas tries to join a program that he started himself in another window:

```text
$ strace -p 85710
strace: attach: ptrace(PTRACE_SEIZE, 85710): Operation not permitted
$ cat /proc/sys/kernel/yama/ptrace_scope
1
```

It is his own program, and still no. There are several locks, one behind the other:

1. **Another user's program**: no, unless you are root.
2. **Your own program**: that was always allowed in the past. Then a break-in into one program, such as a browser, was enough to read the keys of all the others. So many systems have a second lock, a part of the kernel named **Yama**. With the value 1, you may trace only your own descendants. That is why your tracer starts the program itself. The value 0 is the old rule, 2 means only administrators, and 3 means nobody.
3. **A program that starts with the rights of its owner.** `sudo` belongs to root, and one of its special bits (Chapter 07), the **setuid bit**, gives it root's rights whoever starts it. `ls -l` shows it as an `s` in the place of the first `x`. A normal user must not be able to steer such a program. So under a tracer it starts **without** these rights:

```text
$ strace -o /dev/null sudo -n true
sudo: sudo must be owned by uid 0 and have the setuid bit set
```

4. **Only one tracer at a time.** A process that is being traced cannot be traced by a second one. Now you can explain a message that you have seen since Chapter 03. At the end of your tools, LeakSanitizer itself wants to use `ptrace` to look for lost memory. Under `strace` or `gdb` the place is taken: `LeakSanitizer does not work under ptrace`.

## 5. Trade-offs and misconceptions

- **"`strace` is dangerous, never use it" goes too far.** For a program that hangs or that starts wrongly, it is often the fastest way to the answer. For a busy server, think first: how many calls per second, and who waits for this program?
- **"Then I set `ptrace_scope` to 0" removes the lock for every program** of this computer. For one look, use the rights of an administrator, or start the program under the tracer from the beginning.
- **Timing under a tracer is wrong.** Everything with many calls looks slow, and an error that needs a certain order may disappear. Real teams have seen a hanging server come back to life at the moment `strace` touched it.
- **There are other ways to look.** `perf trace` lets the kernel collect the facts. So do tools based on eBPF, which load small programs into the kernel. Both work without stopping the program for each one. They cost far less and usually need root's rights.

**Limit.** 158 µs is an average for the simplest possible call, with an output that goes nowhere. If the trace is written to a terminal or a slow disk, the tracee waits for that as well.

## 6. Knowledge Check

1. A program makes 300 calls per second. Another one makes 9,000. Estimate for each how much time per second the stopping needs, with 158 µs per call. Which of the two will visibly fall behind?
2. A copy program reads and writes in blocks of 1 byte, another one in blocks of 65,536 bytes. Both copy 1 MB, which is 1,048,576 bytes. How many seconds does the tracing add to each?
3. With `ptrace_scope` 1: may your shell's child trace another child of the same shell? May your tracer trace the grandchild that it has started itself, by way of its child? Give the rule that you used.

## 7. Micro-exercise

The payment service on `web-03` answers some requests only after 10 seconds. It makes about 4,000 calls per second. Five ways to look are on the table: (a) `strace -p` for a minute; (b) `strace -p` for two seconds at night; (c) one copy of the service on `web-04`, started under `strace`, with a repeated request; (d) look into `/proc/PID` for state and open files; (e) set `ptrace_scope` to 0 and let everybody try. Put them in the order in which you would try them, and leave out what you would never do. A good answer calculates the cost for (a), names one thing that (d) can show and one that it cannot, and gives the reason for the last place in one sentence.

## 8. Feedback and correction

Send your order and answers with `READY`. The instructor will change one number, for example the calls per second, and ask whether your order changes. If you wrote that an option which shows less also costs less, go back to the measurement with `-e trace=openat` and say who made the decision, and when.
