---
sidebar_label: "04 · CPU time"
mdx:
  format: md
---

# Lesson 04 — Fifty percent of what?

> **Chapter 13** · **Phase 1** · **Estimated time**: 20 min

## 1. A stopped program at 24.3 percent

On `door-07`, a small program checks the lock. It works for a tenth of a second, then it sleeps for a tenth. Tomas stops it with `kill -STOP` and asks `ps`, before and six seconds later:

```text
    PID S %CPU     TIME COMMAND
  22875 S 49.7 00:00:02 ./half
  22875 T 24.3 00:00:02 ./half
```

The program is in state `T`. It does nothing at all. And `ps` says it uses 24.3 percent of the processor. Is that a bug in `ps`?

## 2. A clock that runs only during work

There are two different times. **Wall time** is what the clock on the wall shows. **CPU time** is the time in which a processor really worked for this process. A program that sleeps for an hour has an hour of wall time and nearly no CPU time.

You need both. "Has it calculated for 2 minutes?" is a question about CPU time. "Is it calculating **now**?" is a question about how CPU time changes while wall time passes. If you ask for only one number, you cannot answer the second question.

## 3. Ticks, and two looks

The kernel counts the CPU time of each process in `stat`: field 14 for user mode and field 15 for kernel mode. The unit is a **tick**. `sysconf(_SC_CLK_TCK)` from `<unistd.h>` gives the number of ticks per second. On nearly every Linux it is 100, so one tick is 0.01 s. Field 22 says when the process started, in ticks after the start of the computer.

These counters only grow. One look at them gives a sum, not a speed. It is like the kilometre counter of a car: 80,000 km does not say how fast it is driving. For the speed you need two looks and the time between them:

```text
percent = 100 × (ticks at the second look − ticks at the first) / ticks per second / seconds between
```

This was measured on `yes > /dev/null`, which never waits:

| Wall time | Field 14 | Field 15 | Together |
| ---: | ---: | ---: | ---: |
| 13.65 s | 0 | 0 | 0 |
| 14.66 s | 55 | 44 | 99 |
| 15.67 s | 113 | 88 | 201 |

From the first to the second look: `100 × 99 / 100 / 1.01 = 98.0 %`. From the second to the third: `100 × 102 / 100 / 1.01 = 101.0 %`. More than 100 is not magic. Ticks are whole numbers, and a tick that was begun before the look is counted after it.

**100 % means one processor.** A process with four threads on four processors can show 400 %.

## 4. The two answers for one program

Now the stopped program. `ps` runs once and has only one look. So it takes the second look from the birth of the process, where all counters were 0. Its percentage is an **average over the whole life**:

```text
first question:   2.88 s of CPU time in  5.79 s of life = 49.74 %
second question:  2.88 s of CPU time in 11.81 s of life = 24.39 %
```

`ps` cuts off everything after the first decimal.

`top` works differently. It stays, looks every few seconds and compares each time with its own last look. For the second question it said 0.0 %.

![A program works and sleeps in turns for six seconds and is stopped for six seconds. The window of ps reaches from the start to now and gives 24.3 percent. The window of top covers the last two seconds and gives 0.](../figures/13-04-two-windows.svg "Both numbers are right. They answer questions about different windows.")

So there was no bug. `ps` answered "how busy was it in its life?", and Tomas had asked "how busy is it now?"

## 5. Another number: the load

A look at the whole computer gives a third number. `/proc/loadavg` begins with three of them, for the last 1, 5 and 15 minutes:

```text
2.10 0.67 0.24 1/263 1121
```

The **load average** counts processes, not percent. It says how many were in state `R` **or `D`**, smoothed over time. Older moments still count, a little less with every second, so the number follows slowly. For this measurement, three programs were put into `D` for a minute. They used no CPU time at all, and the 12 processors were idle. The load rose from 0.33 to 2.10 (**measured result**). After a longer time it would have come close to 3.

- **A high load does not mean "too little processor".** On Linux it can mean a slow disk. Look which letters the processes have. In 1993 somebody added `D` on purpose: a computer that waits for its disk feels slow to people, and the number should show that.
- **The load must be seen together with the number of processors.** 12 is much for one processor and a full, healthy use of twelve.
- **"CPU 100 %, so the program is broken"** is only right if it has nothing to do. A program that compresses a film should use everything it gets.
- **Short windows are nervous, long ones are late.** With 0.1 seconds, one tick more or less is 10 %. With a minute, you see a problem when it is over. `top` takes a few seconds.

**Limit.** Ticks do not say what the time was spent on. A program that waits for memory looks as busy as one that calculates. Chapter 20 looks inside.

## 6. Knowledge Check

1. The ticks are 5,000 at the first look and 5,300 at the second, 2 seconds later. What percentage is that, and what does the result say about the number of threads?
2. A server program has run for 10 days with 1 % on average. Since one minute it has been in an endless loop. About what does the `%CPU` of `ps` show, and what does `top` show? Which tool do you use for the alarm?
3. `web-04` has 4 processors, load 9.0, and all processors are 95 % idle. Which letter do you expect in the list, and which part of the computer do you check?

## 7. Micro-exercise

Measure without `top`. Start `yes > /dev/null &`. Write a line for the shell that prints fields 14, 15 and 22 of its `stat` with `cut`, together with `/proc/uptime`. Run it twice, about five seconds apart, and calculate the percentage by hand. Then calculate what `ps -o pcpu` should show from field 22 and the uptime, and compare. Now stop `yes` with `kill -STOP`, wait ten seconds, and predict both percentages before you measure. A good answer shows two calculations with units and explains the difference between them. End `yes` with `kill -9`.

## 8. Feedback and correction

Send your calculations and answers with `READY`. The instructor will give you two looks at three processes and ask which one is busy now. If you compared two sums without the time between them, write the units beside your numbers first.
