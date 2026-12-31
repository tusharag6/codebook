---
sidebar_label: "04 · Recovery"
mdx:
  format: md
---

# Lesson 04 — All saved, and nothing there

> **Chapter 26** · **Phase 1** · **Estimated time**: 20 min

## 1. The week that disappeared

On Monday the power fails while a record is being written. The log then has two good records and a part of a third one. Tomas's reader notices the bad record, stops there and uses the two good ones. The tool then adds new records at the end of the file, as always.

On Friday the server is restarted, this time in an orderly way. All settings of the week are gone. The file contains every one of them, complete, with correct checksums and an `fsync` each. The reader shows two records, and both are from before Monday.

## 2. A bad record is a wall

The reader goes from record to record, and each length tells it where the next one begins. If one record is bad, its length may be wrong too. So nobody knows where the next record starts, and the reader must stop.

What Tomas's tool added on Tuesday stands **behind the wall**. It was written, it was durable, and nobody will ever read it.

So after an accident, reading is not enough. The log must be brought into a state in which it can go on. That is called **recovery**, and it happens at each start, before anything new is written.

## 3. Read, cut, make safe

The recovery of a log has three steps:

1. Read from the start until the first place where no good record begins. That can be the end of the file, or rubbish.
2. If something stands behind this place, **cut it off**. The call for an open file is `ftruncate(fd, length)`.
3. Call `fsync`. Only now show the records to others and add new ones.

This is the log from Lesson 03. The power failed when 76 of its 84 bytes had arrived:

| Position | What the reader finds | Decision |
| ---: | --- | --- |
| 8 | Length 19, all bytes there, checksum fits | good, next at 35 |
| 35 | Length 19, all bytes there, checksum fits | good, next at 62 |
| 62 | Length 14, needs 22 bytes until 84, only 14 are there | not good |
| | | cut to 62, remove 14 bytes |

![A log of 76 bytes. Two good records end at 62, and 14 bytes of the third remain. In the upper row, a new record is added behind these 14 bytes and is unreachable. In the lower row, the file is cut to 62 first, and the new record follows directly.](../figures/26-04-recovery.svg "The orange rest must go before anything new is added.")

**Why cut, and not simply write over the rest?** The rest can be longer than your new record. Suppose record 3 was damaged and record 4 behind it is complete. You write a new record of the same length over number 3. Now the wall is gone, and the reader goes on to number 4. An old setting that everybody believed lost comes back, and as the last one, it counts. Such a ghost is worse than a missing record.

**Why `fsync`, even if nothing was cut?** Suppose the program was killed a second ago, between `write` and `fsync`, and the power stayed on. The reader finds the last record in the page cache. It looks perfect. It is not on the disk. If you show it to somebody and the power fails then, you have told them something that is gone afterwards.

## 4. What if the wall stands in the middle?

Nobody was careless this time. The log is complete, and years later one byte in the **first** record changes, because disks get old. A tool that only looks tells us:

```text
0 good, 8 bytes
damage at 8
good record at 35
good record at 62
```

The recovery from section 3 knows only one kind of accident. It cuts at the first wall:

```text
journal: log3: removed 76 bytes of an unfinished record
```

Two good records are gone, without any need. The message even calls it "unfinished".

These are two different events. **A torn end is normal.** It comes from a power cut, and nobody was promised that record. **Damage in the middle is not normal.** These records were promised. A program can tell the difference in many cases: if a good record exists behind the bad one, and each record was made safe before the next one, then it was no power cut. What follows is a decision for people: stop and take a copy of the log from another computer, or go on with less. Redis, a well-known store, goes on with a message if only the end is missing, and a setting can forbid that. If the middle is damaged, it refuses to start.

## 5. Trade-offs and misconceptions

- **"A read error is the end of the log."** No. If `read` returns -1, you know nothing about these bytes. They may be fine in a minute. Whoever cuts here destroys good records. Stop and report.
- **"A recovery that is interrupted makes it worse."** If the power fails between steps 2 and 3, the next start finds the old rest or the cut file. Both are cases that it knows. A recovery must be a thing that you can repeat.
- **"Rubbish at the end means that data was lost."** The caller of that record never got the answer "safe". No promise is broken.
- **Starting takes time.** The whole log is read at each start. That is the price for writing so little during the day. Chapter 27 makes the log short again.

**Limit.** The recovery trusts the page cache. After a **failed** `fsync`, the cache can show bytes that will never reach the disk, and a second `fsync` says 0. A log that is opened again on the same running system cannot notice this. The careful answer to a failed `fsync` is to stop the service and to look at the disk.

## 6. Knowledge Check

1. A log has three records with contents of 30, 10 and 50 bytes. After a power cut the file is 100 bytes long, and everything that is there is correct. At which positions do the records begin? Which ones does the recovery show, to which length does it cut, and how many bytes does it remove?
2. During the recovery, the disk is overloaded, and `read` answers -1 for the second record. Tomas's code treats every answer that is not a full record as the end. Describe the file one second later.
3. A colleague saves the `fsync` at the start: "We have cut nothing, so there is nothing to save." Tell a story with two accidents, five minutes apart, in which this breaks a promise.

## 7. Micro-exercise

Decide and defend. At its start, ShelfDB finds a wall. Behind it stand 4,000 good bytes in 60 records, or 12 bytes of rubbish, or 3 zeros, or nothing. For each of the four cases choose: go on silently, go on with a message, or refuse to start. The doors of 40 customers do not get new settings while the store refuses. A good answer has a rule for each case, the exact text of the message that Ines reads at night, and one case for which your rule is wrong.

## 8. Feedback and correction

Send your four rules and the answers with `READY`. The instructor will give you a file length and a list of records, and you do the recovery on paper. If your cut is not at the **beginning** of the first bad record, go through the table in section 3 once more.
