---
sidebar_label: "01 · What write promises"
mdx:
  format: md
---

# Lesson 01 — Saved, fifteen seconds before

> **Chapter 26** · **Phase 1** · **Estimated time**: 20 min

## 1. The door opens at the wrong time

`web-03` keeps the settings of all doors in one file. At 14:04:45 Tomas changes a line, and `door-31` shall open at 07:30 from now on. His tool prints `saved`. He looks into the file with `cat`, and it says 07:30.

At 14:05:00 an electrician switches off the wrong cabinet. Four minutes later `web-03` is running again. The file says 08:00.

No tool has reported an error. `write` answered with the full number of bytes, and so did `close` with 0. And Tomas has seen the new line with his own eyes.

## 2. Where had he seen it?

Chapter 06 showed three layers: the buffer in your program, the memory of the kernel, the disk. `write` moves bytes from the first layer to the second. `cat` reads from the second layer too. So `cat` proves that the kernel knows the new line. It says nothing about the disk.

The kernel's memory for the content of files is called the **page cache**. It holds files in pages of 4,096 bytes, the unit from Chapter 15. A page that is newer than the disk is **dirty**, the word from Chapter 15. The kernel tells you how much is dirty at this moment:

```text
$ head -c 100000000 /dev/zero > big
$ grep Dirty /proc/meminfo
Dirty:             97640 kB
```

`head` has ended, `big` is complete, and nearly all of it is only in memory. How long does it stay there? On a quiet computer we looked every three seconds. This is a **measured result**:

```text
30 s   Dirty:            101124 kB
33 s   Dirty:                 0 kB
```

The kernel waits on purpose. If you change the same page ten times, it goes to the disk once. Here the setting is 30 seconds. With many dirty pages it starts earlier. Tomas had 15 seconds.

## 3. Asking for the disk

One call waits until the third layer has the bytes:

```c
if (fsync(fd) == -1) …
```

**`fsync`** sends all dirty pages of this file to the disk, together with its length, and returns when the disk says that it has them. Its answer 0 is the first one in the whole chain that speaks about the disk. After it, the bytes are **durable**: they are still there after a power cut. In this Chapter, "safe" always means this, and nothing less.

![A time line from 14:04:45 to 14:05:20. Without fsync the new line stays only in the kernel's memory until about 14:05:15, but the power fails at 14:05:00. With fsync it is on the disk about 2 milliseconds after the write.](../figures/26-01-timeline.svg "The word saved was printed at the left edge, in both cases.")

**A new file needs two of them.** You know from Chapter 07 that a file does not contain its name. The name stands in the folder. The manual page of `fsync` says it clearly: the call for the file does not necessarily save the entry in the folder. After a power cut the content may be on the disk while no name leads to it. So whoever makes a file also opens the **folder** with `O_RDONLY`, calls `fsync` on that descriptor, and closes it. Once is enough for each new name.

## 4. The price

A small program writes 1,000 lines of 20 bytes each into a file. First without `fsync`, then with one after each line. **Measured result**, the middle of three runs:

| | Time |
| --- | ---: |
| 1,000 × `write` | 0.003 s |
| 1,000 × `write` and `fsync` | 1.6 s |

`strace -T` shows the time of each call in its last column:

```text
write(3, "door-31 opens 08:00\n", 20)   = 20 <0.000068>
fsync(3)                                = 0 <0.001488>
```

1.6 s / 1,000 = 1.6 ms for each line. More than about 600 lines per second are not possible in this way, however fast the program is. On a disk that turns, it is usually worse.

This is the reason why `write` does not do it for you. For a build result or a copy of a picture, nobody wants to pay. For a setting that a person has just been told is saved, somebody must.

## 5. Trade-offs and misconceptions

- **"I printed `saved` after `close`."** `close` gives the descriptor back. It does not wait for the disk.
- **"My program crashed, so the data is gone."** If `write` had returned, the page cache has the bytes, and the kernel lives on. A crash of the program and a power cut are two different accidents.
- **"If `fsync` fails, I call it again."** On Linux, the pages that could not be written may count as clean afterwards. The second call finds nothing to do and says 0, although the bytes never reached the disk. PostgreSQL stops itself completely after a failed `fsync`, for this reason.
- **`fsync` before the word, not after it.** The order is: write, `fsync`, look at both answers, then tell somebody.

**Limit.** `fsync` believes what the disk says. Some cheap disks and USB sticks answer before the bytes are safe. In WSL there is one more layer: the disk of your Ubuntu is a file on Windows. Our 1.6 ms belong to this one computer.

## 6. Knowledge Check

1. A program writes line A, calls `fsync`, gets 0, writes line B, and prints `done`. In one case it then dies with a segmentation fault. In the other case the power fails at the same moment. For both cases say which lines are surely there afterwards, and which ones perhaps.
2. A backup tool makes the new file `monday`, writes 2 GB, and calls `fsync` on it with success. The power fails. After the restart there is no `monday`. Which call was missing, and on what?
3. A sensor delivers 2,000 values per second, and each one shall be safe before the next is taken. Calculate with 1.6 ms. Is it possible?

## 7. Micro-exercise

Write the small program from section 4: open a file with `O_APPEND`, write 1,000 short lines, and call `fsync` after each one if a word stands on the command line. Do it in a folder below your home, because `/tmp` may lie in memory only: `df -T ~ /tmp` shows the kind. Predict both times, then measure with `time`. Then make a file of 100 MB as in section 2 and watch `Dirty` until it falls. A good answer has four times, predicted and measured, the price of one `fsync` on your computer, and the number of seconds until the kernel started by itself.

## 8. Feedback and correction

Send your numbers and answers with `READY`. The instructor will describe an accident and ask in which of the three layers each byte was. If you wrote "the file was saved", replace the word by the name of the layer, and say which answer of the kernel proves it.
