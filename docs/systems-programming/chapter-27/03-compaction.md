---
sidebar_label: "03 · Compaction"
mdx:
  format: md
---

# Lesson 03 — Full after 123 days

> **Chapter 27** · **Phase 1** · **Estimated time**: 20 min

## 1. Two settings and no room

`door-07` writes down when it was opened last. One setting, always the same key. The door opens 600 times a day, and each record needs 27 bytes.

After 123 days the small computer reports `No space left on device`. The disk had 2,000,000 free bytes when it was installed. Ines looks into the store:

```text
$ shelf list s
door-07/name
door-07/last
```

Two keys. Their values are `side` and `09:02`. She calculates: 600 × 27 bytes = 16,200 bytes a day, and 2,000,000 / 16,200 = 123. The store has kept every single opening of the door, and nobody can ever ask for one of them, because the index leads only to the last.

## 2. Most of the file is rubbish

A log only grows, and that was the price for its safety. But look at what the records are worth today. Here is a small store of the same kind, after the door was opened four times and one setting was made and deleted:

| Position | Content | Does it still count? |
| ---: | --- | --- |
| 8 | `+door-07/name` 0 `side` | **yes** |
| 34 | `+door-07/last` 0 `08:01` | no, replaced |
| 61 | `+door-07/last` 0 `08:14` | no, replaced |
| 88 | `+door-07/last` 0 `08:15` | no, replaced |
| 115 | `+door-07/last` 0 `09:02` | **yes** |
| 142 | `+door-07/open-for` 0 `5` | no, deleted |
| 169 | `-door-07/open-for` 0 | no, there is nothing left to cancel |

195 bytes in all. The two records that count need 26 + 27 bytes. With the 8 letters at the beginning, 61 bytes would be enough.

You cannot take out the rubbish in place. If the record at 34 disappears, all others must move, and a power cut in the middle of the moving leaves a file that is neither old nor new.

## 3. Write a small one beside it

The way out is the one you know from moving house: take only what you need into the new place, and give up the old one afterwards.

```text
$ shelf compact s
195 bytes before, 61 after
```

This is called **compaction**. It has three parts:

1. Begin a new, empty log beside the old one.
2. For each line of the index, read this record from the old log and add it to the new one. Note its new position.
3. Put the new file in the place of the old one, and use the new positions from then on.

![Above the old log with seven records at 8, 34, 61, 88, 115, 142 and 169. Two of them are marked. Below the new log with only these two, at 8 and 34, and a length of 61.](../figures/27-03-compaction.svg "Copied is what the index leads to. All other records are never even read.")

**The index does the whole search.** The copy never asks "is this record still good?". What no line of the index leads to is not copied. Neither replaced values nor tombstones arrive in the new file.

**Why may the tombstones go?** A tombstone cancels a record before it. In the new log there is no such record. This is true only because the **whole** log is copied at once.

**All positions are new.** `door-07/last` was at 115, and now it is at 34. An index with old positions leads into the middle of other records. So a compaction makes a new file **and** a new index, and both are exchanged together.

Step 3 has traps of its own. It gets the next Lesson.

## 4. How often?

After every change, the file would always be small. Then one change of 27 bytes copies everything. Never is the other end, and you have seen where it leads. So you wait until a certain share of the file is rubbish. Which share?

Take a store in which 1,000,000 bytes count. You compact when the share of rubbish reaches one half. At that moment the file has 2,000,000 bytes. So 1,000,000 bytes of changes were written, and now 1,000,000 bytes are copied. For each byte that somebody wanted to save, the disk writes 2.

This factor is called **write amplification**. **Theoretical estimates** for three rules:

| Compact when the rubbish is | Largest file | Changes until then | Copied each time | Written per byte of change |
| --- | ---: | ---: | ---: | ---: |
| 1/4 of the file | 1,333,333 | 333,333 | 1,000,000 | 4 |
| 1/2 | 2,000,000 | 1,000,000 | 1,000,000 | 2 |
| 3/4 | 4,000,000 | 3,000,000 | 1,000,000 | 1.33 |

Less room costs more writing. There is no free row in this table. Your store compacts when more than half is rubbish. It leaves small logs alone, because there is little to win: under 100,000 bytes it does nothing.

## 5. Trade-offs and misconceptions

- **It needs room to make room.** During the copy, both files exist. With the rule "one half" that is 2,000,000 + 1,000,000 bytes. On a disk that is already full, the compaction fails. So begin early.
- **Everybody waits.** While the copy runs, your store does nothing else. For 1 MB nobody notices. For 100 GB, real stores do it in small pieces and beside their other work, and must handle changes that arrive in the middle.
- **It is not a backup.** Afterwards, the old values are gone. If a log was also your history, copy it first.
- **"Deleted and compacted is erased."** The name of the old file is gone, and its bytes stay on the disk until something else is written there. Old copies on other computers know nothing of it.
- **Starting becomes fast again.** The start reads the new file, and so only what counts.

**Limit.** The table assumes that changes hit the same keys again and again. If each change brings a **new** key, nothing becomes rubbish, compaction saves nothing, and only a larger disk helps.

## 6. Knowledge Check

1. A log has these records, with the size of the content: `+a` 10, `+b` 30, `+a` 12, `-b` 5, `+c` 20, `+a` 8. How long is the file before and after a compaction? At which positions do the remaining records begin, if they are copied in the order a, c?
2. A store has 500,000 bytes that count, and compacts when 4/5 of the file are rubbish. How large does the file get, how much free room must the disk have for the copy at that moment, and how many bytes are written per byte of change?
3. Tomas wants to save time: "I do not copy at all. I overwrite the old records with zeros." Which part of the problem does this solve, and what does the recovery from Chapter 26 do with this file at the next start?

## 7. Micro-exercise

Decide and defend. Choose a rule for each of three stores: `door-07` with 2 MB of disk, whose memory chip wears out from writing; `web-03` with 40 MB that count, 500 GB of free disk and people who wait for answers all day; and a store that gets 1,000 new keys a day and never changes an old one. For each one say at which share of rubbish it compacts, or at which time of day, or never, and calculate the largest file and the write amplification where you can. A good answer names what the rule protects in each case, and what gets worse in exchange.

## 8. Feedback and correction

Send your three rules and the answers with `READY`. The instructor will change one number of a store and ask whether your rule still holds. If your new file contains a tombstone, say which record it should cancel there.
