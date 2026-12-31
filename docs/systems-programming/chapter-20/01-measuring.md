---
sidebar_label: "01 · Measuring"
mdx:
  format: md
---

# Lesson 01 — One word in a comment made it 24 percent faster

> **Chapter 20** · **Phase 1** · **Estimated time**: 20 min

## 1. A very good comment

`night` prints the evening list: how often each guest was in the building this month. It reads 1,500,000 lines, and the person at the desk waits for it. Tomas wants to make it faster. He measures, changes something, and measures again:

```text
before   1164 ms
after     880 ms
```

(1,164 - 880) / 1,164 = 24 percent. He is proud, until he sees which file he has saved. The change was one word in a comment. Both times, the same program ran.

## 2. What did he measure?

He measured `night`, and everything else that the computer did in that second. Ines runs the unchanged program 20 times:

```text
985 1051 1164 1397 1152 1060 984 947 880 823
877 1006 1657 891 974 856 875 868 875 853    ms, measured result
```

The slowest run took twice as long as the fastest. With two runs from this list you can prove whatever you like. These differences, which do not come from your program, are called **noise**.

Where does it come from? Other programs want the processor, too. A processor that gets hot slows down. The first run may have to fetch the file from the disk, while later runs find it in the kernel's memory. Nearly all of this can only make a run **slower**. Hardly anything makes it faster than the program can be.

## 3. Two clocks, and three numbers

**Wall time** is what a clock on the wall shows: end minus start. **CPU time** is how long a processor really worked for this process, in the program and in the kernel. You know it from Chapter 13. The two answer different questions:

| | Wall time | CPU time |
| --- | ---: | ---: |
| `sleep 1` | 1.0 s | almost 0 |
| A program that only calculates | about the same | about the same |
| A program that shares its processor with others | longer | grows less |

If the wall time is much longer than the CPU time, the program **waited**: for a disk, a network, a person or a free processor. Then faster calculation will not help it.

**How to read them in C.** `clock_gettime(CLOCK_MONOTONIC, &t)` fills a `struct timespec` with two fields: `tv_sec`, whole seconds, and `tv_nsec`, the nanoseconds beyond them. A nanosecond is a billionth of a second. The start of this clock means nothing. Only the difference between two readings does. It never jumps, while the normal clock may be corrected in the middle of your measurement.

For CPU time, `wait4(pid, &status, 0, &used)` does the same as `waitpid` and also fills a `struct rusage`. Its fields `ru_utime` (in the program) and `ru_stime` (in the kernel) each have `tv_sec` and `tv_usec`, millionths of a second.

**Three numbers for many runs.** Sort them. The first is the **minimum** and the last is the maximum. The **median** is the one in the middle. With an even count, it is the mean of the two in the middle. For the 20 runs, these are 947 and 974, so the median is 960.5 ms.

- The **minimum** says how fast the program can be when nobody disturbs it. Use it to compare two versions of a program that calculates.
- The **median** says what a user usually gets.
- The **mean** adds everything and divides, here 1,009 ms. One very bad run pulls it up.

## 4. The same program on a full computer

Now 24 other programs calculate at the same time, on a computer that can run 12 at once. Minimum of ten runs, **measured result**:

| | Wall time | CPU time |
| --- | ---: | ---: |
| Quiet computer | 766 ms | 766 ms |
| 24 others at work | 3,686 ms | 1,657 ms |

![Twenty bars, one for each run of the same program, between 823 and 1,657 milliseconds. The third and the ninth are orange: 1,164 and 880. A line marks the minimum of 823.](../figures/20-01-runs.svg "The two orange runs are Tomas's before and after. It is one program.")

The wall time shows the waiting, as expected. But the CPU time has more than doubled as well, for exactly the same instructions. This processor has 6 **cores**, parts that calculate independently. Each core can run two programs, but these two share its calculating parts. And all cores share the way to memory. So CPU time protects you against **one** kind of noise only.

What helps:

1. Close what you do not need, and run the program once **before** you begin to count. Then the file is in memory for all counted runs.
2. Run each version at least 10 times. Alternate them, so that a bad minute hits both.
3. Compare the minima, and look at the distance between minimum and median. It shows how noisy it was.
4. Do not believe a difference that is smaller than what you see between two series of the **same** program.

## 5. Trade-offs and misconceptions

- **"I measured it" is not enough.** Say how often, on which computer, which number of the list, and what else was running.
- **CPU time can be larger than wall time.** This happens if a program works on several processors at once.
- **Measure what you will ship.** With `-fsanitize=address` or without `-O2`, you measure another program, with other slow places.
- **The minimum hides rare, bad runs.** If a door must open within 200 ms, then the slowest runs matter most, and the minimum is the wrong number.

**Limit.** Repeating removes noise that changes from run to run. It does not remove a mistake that is the same in every run. Researchers showed in 2009 that the total size of the environment variables, or the order of the files for the linker, can change the speed of a program. All your runs may share such an accident. So a gain of 2 percent needs much more care than a gain of 50.

## 6. Knowledge Check

1. Six runs took 310, 295, 900, 301, 299 and 305 ms. Give minimum, median and mean. Which one would you tell a colleague who has a new version with 290, 291, 296, 293, 294 and 302 ms, and what would you say about the new version?
2. A program needs 4.0 s wall time and 0.3 s CPU time. Your boss offers a processor that is twice as fast. What can you expect at best?
3. You start version A ten times in the morning, and version B ten times in the afternoon. B is 6 percent faster. What is wrong with this, and how do you repair it without buying anything?

## 7. Micro-exercise

Make a file with `seq 1 2000000 | shuf > numbers`. Then type `time sort -n numbers > /dev/null` ten times and write down `real` and `user` of each run. Calculate minimum and median of both. Now start `yes > /dev/null &` as often as your computer has processors (`nproc`), measure five more times, and end them with `kill $(jobs -p)`. A good answer has a table with four numbers for the quiet and four for the busy case, and one sentence that explains why `user` may be larger than `real` here.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will give you two series of numbers and ask whether one version is faster. If you compared the means, find the run that decided it, and say what that run tells about the program.
