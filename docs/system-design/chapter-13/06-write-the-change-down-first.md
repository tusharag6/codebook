---
sidebar_label: "06 · Write the change down first"
mdx:
  format: md
---

# Lesson 06 — Write the change down first

> **Chapter 13** · **Phase 1** · **Estimated time**: 30 min

## 1. The order that was not in its page

At 14:32 the power fails in the building that hosts the PulseShop database. Before the restart, an engineer copies the disk and looks inside. A buyer had received "order confirmed" for a mug at 14:31. The page on disk that holds the mug's stock still shows the old count, 5.

The engineer expects a lost sale. The database starts, works for a few seconds, and shows a stock of 4. Nobody touched it. Where was the sale?

The answer depends on knowing that "the database" is more than the table pages on disk. There is a second file, and this Lesson is about it.

## 2. Why not simply save the page?

Lesson 01 said that recently used pages stay in memory. Changes happen there too, and memory is empty after a power cut. So before the database says "confirmed", something must reach storage that keeps its contents without power. Forcing data there is called a **flush**. The operating system function for it is often `fsync`.

Writing to disk in the ordinary way may only hand the data to the operating system, which keeps it in memory for a while. A flush asks for it to be on the disk before the call returns.

The obvious plan is to flush every changed page before replying. Take one order that changes a heap page and three index pages. That has two problems:

- **It is slow.** The four pages lie in four different places. Each is 8 KiB, so 32 KiB are written to save perhaps 400 bytes of real change.
- **It can break halfway.** If power fails after the second page, the heap and one index have the order and the other two indexes do not. Nothing on disk says what is missing.

## 3. The rule: log first, pages later

A database therefore keeps a second file, a **write-ahead log**, or **WAL**. It is a list of small records such as "on page 812, the mug's stock becomes 4". Records are only added at the end, and each has a position number. Chapter 12 called this "a log of changes". It is not the text log that you read when you debug.

Think of a shop's day book. Each sale is written on the next free line at once. The tidy stock cards are updated later. If the cards are lost or out of date, you can rebuild them from the lines.

Two rules make it work:

1. A changed page may go to disk only after its log records are flushed.
2. A commit is confirmed only after its own **commit record** is flushed.

The page itself can wait in memory. The database writes it at a quieter moment, and one write then covers all the changes that the page collected.

Suppose one page of stock counts is changed by 200 orders in a minute. The log receives 200 small records, one after another at the end of the file. The page itself can be written to disk once, with the final counts.

After a crash, the database reads the log from a known point and repeats the changes that the pages missed. This is **replay**. Each page carries the position of the last record applied to it, so replay can skip what the page already contains.

Replay is safe to do twice. A page that already contains record 43 says so, and the record is skipped.

Where does replay start? From time to time the database notes the current position in the log and then flushes every page that was changed before it. When all of them are on disk, this **checkpoint** is complete. Replay can start at the noted position and never needs to go further back.

## 4. Replay the crash at 14:32

The log ended like this. All five records had been flushed.

| Position | Record |
| --- | --- |
| 41 | Order A: lamp stock 9 → 8 |
| 42 | Order A: commit |
| | *Checkpoint: pages contain everything through 42* |
| 43 | Order B: mug stock 5 → 4 |
| 44 | Order B: commit |
| 45 | Order C: chair stock 3 → 2 |

**How to read the log.** Each order has one record for its change and, if it finished, a later commit record. Order C has a change and no commit record.

![The log holds records 41 to 45 with a checkpoint after 42. The pages on disk contain the lamp at 8, the mug still at 5 and the chair still at 3. Replay starts at 43.](../figures/13-06-replay.svg "The pages on disk are old. The log is ahead of them, and that is allowed.")

Replay starts at 43. It sets the mug to 4, sees the commit at 44, and order B is complete. Record 45 is repeated too, but no commit for order C follows. PostgreSQL treats C as aborted, so readers keep seeing 3 chairs. Its unfinished row version is just waste to clean up later.

Order B was confirmed and survives. Order C was never confirmed and leaves no visible trace. The half-finished state of section 2 cannot be seen.

**How long does replay take? Theoretical estimate.** The shop writes 2 MB of log per second, the last complete checkpoint began 300 seconds ago, and replay handles 100 MB per second. That is 2 × 300 = 600 MB of log, and 600 ÷ 100 = 6 seconds.

**How many commits fit through one log?** Suppose a flush takes 2 ms and flushes run one after another. With one commit per flush, the limit is 1,000 ÷ 2 = 500 commits per second. If 30 buyers commit at about the same time, one flush can carry all 30 small records. If it still takes 2 ms, the limit becomes 500 × 30 = 15,000 commits per second. This sharing is called **group commit**.

## 5. Trade-offs and misconceptions

"Writing everything twice must be slower." The buyer waits only for a short write at the end of one file. The pages follow later, in groups. The total volume does grow. PostgreSQL even copies a whole page into the log the first time it changes after a checkpoint, because a power cut can leave an 8 KiB page half written.

"More checkpoints are safer." Confirmed orders are safe either way. Frequent checkpoints shorten replay and cost more page writes. PostgreSQL's default is a checkpoint after 5 minutes, or sooner if about 1 GB of log has piled up.

"The log makes data loss impossible." It covers a crash of the process or the machine, under three conditions:

- **The flush is real.** Some disks report success while the data is still in their own memory.
- **You wait for it.** PostgreSQL can confirm before the flush if you set `synchronous_commit` to `off`. The data stays consistent, and the last few confirmed orders can vanish.
- **The disk survives.** A log on a destroyed disk replays nothing. Chapter 14 sends the log to a second machine.

A `DELETE` without a `WHERE` is logged and replayed as faithfully as any sale.

**What "confirmed" should mean to you.** When you build a service on a database, "saved" on the screen should come after the database reports the commit, not before. Anything you tell a user earlier is a promise the log has not yet made.

## 6. Knowledge Check

1. In section 4, suppose the page with the chair had reached the disk just before the crash, already containing the change of record 45. Was the database allowed to write it? What do readers see after replay, and why?
2. Now suppose the power failed after record 43 was flushed and before 44 was. What may the buyer of the mug have been told, and what does the shop show after the restart?
3. The team raises the time between checkpoints to 20 minutes, and allows enough log for it. Use the rates of section 4 to estimate the longest replay, and assume that a checkpoint itself takes no time. Name one thing that gets better in return.
4. A flush takes 5 ms on a cheaper disk, and commits arrive at 1,000 per second. Can the log keep up with one commit per flush? How many commits must share each flush?

## 7. Micro-exercise

Find the bug: a home-made warehouse program moves one unit from shelf page P, which says 7, to shelf page Q, which says 9, in five steps, which are write page P to disk, add "P becomes 6, Q becomes 10, commit" to the log, flush the log, write page Q to disk, reply "moved"; put a power cut after each of the first four steps, write down for each what P, Q and the log contain, mark every power cut that replay cannot repair, and give an order of the same five steps that has none.

## 8. Feedback and correction

Send your answers and your crash table with READY; the instructor adds a crash between two of your steps and asks what the log can prove, and corrects any answer that treats an old page on disk as a lost order or a reply as proof of a flush.
