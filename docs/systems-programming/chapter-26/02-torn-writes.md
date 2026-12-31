---
sidebar_label: "02 · Torn writes"
mdx:
  format: md
---

# Lesson 02 — A list that never existed

> **Chapter 26** · **Phase 1** · **Estimated time**: 20 min

## 1. Neither the old one nor the new one

Tomas has repaired his tool. It overwrites the setting in its place and calls `fsync` before it prints `saved`.

On Friday the power fails again, in the moment of saving. The tool had not printed `saved` yet, so everybody expects the old card list of `door-31`. It has 1,200 bytes. The new one is just as long, because Tomas exchanged two people for two others. Ines reads the file line by line. Mia, removed on Friday, is gone. Leonhard, removed on Friday too, can still open the door. And one card number begins with the digits of one person and ends with those of another.

This list was never saved by anybody.

## 2. One write, several pieces

`fsync` says when everything has arrived. It does not say in which order it arrives, and nothing about what is there if the power fails **before** it returns.

A disk does not store single bytes. It works in blocks of a fixed size, called **sectors**, often 512 bytes. A program can ask for 1,200 bytes with one call. On the way down they become several sectors, and each one can arrive or not.

If a write is only partly there after an accident, it is called a **torn write**.

## 3. Cutting the list into sectors

The list begins at position 300 of the file and has 1,200 bytes, so it ends before position 1,500. The borders of the sectors lie at 0, 512, 1,024 and 1,536:

| Sector | Positions of the list | Bytes |
| ---: | --- | ---: |
| 0 | 300 to 511 | 212 |
| 1 | 512 to 1,023 | 512 |
| 2 | 1,024 to 1,499 | 476 |

212 + 512 + 476 = 1,200. One `write`, three pieces.

**The order is free.** Neither the kernel nor the disk promises to begin with the first piece. Sector 2 can be there while sector 1 is missing. Each piece is new or old: 2 × 2 × 2 = 8 possible results. One is the old list and one is the new list. The other six never existed.

![The list crosses three sectors. Below, eight rows show each combination of old and new pieces. Only the first and the last row are complete lists, the six between them are mixtures.](../figures/26-02-torn.svg "Six of the eight results are lists that nobody has saved.")

**At the end of a file there is one more danger.** If you write behind the end, two things change: the bytes, and the length of the file. They can arrive separately. After the accident the file can have its new length, and in the new part stand zeros, or something else that nobody has written there.

**And the sector itself?** Many disks promise that one sector arrives completely or not at all. The makers of SQLite do not rely on that. They assume that a power cut can also leave the first part or the last part of a sector.

## 4. You do not even need a power cut

We tested this on the real kernel, with a file system on a disk. A program wrote records of up to 900,000 bytes, and we ended it 400 times with `kill -9`, mostly a few milliseconds after it had begun to write. This is a **measured result**, two of the five hits:

```text
found a part of 660796 bytes, file was 2359296 long, record begins at 1698500
found a part of 65528 bytes, file was 65536 long, record begins at 8
```

Look at the second line. The record needed 200,008 bytes from position 8 on. Only 65,528 of them are there. The program had made one single call of `write`. But the kernel copies a large block in portions, and between two portions it looks whether the process has been killed.

It happened 5 times in 400. If you test such a program ten times by hand, you will probably see nothing.

## 5. Trade-offs and misconceptions

What helps? First, what does not:

- **"Then I write quickly."** The moment becomes shorter. It does not become empty.
- **"I call `fsync` more often."** Each overwriting still has a time between its first and its last piece. `fsync` marks the end of this time. It does not remove it.
- **"I write less than 512 bytes, so it is one sector."** Only if no border lies in the middle. And you would need the promise from section 3.
- **"Then I check the list when I read it."** Tomas's check was "each line has a name and a number". A mixture of two good lists can pass it.

One thing helps. As long as the old bytes are the **only** good copy, do not touch them. Write the new ones somewhere else. If the accident comes, you still have the old ones. Then you need just one more thing: you must recognize whether the new ones are complete. The next Lesson does both at once.

**Limit.** Our model says that every selection of sectors is possible. Real file systems often behave better, and some promise more, depending on their settings. A study in 2014 examined eleven well-known systems, among them databases, and found 60 places that relied on a promise their file system did not have to keep. Code that is correct for the bad model is also correct on the better disk.

## 6. Knowledge Check

1. A setting has 600 bytes and begins at position 1,000. Which sectors does it touch, and with how many bytes each? How many results are possible, and how many of them are mixtures?
2. A record has only 100 bytes. Tomas says: "Smaller than a sector, so it cannot tear, if a sector arrives as a whole." Give a position in the file for which he is wrong.
3. A program writes a counter from `0999` to `1000` over the old value, four digits in one sector. The disk does **not** promise whole sectors, but it always starts at the front of the sector or at its end. Name two wrong values that can remain.

## 7. Micro-exercise

Build the accident as a small C program. The old content is `aaaabbbbcccc`, the new one `AAAABBBBCCCC`, and a sector has 4 bytes. Print all results of a torn overwriting, one per line, and write `ok` behind the ones that are a complete old or new content. Then change the program: the new content is written **behind** the old one, into empty space, and the old one stays. Print all results again. A good answer has both lists, and one sentence that says what is true for **every** line of the second list and not for the first.

## 8. Feedback and correction

Send the output and your answers with `READY`. The instructor will name a position and a size, and you say which mixtures are possible. If you used the order "first piece, then second piece", look again at section 3: which row of the figure would be missing then?
