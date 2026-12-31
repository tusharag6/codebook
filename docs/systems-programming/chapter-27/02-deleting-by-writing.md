---
sidebar_label: "02 · Deleting by writing"
mdx:
  format: md
---

# Lesson 02 — The card that opened again

> **Chapter 27** · **Phase 1** · **Estimated time**: 15 min

## 1. Thursday, 06:10

A technician has left the company. On Tuesday Tomas deletes the card 4711 from the store with the key cards. He tests it at the door: red light. He is careful, so he tests it again on Wednesday. Red light.

On Wednesday night `web-03` gets an update and starts again. On Thursday at 06:10, the card 4711 opens the door to the server room.

Nobody has added the card again. The log has no wrong byte, and all checksums fit.

## 2. Who remembers a deletion?

Tomas's `delete` did one thing: it took the line for `card-4711` out of the index. The index is in memory. As long as the program ran, the card was gone.

Then the program ended, and the index with it. The start builds a new one from the log. And the log says, at position 8, what it has said since last year: card 4711 opens all doors. Nothing behind it says anything else.

You cannot remove the record from the log. In the middle of the file you could only overwrite it, and Chapter 26 has shown what a power cut does to that. **In a log, forgetting must be written down too.**

## 3. A record that says "gone"

So `delete` adds a record: "this key has no value from here on". Such a record is called a **tombstone**. In ShelfDB its content has the sign `-` instead of `+`, then the key and a byte 0, and no value.

```text
$ shelf set cards card-4711 all-doors
$ shelf set cards card-0815 door-07
$ shelf delete cards card-4711
$ tail -c 19 cards/log | xxd -g1
00000000: 0b 00 00 00 e5 f3 f0 c5 2d 63 61 72 64 2d 34 37  ........-card-47
00000010: 31 31 00                                         11.
```

`shelf` is the tool that you build in this Chapter. The file has 81 bytes now. It has **grown** by 19 bytes, because something was deleted.

The start reads the records in order, as always:

| Position | Size | Content | Index afterwards |
| ---: | ---: | --- | --- |
| 8 | 20 | `+card-4711` 0 `all-doors` | 4711 → 8 |
| 36 | 18 | `+card-0815` 0 `door-07` | 4711 → 8, 0815 → 36 |
| 62 | 11 | `-card-4711` 0 | 0815 → 36 |

![Two starts. Above, the log has two records and the index after the start has both cards. Below, the log has a third record, a tombstone for card 4711 at position 62, and the index after the start has only card 0815.](../figures/27-02-tombstone.svg "Both stores showed a red light before the restart. Only the lower one shows it afterwards.")

A tombstone is a promise like every other record. It is safe only after a `fsync`. If a colleague hears "the card is blocked" before that, a power cut can open the door again.

**And a value that is not there?** A deleted key and an empty value are different things. `card-4711` with an empty value is a card without rights. A deleted `card-4711` is an unknown card. The sign in front of the key keeps the two apart.

## 4. Gone, and still there

Tomas looks for the old line in the file:

```text
$ shelf get cards card-4711
shelf: card-4711: No such file or directory
$ grep -ac all-doors cards/log
1
```

The store says that there is no such card. `grep` finds a line with its rights in the same file. Both are right. The tombstone has made the record unreachable, and has not removed one byte of it.

For a door, that is enough. If a customer asks you to erase what you know about a person, it is not. The next Lesson removes the bytes.

## 5. Trade-offs and misconceptions

- **Deleting makes the file larger.** On a full disk, `delete` can fail, because it needs room to write. Whoever wants to free room by deleting must think of this early.
- **Tombstones cost time.** Each start reads the record **and** its tombstone, to learn that there is nothing. Discord, a chat service, stored messages in a database called Cassandra, which also deletes with tombstones. In one channel, nearly all messages had been deleted. To show the one that was left, the database had to go through millions of tombstones, and loading the channel took 20 seconds.
- **"I can leave out the tombstone if the key is new."** Only if no record of this key is anywhere in the log. A key that does not exist now can have a long past.
- **A tombstone for a key that does not exist** does no harm, and only takes room. ShelfDB says "no such key" instead, so a wrong letter is noticed.

**Limit.** A tombstone works because the records are read in one fixed order, and it stands behind the record that it cancels. If a store has several files, or copies on several computers, somebody must first decide what "behind" means.

## 6. Knowledge Check

1. A log has these records in this order: `+a` 1, `+b` 2, `-a`, `+c` 3, `+a` 4, `-c`, `-b`, `+b` with an empty value. Which keys exist after a start, and with which values?
2. Tomas deletes a card, and the power fails before the `fsync`. Which two states are possible after the restart? What may the tool have printed until then, and what not?
3. Another store keeps two files. The old one contains `+card-4711`, and the new one contains `-card-4711`. To save room, somebody copies the **new** file without its tombstones. "They only say that something is gone, and gone things need no room." What happens at the next start, and when would it have been safe to leave the tombstone out?

## 7. Micro-exercise

Find the bug. A colleague avoids tombstones. His `delete` sets the key to the value `deleted`, and his `get` says "no such key" if it finds this value. The tests are green. Find three situations in which this store does something that yours does not do. Think of the list of all keys, of the people who choose values, and of the room in the index. For each one write the commands and the wrong output. A good answer has at least one case in which a customer loses a setting, and says which single byte of our format prevents it.

## 8. Feedback and correction

Send your three situations and the answers with `READY`. The instructor will shuffle a list of records and ask for the index. If you wrote "delete removes the record", say which of the two you mean, the line in the index or the bytes in the file, and which one survives a restart.
