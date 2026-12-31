---
sidebar_label: "05 · Results in order"
mdx:
  format: md
---

# Lesson 05 — Two changes, says the report. None, says Ines

> **Chapter 22** · **Phase 1** · **Estimated time**: 20 min

## 1. Different, and nothing has changed

Every night a program counts in the logs of five houses how many times a door did not close. For a week now it has used a pool with three threads. In the morning, Ines compares the two last reports with `diff`:

```text
1c1
< house-2: 24
---
> house-1: 37
5c5
< house-1: 37
---
> house-2: 24
```

`diff` shows a difference in the first and in the last line. But house 1 had 37 and has 37. House 2 had 24 and has 24. Not a single number has changed.

## 2. First asked is not first finished

The program put the houses into the queue in the right order, and the queue gave them out in this order. But then three threads worked at the same time, and each one printed its line when it was ready.

| House | Begins | Ends, first night | Its place in the report |
| ---: | ---: | ---: | ---: |
| 1 | 0 ms | 61 ms | 5 |
| 2 | 0 ms | 16 ms | 1 |
| 3 | 0 ms | 21 ms | 2 |
| 4 | 16 ms | 31 ms | 3 |
| 5 | 21 ms | 46 ms | 4 |

In the second night house 1 had a short log and house 2 a long one. So the order was different.

**The order in which jobs finish belongs to nobody.** It depends on the size of the files, on the disk, and on what else the computer is doing. If the order matters to somebody, the program has to make it.

It could be worse. If a job prints several lines, the lines of house 2 can stand between those of house 1. The manual page of `xargs`, a tool that can start several programs at once, warns of this: "very likely mixed up".

## 3. Keep it until it is your turn

The repair has two parts.

**Every job keeps its result to itself.** It gets a place of its own, as the threads in Chapter 21 had. For a search this is a piece of memory with all lines of one file. It is printed as one block, by one thread at a time.

**Somebody remembers which number is next.** At the beginning this is house 1. If house 3 is ready first, its result waits. When house 1 is ready, it is printed, and then **everything that directly follows and is ready, too**. Then house 2 is next, or 4, or whichever is the first one still missing.

```text
first night                                 second night
 16 ms  house 2 ready   print nothing        11 ms  house 1 ready   print 1
 21 ms  house 3 ready   print nothing        21 ms  house 3 ready   print nothing
 31 ms  house 4 ready   print nothing        26 ms  house 4 ready   print nothing
 46 ms  house 5 ready   print nothing        46 ms  house 5 ready   print nothing
 61 ms  house 1 ready   print 1, 2, 3, 4, 5  51 ms  house 2 ready   print 2, 3, 4, 5
```

![Three rows for three threads in the first night. House 1 takes thread 1 from 0 to 61 ms. The other two threads finish houses 2 to 5 by 46 ms. Below, a row for the report: nothing until 61 ms, then all five lines.](../figures/22-05-order.svg "Four results are ready, and the reader sees nothing. The first one is missing.")

All jobs are finished after 61 ms, with or without the order. Only the first line comes later: after 61 ms instead of 16 ms.

The price is **memory**. All results that are ready too early must be kept somewhere. If house 1 needs an hour, the pool goes on, and the results pile up. That is the unlimited queue from Lesson 03 again, at the other end of the pool.

## 4. When another thread brings nothing

Why three threads and not fifty? Ask what a job does while it runs.

**It calculates.** Then it needs a core. Chapter 21 measured that more threads than cores bring little.

**It waits,** for a disk or for another computer. A sleeping thread needs no core. The message to a phone takes 250 ms, and `bell` calculates for only 2 of them. So one core could serve 250 / 2 = 125 such threads:

```text
useful threads  =  cores * (waiting + calculating) / calculating
                =  6 * 250 / 2  =  750
```

This is a **theoretical estimate**, and it says only that your cores are not the limit. Then something else is. The company may allow only 20 messages at the same time. A disk delivers its 500 MB per second, whether 4 or 40 threads ask. And only one thread at a time can print.

So find the narrowest place, and choose just enough threads to keep it busy. More threads only wait in another queue, one that you do not see.

## 5. Trade-offs and misconceptions

- **One thread is the easy way to get order,** and sometimes the best. `ripgrep`, a fast search tool, uses many threads and promises no order. If you ask it to sort by path, it uses only one.
- **Order for each customer is often enough.** Two messages for the same phone must stay in order. Messages for different phones need not.
- **Error messages have the same problem.** So each one must say which file it is about.
- **A good test does not hope for luck.** Make the first job slow on purpose.

**Limit.** The times in this Lesson come from a program in which each job sleeps instead of searching. **Simulated result.** With real files, the second search is often faster than the first, because the content is still in memory. That alone can change the order.

## 6. Knowledge Check

1. Six jobs finish in this order: 2, 1, 4, 6, 3, 5. After each one, write what is printed. How many results have to be kept at the same time, at most?
2. A job reads a web page for 90 ms and then calculates for 10 ms. The computer has 4 cores. How many threads are useful, by the formula? The web site answers at most 8 requests at a time. How many do you choose, and what would the others do?
3. A program has 2 threads and 1,000 jobs in a fixed order. Job 1 takes 60 seconds, all others take 10 ms. When does the reader see the first line? How many results are waiting at that moment, if nothing limits them?

## 7. Micro-exercise

Make a folder with one big and four small files:

```text
mkdir -p ~/play/order && cd ~/play/order
seq 1 9000000 > h1; for i in 2 3 4 5; do seq 1 $((i * 100)) > h$i; done
printf '%s\n' h1 h2 h3 h4 h5 | xargs -P 3 -n 1 grep -c 7
```

`xargs -P 3 -n 1` starts one `grep` for each name, and at most three at a time. Run the last line ten times, then once with `-P 1`. Predict first whether the number for `h1` is ever the first line. Then describe a way to get the lines in the order of the names with `-P 3`, only with files and the tools you know, and try it. A good answer has the outputs, the reason for the place of `h1`, and says for your own way when the first line can be seen.

## 8. Feedback and correction

Send your outputs and answers with `READY`. The instructor will name an order of finishing and ask what is on the screen at one moment, and what is in memory. If you wrote that the queue mixes up the jobs, look at the column "Begins" in section 2. Up to which moment was everything in order?
