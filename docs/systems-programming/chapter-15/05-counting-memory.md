---
sidebar_label: "05 · Counting memory"
mdx:
  format: md
---

# Lesson 05 — 1,024 megabytes that are 65

> **Chapter 15** · **Phase 1** · **Estimated time**: 20 min

## 1. Forty workers too many

On `web-04` a service has loaded a list of 24 MB and started 40 workers with `fork`. Tomas adds up the column `RSS` of `ps` for the workers:

```text
$ ps -o rss= --ppid 88340 | awk '{s+=$1} END {print NR, s/1024 " MB"}'
40 1024.05 MB
```

"One gigabyte for one service," he says, and wants to halve the number of workers. Ines looks at the free memory of the machine. "Before the start and after the start," she says, "I see a difference of not even 150." Both numbers come from the kernel. Both are correct.

## 2. The question has no single answer

RSS asks each process: how much of what you see is in memory? It does not ask who else sees it. You know from Lesson 03 that the child of a `fork` uses the frames of its parent until somebody writes. You know from Lesson 04 that all processes with the same file use the same frames. So the same 24 MB are counted once for the parent and once for each of the 40 children.

It is like asking 40 people who share a kitchen how many kitchens they have.

## 3. Three ways to count

| Number | Rule | The question it answers |
| --- | --- | --- |
| **RSS** | Count every page that is in memory | How much would this process see if it were alone? |
| **PSS**, proportional set size | Count a page that n processes use as 1/n | What is its fair share? |
| **Own** pages: private clean + private dirty | Count only pages that nobody else uses | How much becomes free if I stop this one process? |

A page is **dirty** if it was changed and exists nowhere else. A **clean** page can be thrown away at any time, because the file on the disk has the same content.

PSS has a property that the others lack: if you add it up over all processes, you get the memory that is really in use, and nothing twice. The kernel calculates it in `/proc/PID/smaps`, with a small table for each region of the map. `/proc/PID/smaps_rollup` has the sums for the whole process.

## 4. The kitchen, calculated

This is one of the forty workers. **Measured result:**

```text
$ grep -E '^(Rss|Pss|Shared|Private)' /proc/88347/smaps_rollup
Rss:               26220 kB
Pss:                1663 kB
Shared_Clean:        512 kB
Shared_Dirty:      24652 kB
Private_Clean:         0 kB
Private_Dirty:      1056 kB
```

Check the share with the numbers you have. The list is used by the parent and 40 children, so by 41 processes:

```text
own pages            1,056 kB
list    24,652 / 41 =  601 kB
libraries               ≈ 6 kB      512 kB, divided by all programs that use them
                     1,663 kB
```

Over all 41 processes, the RSS adds up to 1,050 MB, and the PSS to 65.6 MB. That fits what you would expect: `24 MB for the list + 40 × 1 MB of their own = 64 MB`, and a little for the libraries.

![Two bars for 41 processes. The upper one, the sum of RSS, is 1,050 MB and consists of 41 copies of the same 24 MB list. The lower one, the sum of PSS, is 65.6 MB: the list once and 40 small own parts.](../figures/15-05-pss.svg "The upper bar counts the same list 41 times.")

So Tomas can keep his workers. Halving them would give back about 20 MB.

**But the share is not fixed.** If a worker writes into the list, copy-on-write gives it pages of its own. RSS stays at 26 MB, and the memory of the machine shrinks. Some languages write a counter into each object whenever it is used. Then even *reading* a list changes its pages, and forty workers slowly get forty lists.

## 5. Trade-offs and misconceptions

Why does not every tool show PSS? It is expensive: the kernel must walk through all pages of the process and look up how many others use each one. RSS is one stored number. `ps` and `top` ask often, so they take the cheap one. And for processes of other users, you may not read `smaps`.

- **"RSS is wrong."** It answers its own question exactly. For a single program without relatives, RSS and PSS are close.
- **"RSS grows, so there is a leak."** It can be a leak. It can also be the first touch of a file or of a large array. Look at two moments, and at which region has grown.
- **"Little free memory means trouble."** Linux uses free memory to keep files, and gives it back when a program needs it. Look at the column `available` of `free -m`, not at `free`.
- **"PSS says what I gain by stopping it."** No, the own pages say that. The shares of the others grow when one leaves.

**Limit.** Even PSS does not count everything. The page tables themselves, descriptors and the contents of pipes are memory of the kernel, and they belong to no region.

## 6. Knowledge Check

1. Three processes use the same library, 30 MB of it in memory, and each has 5 MB of its own. Calculate the RSS, the PSS and the own pages of one, and the sum of RSS and PSS over all three. Which sum is the memory in use?
2. You stop one of the 40 workers from section 4. About how much memory does the machine gain? How do RSS and PSS of the other workers change?
3. One of the 40 workers sorts the 24 MB list in place, although it was only asked to read. Give its RSS, its own pages and its PSS afterwards, in MB. By how many kB does the PSS of another worker change, and in which direction?

## 7. Micro-exercise

Print your shell's own numbers with `grep -E '^(Rss|Pss|Private)' /proc/$$/smaps_rollup`. Then type `bash` to start a second shell inside the first, and print the numbers of the **outer** one again, with its PID from `echo $PPID`. Predict which of the lines will change, and in which direction. Start a third one and repeat. A good answer is a table with three columns, and an explanation of what the shells share, and why the outer PSS moves although the outer shell has done nothing.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will give you a list of processes with RSS, PSS and own pages, and ask which one you would stop first to gain memory. If you chose the one with the largest RSS, ask who else would go on using the same pages.
