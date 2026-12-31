---
sidebar_label: "04 · Control groups"
mdx:
  format: md
---

# Lesson 04 — Killed at 02:14, by nobody

> **Chapter 28** · **Phase 1** · **Estimated time**: 25 min

## 1. The number in the log

In the night `parcels` has read a list of addresses, and at 02:14 it was gone. The log of the box has one line: `exit code 137`. Nobody has ended it. `web-03` had more than 6 GB of free memory at that time. The program printed no error.

You can read half of the answer: 137 is 128 + 9. A process has got the signal KILL. From whom?

## 2. One program and all the memory

Chapter 15 showed that the kernel gives out more memory than it has. If it runs out, the **OOM killer** of the kernel ("out of memory") chooses a process and ends it with KILL. The choice may hit an innocent program.

If `parcels` reads a list that is much too large, `parcels` should suffer, and early. For this, the kernel has to add up what a **group** of processes uses, and to have a limit for each group.

## 3. Groups are folders

Such a group is called a **control group**, often shortened to **cgroup**. You find them under `/sys/fs/cgroup`. Like `/proc`, this is no folder on a disk. Each folder is a group, and folders in it are groups below it. Each process belongs to exactly one, and its children start there too. The files are switches and meters:

| File | Meaning |
| --- | --- |
| `cgroup.procs` | The processes in it. If you write a PID, this process moves here. 0 stands for yourself. |
| `memory.max` | Limit in bytes |
| `memory.current` | What the group uses now |
| `memory.events` | How often something happened. The line `oom_kill` counts killed processes. |
| `memory.swap.max` | The same limit for **swap**, the room on the disk to which the kernel moves memory that is rarely used |
| `pids.max` | Largest number of processes |

Each limit has its own effect. **Too many processes**: `fork` returns -1. **Too much processor time**, set in `cpu.max`: the group only gets slower. A calculation took 0.34 s, and with a quarter of one processor 1.40 s (**measured result**). **Too much memory**: the kernel first tries to free something, such as parts of files that it can read again from the disk. If that is not enough, it kills a process of this group.

What counts for `memory.max` is what was **touched**, in the sense of Chapter 15, plus the files that the kernel keeps in memory for this group.

## 4. The night, played again

You may not change the groups of the system. But `systemd`, process 1 of your Ubuntu, gives you a group of your own if you ask. `eat` takes memory in pieces of 10 MB, writes into each, and prints how much it has:

```text
$ systemd-run --user --scope -q -p MemoryMax=50M -p MemorySwapMax=0 ./eat 100
10 MB
20 MB
30 MB
40 MB
Killed
$ echo $?
137
```

Five pieces are 50 MB, and the program itself needs a little too. `malloc` did not return `NULL`, and no handler can catch KILL. **137 with free memory on the host is the typical sign of a limit.**

Without `MemorySwapMax=0`, `eat` gets to 100 MB. The rest went to swap.

**Now by hand**, because `box` must do it too. With `-p Delegate=yes`, systemd leaves everything below your group to you. `$g` is its folder:

```text
$ mkdir $g/box $g/boss
$ echo +memory > $g/cgroup.subtree_control
echo: write error: Device or resource busy
$ echo 0 > $g/boss/cgroup.procs
$ echo +memory > $g/cgroup.subtree_control
$ echo 50M > $g/box/memory.max
$ echo 0 > $g/box/memory.swap.max
$ cat $g/box/memory.max
52428800
```

`cgroup.subtree_control` says which limits the groups **below** may have. The first try fails, because the shell itself still sits in `$g`. **A group may either contain processes or divide its memory among groups below it.** So the shell first moves into a group beside, here `boss`. After that, `box` has its limits, and whoever starts a program there moves it in before `exec`:

```text
$ ( echo 0 > $g/box/cgroup.procs; exec ./eat 100 )
10 MB
20 MB
30 MB
40 MB
Killed
$ grep oom_kill $g/box/memory.events
oom_kill 1
```

![A tree of control groups. At the top the group from systemd, with no process in it. Below on the left boss, with the starting shell and no limit. Below on the right box, with eat and the limit 50 MB. In box, four pieces of 10 MB lie below the limit, and the fifth crosses it.](../figures/28-04-groups.svg "Processes sit in the leaves only. The limit counts for box, and boss stays alive to report what happened.")

The one who waits must sit outside of the limited group. Otherwise it could get killed itself, and nobody would write the line with 137.

## 5. Trade-offs and misconceptions

**The program does not know about its limit.** `free -m` and `nproc` print this in a box with 50 MB:

```text
               total        used        free      shared  buff/cache   available
Mem:            7554        1474        4096         122        2265        6080
12
```

Both numbers come from the host. A program that takes "a quarter of the memory" for its cache calculates with 7,554 MB. It has to look at its group, or somebody has to tell it.

- **"137 means a memory problem."** It means KILL. `memory.events` tells you whether the limit was the reason.
- **"The whole container is killed."** The kernel ends one process. If it is process 1, all others follow, as you know from Lesson 02. If it is a child, the container goes on with one process less, and may answer strangely.
- **A limit on memory protects the others, not the program.** Set it too low, and you have built your own failure. Set none, and one program can take the whole server.

**Limit.** These are the files of version 2 of control groups. Older servers have version 1, with other file names. And a limit reserves nothing: three groups with 4 GB each on a server with 8 GB can still run out together.

## 6. Knowledge Check

1. A box has a limit of 300 MB and no swap. Its process 1 uses 40 MB and starts four workers. Each worker reads 90 MB into its own memory, one worker after the other. At which worker does it happen? What exit code can the box have in the end, and on what does it depend?
2. Tomas starts a program and lets it work. Then he writes its PID into `box/cgroup.procs`. Which order would you choose? Name two things that can go wrong with his.
3. A web server starts as many worker processes as `nproc` prints, and each needs 60 MB. On a laptop with 4 processors it runs in a box with 512 MB. On the new host with 32 processors, with the same image and the same limit, it ends with 137. Calculate both cases, and name two repairs.

## 7. Micro-exercise

A command that needs a lot of memory without looking like it: `head -c 100M /dev/zero | tail -n 1 | wc -c`. `tail` looks for the beginning of the last line, there is no line end anywhere, and so it has to keep everything. Run it with `systemd-run --user --scope -q -p Delegate=yes -p MemorySwapMax=0 -p MemoryMax=200M bash -c '…'`, and then with 50M. Before each run, predict which of the three programs the kernel ends, what `wc` prints, and the exit code. For the second one, repeat with `set -o pipefail;` in front of the pipeline. A good answer has three predictions with results, and one sentence: how could a night script with this pipeline deliver a wrong number without anybody noticing?

## 8. Feedback and correction

Send your predictions and answers with `READY`. The instructor will give you the line `exit code 137` with a few numbers, and you name the next two files that you would read. If you looked for a bug in `malloc` in section 1, correct it: say when the kernel notices the missing memory, and why the program cannot react at that moment.
