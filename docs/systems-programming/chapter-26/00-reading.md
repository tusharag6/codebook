---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 26 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — safe

- **[Ensuring data reaches disk](https://lwn.net/Articles/457667/)** — Jeff Moyer, 2011. **What happened.** A kernel developer wrote down which layers a byte passes, because so many programs forget one. **Why it matters here.** It is section 2 of the Lesson with more layers and with code. **Look for** the layer below the kernel that can also lose your bytes.
- **[Fsync Errors](https://wiki.postgresql.org/wiki/Fsync_Errors)** — PostgreSQL wiki, since 2018. **What happened.** The makers of a database learned that a second `fsync` after a failure can report success although data is lost. They compared many systems and changed their program. **Why it matters here.** It is the reason for rule 14 in your Task 2. **Look for** a system that keeps the pages and tries again.

## Lesson 02 — torn writes

- **[Atomic Commit In SQLite](https://www.sqlite.org/atomiccommit.html)** — SQLite documentation. **What happened.** The authors describe step by step, with a drawing for each step, how one change to a file becomes all or nothing. **Why it matters here.** They solve the same problem **without** a log of all changes. **Look for** the section on what they assume about the hardware, and compare it with our fake disk.
- **[Durability: NVMe disks](https://www.evanjones.ca/durability-nvme.html)** — Evan Jones, 2020. **What happened.** An engineer wanted to know what a modern disk really promises, and read its specification. **Why it matters here.** It answers the question about the single sector from section 3. **Look for** the reason why he still would not rely on the promise.

## Lesson 03 — the log

- **[LevelDB, Log format](https://github.com/google/leveldb/blob/main/doc/log_format.md)** — Google. **What happened.** One page describes the log of a store that is used in many programs. **Why it matters here.** You can read it now, field by field. **Look for** the blocks of 32 KB, and find out what they make possible after damage in the middle that your format cannot do.
- **[PostgreSQL, Reliability](https://www.postgresql.org/docs/current/wal-reliability.html)** — PostgreSQL documentation. **What happened.** A database tells its users against which kinds of damage it protects them, and against which it does not. **Why it matters here.** Each record of its log carries a CRC, like yours. **Look for** the kind of file that has no checksum of its own, and why the authors accept that.

## Lesson 04 — recovery

- **[Redis, Persistence](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/)** — Redis documentation. **What happened.** The page tells users what to do when the log was cut off, and when it is damaged. **Why it matters here.** These are the two cases of section 4. **Look for** what the server does by itself in each case, and the warning about the repair tool.
- **[How To Corrupt An SQLite Database File](https://www.sqlite.org/howtocorrupt.html)** — SQLite documentation. **What happened.** The authors collected every way in which people have managed to destroy a file that is built to survive. **Why it matters here.** Most of them are not power cuts. **Look for** one that would destroy your log too.

## Lesson 05 — testing

- **[How SQLite Is Tested](https://www.sqlite.org/testing.html)** — SQLite documentation. **What happened.** A database with few authors has far more test code than program code. **Why it matters here.** The section "Crash Testing" is your Task 3. **Look for** the two ways in which they produce a crash.
- **[We Put a Distributed Database In the Browser](https://tigerbeetle.com/blog/2023-07-11-we-put-a-distributed-database-in-the-browser/)** — Phil Eaton and Joran Dirk Greef, 2023. **What happened.** A team turned its simulator, with fake disks and a fake network, into a game that you can play. **Why it matters here.** It is your loop with several computers. **Look for** how much real time one second of simulation replaces.

## After the Tasks

- **[Redis persistence demystified](https://antirez.com/news/476)** — antirez, the author of Redis. **What happened.** He answers people who called his store unsafe, and explains what each setting can lose. **Why it matters here.** You can check each of his sentences against your own promise. **Look for** the five steps of one write, and mark the one at which your `journal` says `safe`.
- **[RFC 1952](https://www.rfc-editor.org/rfc/rfc1952)** — Peter Deutsch, 1996. **What happened.** The description of the `gzip` format ends with a CRC-32 in C. **Why it matters here.** It does the same as yours with far fewer steps per byte. **Look for** the table, and work out which of your loops it replaces.
