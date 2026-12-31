---
sidebar_label: "05 · What it cannot do"
mdx:
  format: md
---

# Lesson 05 — The customer with 40 million cards

> **Chapter 27** · **Phase 1** · **Estimated time**: 20 min

## 1. Four wishes on one page

ShelfDB runs on 60 door computers without trouble. Now a customer with 40 million key cards wants to use it too, and sends a list:

1. "All our cards must fit in."
2. "Show me the cards from `card-2024-06` to `card-2024-07`, in order."
3. "When a person gets a new card, the old one is blocked and the new one is opened. Both or neither."
4. "Three programs read and write at the same time."

Tomas says: "We have an index, a log and compaction. What could be missing?" Ines takes a pencil.

## 2. Why each wish is hard

**Memory.** Every key is in the index. Lesson 01 measured about 111 bytes for each. 40,000,000 × 111 bytes = 4,440,000,000 bytes, that is 4.4 GB of memory, before one question is answered. This is a **theoretical estimate** from one measurement.

**Order.** A hash table throws the keys into buckets, and neighbours land far apart. That was the reason why it is fast. To answer wish 2, your store must look at all 40 million keys and sort what fits.

**Both or neither.** Blocking the old card is one record, and opening the new one is another. If the power fails between them, the recovery keeps the first and has never seen the second. The person stands outside with two cards. The two records are each protected by a checksum, and nothing says that they belong together. A group of changes that happens completely or not at all is called a **transaction**.

**Several programs.** Each program has its own index in its own memory. If one adds a record, the others do not know about it. So ShelfDB allows one at a time.

None of these is a bug. Most follow from one decision: **all keys in memory, without order**. It bought you one read per question and a program of a few hundred lines.

## 3. Two families that keep the order on the disk

Other stores give up this decision. Most of them belong to one of two families.

**Keep adding, and sort in pieces.** New changes go to a log as before, and also into a small **sorted** table in memory. When this table is full, it is written to the disk as one sorted file that never changes again. Later, sorted files are merged into larger ones, and there the old values fall out. This is called a **log-structured merge tree**, or LSM tree. LevelDB, RocksDB and Cassandra work like this. Not every key must be in memory: in a sorted file, one key per block is enough to find the block. But a question may have to look into several files, from the newest to the oldest.

**Keep the order in pages.** The file consists of pages of a fixed size, for example 4,096 bytes. Each page holds some keys in order. The page above says which key range is in which page. This is called a **B-tree**. SQLite and most classic databases use it. A page contains more than a hundred short keys, so three steps reach a very large number of them. We made a table with 1,000,000 cards in SQLite, a file of 27,529,216 bytes, and asked for one of them. `strace` showed that three pages of the table were read. This is a **measured result**.

![Three panels. ShelfDB: a hash table in memory with all keys, and one log. LSM tree: a small sorted table in memory, and several sorted files, newest first. B-tree: a page on top, pages below it, and at the bottom the pages with the keys.](../figures/27-05-three-ways.svg "The orange part is what must be in memory all the time.")

A B-tree changes pages **in place**, and you know what a power cut does to that. So it writes a second file first. SQLite can copy the old pages into a **journal** (not your tool) and put them back after an accident. Or it writes the new pages into a log, the **write-ahead log**, and moves them later. Your log is in there again: length, checksum, recovery.

## 4. Which one for which wish?

| | ShelfDB | LSM tree | B-tree |
| --- | --- | --- | --- |
| Keys in memory | all | few | few |
| One question | one record | perhaps several files | a few pages |
| Keys in order | sort them all | yes | yes |
| One change writes | one record | one record, and merging later | whole pages, and a journal |
| Old values take room until | compaction | merging | the page is written again |

For the 40 million cards, Ines suggests SQLite. It has transactions and order, it needs little memory, and several programs can use one file: many may read, and one at a time may write. For the 60 door computers she changes nothing. They have 40 keys each.

## 5. Trade-offs and misconceptions

- **"So ShelfDB is a toy."** Bitcask has the same structure, and is used in a real distributed database called Riak. Its manual names the same condition: all keys must fit into memory.
- **"LSM trees need no compaction, they merge."** Merging **is** compaction, in pieces. And tombstones must be kept until the merge has reached the oldest file that may contain the key.
- **"A B-tree writes less, because it has no log."** To change 5 bytes, it writes at least a whole page, and something for the journal before it.
- **"I add transactions myself, it is only one more record."** It is possible: one record can contain several changes, and one checksum then covers them all.
- **Your own store needs a reason.** You have built one in two Chapters to understand it. For a product, the first question is whether SQLite is enough. Its authors write that it does not compete with large databases, but with `fopen`.

**Limit.** The table compares families, not products. Real stores mix them, and keep pages in memory. Measure with your data before you decide.

## 6. Knowledge Check

1. The customer has a second list: 40 million cards, and only 300,000 of them are used in a normal week. Does that make ShelfDB possible? Which of the three families profits from it, and why?
2. An LSM tree has three sorted files. The oldest contains `card-9` with the value `open`, the middle one a tombstone for `card-9`, and the newest nothing about it. Which files must a question for `card-9` look at, and where may it stop? The two **newer** files are merged into one. May the tombstone be left out?
3. A counter in a shop writes one number, always for the same key, 1,000 times per second, and is asked for it once a day. Compare the three families with the table in section 4. Which one writes the most bytes per change, and which wish from section 1 does nobody need here?

## 7. Micro-exercise

Rank options. Take three programs that you use or could write: the settings of an app on a phone, the history of a chat with search by date, and the stock of a shop with two cash desks. For each one choose between a plain text file replaced with the four steps from Lesson 04, a store like ShelfDB, and SQLite. Put the three options in order and give one number for each program: how many keys, or how many changes per minute. A good answer rejects one option per program with a fact, not with "too simple" or "too slow", and names the event that would change your order.

## 8. Feedback and correction

Send your rankings and the answers with `READY`. The instructor will take one of your choices and multiply one number by 1,000. If your reason was "databases are faster", say which bytes are read or written in both cases, and count them.
