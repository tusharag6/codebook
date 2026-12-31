---
sidebar_label: "04 · Sampling"
mdx:
  format: md
---

# Lesson 04 — Ask it eight hundred times

> **Chapter 20** · **Phase 1** · **Estimated time**: 20 min

## 1. Three people, three guesses

`night` still needs 0.8 s. Tomas believes that reading 1,500,000 lines is slow. His neighbour says it is always the sorting. Ines says nothing, stops the program with a debugger in the middle of its work, and looks where it is. Then she lets it go on. After ten stops she has seen the same function four times, and nobody had named it.

## 2. Why not simply measure every function?

You could read the clock at the beginning and at the end of each function. But one of the functions in `night` is called 104 million times. Reading a clock takes perhaps 20 ns, and it would be read twice per call:

```text
104,000,000 × 2 × 20 ns = 4.2 s     theoretical estimate
```

The measuring alone would take five times as long as the program. So you need something that costs the same whether a function is called once or 100 million times.

## 3. A sample

Ines's trick is a method. Stop the program at regular intervals, note where it is, and let it go on. One such note is a **sample**. A function that uses 40 percent of the time is found in about 40 percent of the samples. A tool that works like this is a **sampling profiler**, and its result is a **profile**.

From Chapters 17 to 19 you have all the parts:

1. **Start** the program as a tracee, as your `strace` and your debugger do.
2. **Wait** a short time, here 1 ms, while it runs at full speed.
3. **Stop it.** The signal `SIGSTOP` does that. The tracer gets the stop from `waitpid`.
4. **Read** the registers. `rip` contains the address of the next instruction.
5. **Let it go on** and do not pass on your own `SIGSTOP`. It was never meant for the program. Every other signal was, so that one is passed on, as in Chapter 18.
6. At the end, **translate** each address: subtract the load address, and search the symbol table for the function that contains the rest.

Three of the samples of a real run, with the load address 0x5a0ac3f46000:

| Sample | `rip` | Minus load address | Function |
| ---: | --- | --- | --- |
| 360 | 0x7406500a0506 | 0x19fb8c15a506 | none in this file |
| 420 | 0x5a0ac3f47390 | 0x1390 | `find_card`, from 0x1370 to 0x139d |
| 480 | 0x5a0ac3f4738c | 0x138c | `find_card` |

The first address lies in the C library, far away from the program. A simple profiler puts such samples together under `[other]`. A good one also loads the symbol tables of the libraries.

## 4. How far can you trust it?

A sample is a random draw. So the shares vary from run to run, and the fewer samples you have, the more they do. Here are nine runs of a profiler on `night`, with three different waiting times, **measured results**:

| Samples | `find_card` | `parse_time` |
| ---: | --- | --- |
| 7, 7, 7 | 57 %, 29 %, 43 % | 0 %, 14 %, 0 % |
| 82, 74, 78 | 37 %, 35 %, 36 % | 0 %, 4 %, 5 % |
| 736, 872, 822 | 39 %, 38 %, 44 % | 3.3 %, 3.0 %, 3.6 % |

![Three groups of marks for parse_time. With 7 samples they lie at 0, 14 and 0 percent. With about 78 they lie at 0, 4 and 5. With about 800 they lie close together between 3.0 and 3.6.](../figures/20-04-samples.svg "One program, one function. Only the number of samples changes.")

With 7 samples, two of three runs say that `parse_time` does not exist. The big function is visible at once, even so.

There is a rule for the usual error: a function that was hit `n` times has an error of about the **square root of n**. The third run in the last row had 30 hits in `parse_time`. √30 is about 5.5, so 25 to 35 would be a normal result for the same program. For 100 hits it is 10, which is 10 percent of the value. For 10,000 hits it is 100, only 1 percent. **To halve the relative error, you need four times as many samples.**

This does not contain the noise from Lesson 01. The 44 percent in the last row is about two usual errors away from its neighbours. Chance alone can do that, and a busy computer can add to it.

## 5. Trade-offs and misconceptions

**More samples per second** cost more. Without a profiler, `night` took 757 ms. With a stop every millisecond it took 878 ms, and with one every 0.1 ms 1,150 ms. Each stop also pushes some of the program's lines out of the cache. So prefer to measure for longer, not more often.

- **"It was seen in this function, so this function is called too often" does not follow.** You know that time passes there. Many short calls or one long call look the same.
- **A profiler that counts wall time also counts sleep.** Yours does: a program that waits for the network is found again and again inside of a system call. Other profilers count only while a processor works. Then a program that waits all day has an empty profile. Ask which kind you have.
- **A regular program can fool a regular profiler.** If something happens every 10 ms and you look every 10 ms, you see it always or never. That is why many people let `perf` take 99 samples per second and not 100.
- **The compiler can remove a function.** With `-O2`, a small function is often copied into its caller. Its name then has no samples, and the caller has them all.

**Real tools.** `perf` on Linux uses a counter in the processor and reads the address inside of the kernel, without two changes to another process per sample. It is much cheaper, and it can also sample misses of the cache.

**Limit.** A profile says where time passes, not whether this is wrong. It also shows only the run that you measured. With other data, another function may be the largest.

## 6. Knowledge Check

1. A profile has 400 samples. `sort` was hit 64 times and `print` 4 times. What is the usual error of each, in hits and in percent of its own value? Which of the two would you talk about in a meeting?
2. You need the share of a function that takes about 1 percent of the time, with a usual error of a tenth of its value. How many samples in total? How long does this take at 1,000 per second?
3. A web server feels slow. A profiler that counts only processor time shows 50 samples in one minute, although it looks 1,000 times per second. What is the server doing, and which other tool of your collection do you take next?

## 7. Micro-exercise

Be a profiler. Write a program with two functions, `long_work` and `short_work`. The first adds 3,000,000 times to a `volatile` variable, the second 1,000,000 times, and `main` calls both in turn for ever. `volatile` tells the compiler to really do each step. Build it with `gcc -g -O1 -fno-inline`. Start it in `gdb` with `run`, press Ctrl+C, write down the function in which it stopped, and type `continue`. Do this 20 times. A good answer has your count, the count that you expected, the usual error of both, and a sentence on whether the two fit together.

## 8. Feedback and correction

Send your count and answers with `READY`. The instructor will show you two profiles with different totals and ask whether a function has really become faster. If you compared numbers of hits and not shares, look at how long each of the two programs ran.
