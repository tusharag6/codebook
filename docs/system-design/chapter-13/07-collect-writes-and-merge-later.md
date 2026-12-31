---
sidebar_label: "07 · Collect writes and merge later"
mdx:
  format: md
---

# Lesson 07 — Collect the writes and merge them later

> **Chapter 13** · **Phase 1** · **Estimated time**: 35 min

## 1. Twenty thousand clicks a second

PulseShop starts to save every product view, so that the shop can say "you looked at this on Monday". On a sale day, 20,000 views arrive each second. The index is ordered by buyer, because the page asks for one buyer's views.

Each entry is only 100 bytes, so the team expects 2 MB per second. The disk reports far more than 100 MB per second and falls behind. Nearly nobody reads the data. What is the disk writing?

The team's sum, `20,000 × 100 bytes = 2 MB`, counts only the new data. The disk has to write whatever the storage structure requires, and that can be far more.

## 2. Why a B-tree struggles here

Lesson 02 showed that a new entry belongs in one exact leaf. Views from 20,000 different buyers belong in about 20,000 different leaves. If those leaves are not shared by other changes before they are written, each 100-byte entry causes one 8 KiB page write.

The database does not write 100 bytes on their own. It writes the whole 8 KiB page that holds the entry. If the next view belongs on a different page, that is another full page.

**Theoretical estimate.** 20,000 × 8 KiB is about 164 MB per second. That is 8,192 ÷ 100 ≈ 82 bytes written for each byte of data, before counting the write-ahead log. Lesson 05 called this ratio write amplification.

The B-tree pays now to keep every entry in its final place. What if you delay that work, and do it for many entries at once?

Think of filing letters. You can put each letter in its exact folder the moment it arrives, which means many trips to the cabinet. Or you can collect the day's letters, sort the pile on your desk and file them in one pass. The second way is cheaper to write and leaves more places to look until the filing is done.

## 3. The idea: sort in memory, write once, merge later

A **log-structured merge tree**, or **LSM tree**, does that. Cassandra and RocksDB, two widely used storage systems, are built this way.

1. **Write.** Add the entry to a write-ahead log, as in Lesson 06, so a crash does not lose it. Then add it to a sorted table in memory, the **memtable**.
2. **Flush the memtable.** When it is full, write it to disk as one **sorted file**. The file is never changed again.
3. **Merge.** In the background, read several sorted files, combine them into a larger one and delete the old ones. This is **compaction**. For each key it keeps the newest value.

Because every file is already sorted, merging is like combining two sorted stacks of cards: compare the top cards, take the smaller, repeat. It reads and writes each file from start to end, with no jumping around.

![New entries go to the memtable and the log. A full memtable becomes a new sorted file. Compaction merges several files into a larger one. A read checks the memtable and then the files from new to old.](../figures/13-07-lsm.svg "Blue is the path of a write. Orange is what a read may have to visit.")

An update is just a newer entry. A delete is also an entry, a marker called a **tombstone** that says "this key is gone". Older values stay on disk until compaction reaches them, and the tombstone must stay as long as an older file could still hold the key.

**One key through time.** Write `lamp = 5`, later `lamp = 4`, then delete it. Three files may now hold `5`, `4` and a tombstone. A read checks the newest first, meets the tombstone and answers "not found". Only compaction can throw all three away.

The price appears when you read. The key could be in the memtable or in any file, so a lookup goes from newest to oldest and stops at the first match. This works here because each entry holds the whole value, so the newest one is the answer. Some systems, such as Cassandra, can keep separate columns of one row in different files and must then combine them. A key that exists nowhere must be looked for in every file whose range of keys could include it. Here we assume all of them. The number of disk reads for one question is the **read amplification**.

**Skip files that cannot match.** A **Bloom filter** is a small summary of the keys in one file, kept in memory. It starts as a row of bits, all 0. To add a key, a few hash functions turn the key into a few positions, and those bits become 1. To test a key, look at its positions:

A **bit** is a single 0 or 1. A **hash function**, as in Chapter 11, turns a key into a number. Here the number picks a position in the row of bits.

- One of them is 0: the key was never added. Skip the file.
- All are 1: the key **may** be there. Read the file.

## 4. A filter with 16 bits

