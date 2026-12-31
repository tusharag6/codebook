---
sidebar_label: "04 · Buffering"
mdx:
  format: md
---

# Lesson 04 — The log that knew nothing

> **Chapter 06** · **Phase 1** · **Estimated time**: 20 min

## 1. It did not even reach step 1

A night job on `web-03` crashes. Tomas has put a line `step 1 done` into the program, right at the beginning, and sends the output into a log file. After the crash the log is empty. "So it dies before step 1," says Tomas and searches the start of the program for two hours. The crash is in step 9.

## 2. Where did the line go?

```c
printf("step 1 done\n");
int *p = NULL;
*p = 5;
```

```text
$ ./lost
step 1 done
Segmentation fault         ./lost
$ ./lost | cat
$
```

On the terminal the line appears. Through a pipe or into a file, it does not. The program is the same. `printf` was called both times, and both times it reported success.

## 3. Collect first, then ask

You know from Lesson 01 that each request costs time. If a program prints 100,000 short lines, 100,000 system calls would be a waste. So the C library puts the text into a block of memory first, a **buffer**, and calls `write` when it is worth it. When is that? It depends on where the output goes:

| Goes to | The buffer is written |
| --- | --- |
| A terminal | At each line end, and when it is full |
| A file or a pipe | Only when it is full, usually after 4,096 bytes |
| Standard error, wherever it goes | At once |

And in all cases when the program ends normally, or when you call `fflush(stdout)`. This is called to **flush** the buffer.

A crash is not a normal end. The buffer is ordinary memory of the program, and it disappears with it. That is what happened to `step 1 done`.

![Three places one behind the other: the buffer in the program, the kernel's memory for files, and the disk. If the program crashes, only the buffer is lost. If the power fails, the buffer and the kernel's memory are lost.](../figures/06-04-layers.svg "Ask of each byte how far it has already come.")

**A program can overtake itself.** Here two lines use the buffer and two do not:

```c
printf("checking door-07\n");
printf("result: ");
fprintf(stderr, "sensor is slow\n");
write(1, "[direct]\n", 9);
printf("open\n");
```

```text
on the terminal        through | cat

checking door-07       sensor is slow
sensor is slow         [direct]
[direct]               checking door-07
result: open           result: open
```

`strace` shows why. Through the pipe, there is a single call for both lines of `printf`, and it comes at the very end:

```text
write(2, "sensor is slow\n", 15)        = 15
write(1, "[direct]\n", 9)               = 9
write(1, "checking door-07\nresult: open\n", 30) = 30
```

## 4. What is it worth?

Two programs count the lines of a file of 9,288,896 bytes. One calls `read` for each byte. The other calls `getchar`, which has a buffer for reading. **Measured result**, built with `-O2`:

| Way | System calls for reading | Time |
| --- | ---: | ---: |
| `read` with 1 byte | 9,288,897 | 5.5 s |
| `getchar` | about 2,270 | 0.03 s |

Both give the same answer, and both look at every byte. The difference is only how often they cross the border to the kernel.

There are three layers now, and they are easy to confuse:

1. **Your program's buffer**, in the C library or in your own array. If the program crashes, it is lost.
2. **The kernel's memory for files.** After `write`, the bytes lie there. A crash of your program does not hurt them. All other programs already see them in the file.
3. **The disk.** The kernel writes the bytes there later, often after some seconds. If the power fails before that, they are gone.

A program that must be sure about the third layer calls `fsync` and waits. Chapter 26 is about that.

## 5. Trade-offs and misconceptions

A buffer trades delay for speed. For a tool that converts a file, that is always a good trade. For a tool that a person or another program is waiting for, it can be a bad one. That is why many tools have an option for it, such as `grep --line-buffered`.

- **"The pipe is stuck" is usually a buffer.** `tail -f log | grep refused | cut -c 1-20` can show nothing for hours. `grep` has found matches and collects them, because its output is a pipe.
- **"`\n` flushes" is true for terminals only.** You learned that habit in front of a screen.
- **`printf` can succeed although nothing was written.** On a full disk, `printf` puts the text into the buffer and is satisfied. The error comes at the flush. So check the result of `fflush` or `fclose` before you say "saved".
- **Your own large array is a buffer too.** If you read 64 KB at a time with `read`, another one from the library does not help.

**Limit.** The rules of the table are those of the C library on this Linux. Other languages have their own. Python, for example, behaves similarly, and it has its own option `-u` against it.

## 6. Knowledge Check

1. Tomas writes `printf("step 5 done\n");` into the program and starts it with `> log`. Give two changes, one inside the program and one that uses another output, so that the line survives a crash. What does each one cost?
2. A tool writes 1,000 lines of 50 bytes with `printf`. About how many `write` calls do you expect on the terminal, and how many into a file? How would you check it?
3. A backup program ends with `printf("backup finished\n"); return 0;`, and its output goes into a file on a full disk. What does the program report, what is in the file, and where should it have looked?

## 7. Micro-exercise

Write a program that prints a dot with `printf(".")` every half second, ten times, and then a line end. For the pause, use `usleep(500000)` from `<unistd.h>`. Run it on the terminal and predict what you see. Then run it with `| cat`. Repair it so that the dots appear one by one in both cases. Count the `write` calls before and after with `strace -c`. A good answer has three predictions, three results and the two counts, and explains why even the terminal showed the dots late.

## 8. Feedback and correction

Send your program, the counts and your answers with `READY`. The instructor will show the output of a crashed program and ask what you can conclude about the place of the crash. If you still say "it did not get that far", ask first in which of the three layers the line was.
