---
sidebar_label: "01 · An index"
mdx:
  format: md
---

# Lesson 01 — Nine million bytes for one time

> **Chapter 27** · **Phase 1** · **Estimated time**: 20 min

## 1. Half a second at the door

The log from Chapter 26 has worked for months. `web-03` keeps the opening times of 1,000 doors in it, and each door has been changed 300 times. That makes 300,000 records in 9,000,008 bytes.

Now somebody stands in front of door 500 and holds up a card. The program must know when this door opens. The answer has five letters. To find it, the program reads the log from the beginning to the end, because the **last** record for this door counts, and nobody knows where it is.

One such search took 0.6 seconds here. That is a **measured result** on one computer. In the morning, 40 people come in the same minute, and 40 × 0.6 s = 24 s. So the program reads old times for nearly half of that minute.

## 2. The same bytes, again and again

What does the program learn during the first search? It passes all 300,000 records and sees the newest one of **every** door. Then it returns one time and forgets the rest. The next search begins from zero.

Remembering all values would help, but values can be large, and `door-07` has little memory. Look at what is really missing. The program does not need the value in advance. It needs the **place** of the value. With a place it can go there directly: `pread` from Chapter 26 reads from any position, without the bytes before it.

## 3. A table of places

So the program reads the log once, at its start, and writes down for each key the position of its newest record and the size of its content. A table that leads from a key to a place is called an **index**, like the one at the end of a book.

This is a real store with three records. The first two were made for different keys, the third changes the first one:

```text
$ xxd -g1 s/log
00000000: 53 48 45 4c 46 4c 4f 47 14 00 00 00 cb e1 48 8f  SHELFLOG......H.
00000010: 2b 64 6f 6f 72 2d 33 31 2f 6f 70 65 6e 73 00 30  +door-31/opens.0
00000020: 38 3a 30 30 12 00 00 00 ae 04 ef 42 2b 64 6f 6f  8:00.......B+doo
00000030: 72 2d 30 37 2f 6e 61 6d 65 00 73 69 64 65 14 00  r-07/name.side..
00000040: 00 00 5e a2 06 fc 2b 64 6f 6f 72 2d 33 31 2f 6f  ..^...+door-31/o
00000050: 70 65 6e 73 00 30 37 3a 33 30                    pens.07:30
```

The log does not care what a content means. ShelfDB gives it a form: the sign `+`, the key, a byte 0, the value. The start goes through it like this:

| Position | Size | Content | What the index does |
| ---: | ---: | --- | --- |
| 8 | 20 | `+door-31/opens` 0 `08:00` | new key, place 8 |
| 36 | 18 | `+door-07/name` 0 `side` | new key, place 36 |
| 62 | 20 | `+door-31/opens` 0 `07:30` | key is known, place 8 becomes 62 |

![On the left the index with two lines: door-31/opens leads to 62, size 20, and door-07/name leads to 36, size 18. On the right the log with records at 8, 36 and 62. Arrows lead from the index to the records at 62 and 36. No arrow leads to the record at 8.](../figures/27-01-index.svg "The record at 8 is still in the file. No line of the index leads to it any more.")

Now a question for `door-31/opens` needs two steps: ask the index, get 62 and 20, and read this one record. We asked the big store from section 1 for 100,000 random doors in this way. One answer took 2.3 microseconds. That is a **measured result**, with the log in the page cache.

The index itself lies in memory, and for "key to something" you have a good structure since Chapter 05: a hash table.

## 4. Follow one change

Somebody sets `door-07/name` to `main`. The store does three things, in this order:

```text
1  add the record "+door-07/name" 0 "main" to the log     it begins at 90
2  only if that worked: change the index                  36 becomes 90
3  sync the log, then say "safe"
```

Why this order? Suppose the index is changed first and then the disk is full. Now the index leads to position 90, and nothing is there. The old name is still in the file, but nobody can find it.

And if the power fails after step 1, the index is gone completely. That does no harm. The next start reads the log and builds it again. **The log is the truth, and the index is only a shortcut.** So the index needs no `fsync`, no checksum and no recovery of its own.

## 5. Trade-offs and misconceptions

- **Asking is fast, starting is not.** The start still reads the whole log. For the store of section 1 this took 0.6 s, each time. A program that runs for weeks pays once. A command that starts, answers and ends pays for every question.
- **All keys must fit into memory.** Values stay on the disk. A store with 1,000,000 keys of 13 letters needed 111 MB of memory here, so about 111 bytes per key. This is a **measured result** for our table.
- **"Then I save the index too, and the start is free."** Now two files must agree after every accident. It is possible, and real stores do it, but the log must still win if the two say different things.
- **"The position is enough."** Almost. The length stands in the record, so you could read it first. With the size in the index, the store knows how much room to prepare. The checksum is still looked at, because a disk can fail while the program runs.

**Limit.** 2.3 microseconds is the price if the record is already in the page cache. If it must come from the disk, the price is that of the disk. The index makes sure that this happens for one record, not for 300,000.

**Bitcask**, a store from 2010, has the same design.

## 6. Knowledge Check

1. In the store of section 3, somebody sets `door-07/name` to `main entrance`, 13 letters. At which position does the new record begin, what is its size in the index, and how long is the file afterwards? Which positions have no line in the index then?
2. A door computer has 16 MB of memory for the store. Each value has 50 bytes, and there are 200,000 keys like the ones in section 5. Calculate whether the index fits. Does the answer change if each value has 5,000 bytes?
3. A colleague writes the index to a file at each orderly end, and at the start he reads this file **instead of** the log. Tell two stories in which the store then gives a wrong answer.

## 7. Micro-exercise

Extend a trace. Take a sheet of paper and the store of section 3. Six things happen, one after the other: set `door-02/opens` to `09:00`; set `door-31/opens` to nothing, that is an empty value; set `door-02/opens` to `10:15`; the power fails before any sync, and only the first of these three records has arrived; the store starts again; set `door-02/opens` to `11:00`. Write down the index after each step, with positions and sizes. A good answer shows that the index is empty for a moment, names the positions that disappear with the accident, and has the length of the file at the end.

## 8. Feedback and correction

Send your trace and the answers with `READY`. The instructor will give you a new list of records and ask where the index leads. If you wrote that the index must be synced too, go back to section 4 and say what is lost when it disappears.