Suppose there are two hash functions, and the file contains three products.

| Key | Positions | |
| --- | --- | --- |
| lamp | 3 and 9 | added |
| mug | 9 and 14 | added |
| chair | 1 and 6 | added |
| sofa | 3 and 7 | tested: bit 7 is 0, so certainly absent |
| rug | 6 and 14 | tested: both are 1, so "maybe" |

![A row of 16 bits. Bits 1, 3, 6, 9 and 14 are 1. Sofa points to 3 and 7, and 7 is 0. Rug points to 6 and 14, and both are 1.](../figures/13-07-bloom.svg "Rug was never added. Chair set one of its bits and mug set the other.")

The rug is a **false positive**: the filter says "maybe", the file is read, and nothing is there. You lose time and still get the right answer. A **false negative**, saying "absent" for a key that was added, cannot happen in a correct filter, because adding a key sets all of its bits and nothing sets them back.

**Theoretical estimate at full size.** Give a filter 10 bits per key and 7 hash functions. About half of all bits are then 1. An absent key passes only if all 7 of its positions happen to be 1: 0.5 multiplied by itself 7 times is about 0.008, or 0.8%.

| Lookup of an absent key in 8 files | File reads |
| --- | --- |
| Without filters | 8 |
| With filters | 8 × 0.008 ≈ 0.06 |

For 100 million keys the filters need 1,000 million bits, which is 125 MB of memory. The estimate assumes hash functions that spread keys evenly and files that hold no more keys than planned.

**From bits to bytes.** `100,000,000 × 10 = 1,000,000,000` bits. A byte is 8 bits, so that is 125,000,000 bytes.

## 5. Trade-offs and misconceptions

| | B-tree | LSM tree |
| --- | --- | --- |
| Write | Changes pages in place, often scattered | Writes whole sorted files, then rewrites them in merges |
| Read one key | One path | Memtable and perhaps several files |
| Extra space | Partly empty pages | Old values and tombstones until compaction |

"An LSM tree writes each byte once." Compaction writes it again and again. RocksDB's tuning guide works through one example with a write amplification of 33, without the log. At 2 MB of views per second that is 66 MB per second, less than 164 but far more than 2. The writes are also large and in order.

"Compaction is free, because it runs in the background." It shares the disk with your buyers. If writes arrive faster than it can merge, files pile up, reads slow down, and the database may hold back new writes.

"LSM is the modern choice, so it is better." The 82 above needs scattered keys and little sharing of pages. If neighbouring entries arrive together, one page write serves many of them, and the B-tree gives you its simpler reads at little cost. Measure with your own keys.

**Which one am I likely using?** PostgreSQL keeps a table as a heap and its ordinary indexes as B-trees, as in the earlier Lessons. Both change pages that already exist, unlike the files of an LSM tree. You meet LSM trees when you choose a system built for heavy writing, such as Cassandra, or a library such as RocksDB. You do not switch a PostgreSQL table to it with a setting.

## 6. Knowledge Check

1. A bot looks up 5,000 absent keys per second. There are 12 files and each filter has a false positive rate of 1%. Estimate the file reads per second without filters and with them.
2. A page asks for all views of one buyer between Monday and Wednesday. The filters were built from the full key, buyer plus exact time. Can they help? What must the database do in each file?
3. A colleague wants to remove `mug` from the filter in section 4 by setting bits 9 and 14 back to 0. Which later answer becomes wrong, and is that kind of error harmless?
4. The product catalog gets 40 edits and 9,000 lookups per second, and it fits in memory. The view history is as in section 1. Which tree do you suggest for each? Name the cost you accept.

## 7. Micro-exercise

Build a tiny filter with 13 bits, where a number `n` sets positions `n % 11` and `n % 13`: add 5, 20 and 34, list the bits that are 1, and find by hand one number below 100 that was never added and still passes; then run a short loop in Node.js that counts how many numbers from 1 to 1,000, leaving out 5, 20 and 34, pass, compare the share with the 0.8% of section 4, and explain the difference in one sentence.

## 8. Feedback and correction

Send your answers, your bits and the output of your loop with READY; the instructor doubles the number of keys without adding bits and asks what changes, and corrects any answer that trusts a "maybe" or counts only the first write of each byte.
