---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 27 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — the index

- **[Bitcask](https://docs.riak.com/riak/kv/latest/setup/planning/backend/bitcask/index.html)** — Riak documentation. **What happened.** The manual of a distributed database describes for whom this kind of store is right. **Why it matters here.** It is your store with more settings. **Look for** its weaknesses, and check which of them yours has too.
- **[Build Your Own Database](https://nan.fyi/database)** — nan.fyi. **What happened.** An interactive page builds a store step by step, with small moving pictures: a file, an index, and then sorted files. **Why it matters here.** You can click through a search with and without an index. **Look for** the two problems of a hash table that the page names, and keep them until Lesson 05.

## Lesson 02 — tombstones

- **[How Discord Stores Billions of Messages](https://discord.com/blog/how-discord-stores-billions-of-messages)** — Stanislav Vishnevskiy, 2017. **What happened.** A chat service moved to a new database, and one channel with a single message made it slow. **Why it matters here.** The reason is section 5 of the Lesson at a large size. **Look for** the second mistake with tombstones: they wrote some without deleting anything.
- **[Tombstones](https://cassandra.apache.org/doc/latest/cassandra/managing/operating/compaction/tombstones.html)** — Apache Cassandra documentation. **What happened.** With copies on several computers, a deleted record can return. **Why it matters here.** It is question 3 of the Lesson with three computers. **Look for** the word "zombie", and for the time that must pass before a tombstone may go.

## Lesson 03 — compaction

- **[Leveled compaction in LevelDB](https://github.com/google/leveldb/blob/main/doc/impl.md)** — Google. **What happened.** The authors calculate how much their compaction reads and writes. **Why it matters here.** It is your table from section 4 for a store that never copies everything at once. **Look for** the section on timing, and find the number that belongs to write amplification.
- **[Read, write & space amplification - pick 2](https://smalldatum.blogspot.com/2015/11/read-write-space-amplification-pick-2_23.html)** — Mark Callaghan, 2015. **What happened.** A database engineer needed fair words to compare stores, and defined three of them. **Why it matters here.** Write amplification is one, and the largest file in your table is another. **Look for** the third one, and say how large it is for ShelfDB.

## Lesson 04 — replacing a file

- **[ext4 and data loss](https://lwn.net/Articles/322823/)** — Jonathan Corbet, 2009. **What happened.** After crashes, users found their settings with 0 bytes. The article explains the reason, and the readers argue below it about who must repair this. **Why it matters here.** They argue about steps 2 and 3 of the Lesson. **Look for** the sequence of calls that the programs used, and decide who was right.
- **[Delayed allocation and the zero-length file problem](https://thunk.org/tytso/blog/2009/03/12/delayed-allocation-and-the-zero-length-file-problem/)** — Theodore Ts'o, 2009. **What happened.** The author of ext4 explains why it worked before by luck. **Why it matters here.** You see how a promise that nobody has made becomes one that everybody expects. **Look for** what the file system does now if a file is replaced.
- **[Files are hard](https://danluu.com/file-consistency/)** — Dan Luu, 2015. **What happened.** An engineer collects how many careful programs lose data. **Why it matters here.** The example in the text grows by one `fsync` after the other, like yours. **Look for** the sentence about `rename` and a crash.

## Lesson 05 — other stores

- **[Appropriate Uses For SQLite](https://www.sqlite.org/whentouse.html)** — SQLite documentation. **What happened.** The authors of a database say honestly when you should take another one. **Why it matters here.** You can use the page as a checklist for the exercise. **Look for** the short checklist at the end.
- **[How does SQLite work? Part 2: btrees!](https://jvns.ca/blog/2014/10/02/how-does-sqlite-work-part-2-btrees/)** — Julia Evans, 2014. **What happened.** Somebody adds a few `printf` lines to a database and watches it search. **Why it matters here.** It is the same step as the `strace` in section 3. **Look for** how many pages one search reads, and why there are two searches.

## After the Tasks

- **[Bitcask: A Log-Structured Hash Table for Fast Key/Value Data](https://riak.com/assets/bitcask-intro.pdf)** — Justin Sheehy and David Smith, 2010. **What happened.** Six pages describe the whole design. **Why it matters here.** After Task 2 you can read it like a letter from a colleague. **Look for** the "hint file", and say which cost from your Experiment it removes.
- **[Introducing Quicksilver](https://blog.cloudflare.com/introducing-quicksilver-configuration-distribution-at-internet-scale/)** — Geoffrey Plouviez, 2020. **What happened.** Cloudflare keeps settings on every one of its servers, as Harborline does on its doors, and had to replace its store. **Why it matters here.** The reasons are locks, damaged files after a crash, and restarts. **Look for** what they demand of the new store, and count how many points ShelfDB fulfils.
