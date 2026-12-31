---
sidebar_label: "03 · A log"
mdx:
  format: md
---

# Lesson 03 — The door that locked after 3 seconds

> **Chapter 26** · **Phase 1** · **Estimated time**: 20 min

## 1. A perfect line with a wrong number

Tomas does not overwrite any more. He adds each change as a line at the end of the file, and the last line for a door counts. The old lines stay, so an accident cannot destroy them.

After the next power cut, `door-31` locks again 3 seconds after each opening. People with a pram are too slow. The last line of the file says:

```text
door-31 locks-after 3
```

Tomas had set 30 seconds. The end of the line did not arrive, and what is left is a perfect setting. Nothing about it looks broken.

## 2. The reader needs a way to say no

A file to which one only adds, and in which the old parts never change, is called a **log**. It is not a list of messages for people, like the logs of a server: programs read it. One entry in it is a **record**.

Adding protects the old records. But the last one may be torn, and the reader must notice it. A sign for the end of a line is a beginning, and it is not enough. You know from Lesson 02 that a piece in the middle can be missing while the last piece has arrived. Then the end sign is there, and zeros stand before it.

So the writer must say two things in advance: **how many** bytes follow, and **what** they should add up to.

## 3. Length, checksum, content

ShelfDB is the small store for the settings of all doors that you build in this Chapter and the next. Its log looks like this:

| Part | Bytes | Content |
| --- | ---: | --- |
| Start of the file | 8 | The letters `SHELFLOG` |
| Each record: length | 4 | Number of bytes in the content |
| checksum | 4 | Calculated from the length **and** the content |
| content | 0 to 1,000,000 | Whatever the caller wants |

Numbers stand with the smallest byte first, as in Chapter 02. This is a real file with three records:

```text
$ xxd -g1 log
00000000: 53 48 45 4c 46 4c 4f 47 13 00 00 00 88 00 65 62  SHELFLOG......eb
00000010: 64 6f 6f 72 2d 33 31 20 6f 70 65 6e 73 20 30 38  door-31 opens 08
00000020: 3a 30 30 13 00 00 00 1d 43 2b 11 64 6f 6f 72 2d  :00.....C+.door-
00000030: 33 31 20 6f 70 65 6e 73 20 30 37 3a 33 30 0e 00  31 opens 07:30..
00000040: 00 00 db 0d 6e 5f 64 6f 6f 72 2d 30 37 20 63 6c  ....n_door-07 cl
00000050: 6f 73 65 64                                      osed
```

At position 8 stands `13 00 00 00`, that is 19, the length of `door-31 opens 08:00`. So the first record needs 4 + 4 + 19 = 27 bytes, and the next one begins at 8 + 27 = 35.

![The file as a row: 8 bytes SHELFLOG, then three records at positions 8, 35 and 62, and the end at 84. The first record is drawn larger: length 19, checksum, and 19 bytes of content.](../figures/26-03-records.svg "Each record says where the next one begins. No byte of an old record is ever changed.")

**Which checksum?** The sum from Chapter 09 does not see it when two bytes change places. The usual choice for logs is a **CRC**: each byte is mixed into a register of 32 bits, and the register is shifted between the bytes. So the place of a byte matters, not only its value. `gzip` and PNG pictures use the one called CRC-32, and you build it in Task 1.

For random rubbish, the checksum fits by chance in 1 of 2³² cases, that is 1 of 4,294,967,296. This is a **theoretical estimate**.

**Why does the checksum include the length?** Think of a file whose length has arrived and whose bytes are zeros. The reader finds the length 0 and the checksum 0. The CRC-32 of nothing **is** 0. So 8 zeros would be a perfect empty record, and 800 zeros would be a hundred of them. If the four bytes of the length are included, the right checksum for the length 0 is `2144df1c`, and zeros do not fit.

## 4. Follow the three seconds again

The same accident, now with a record. The writer wanted `door-31 locks-after 30`, 22 bytes. The last byte is missing:

```text
length says                     22 bytes
from here to the end of file    21 bytes      too few: not a good record
```

Now the last piece is there and the middle one is lost:

```text
length says                     22 bytes
from here to the end of file    22 bytes      fits
checksum of these 22 bytes      does not fit  not a good record
```

In both cases the reader stops, and the record before counts. The door locks after the time that was set last and arrived completely.

## 5. Trade-offs and misconceptions

- **A log grows.** The time for `door-31` is there twice, and only the last one counts. Chapter 27 removes the old ones.
- **Finding is slow.** To know the time for `door-31` you must read everything from the start. Chapter 27 builds an index for that.
- **8 bytes for each record.** For the 19 bytes above that is 42 percent more. For a record of 4,000 bytes it is nearly nothing.
- **"The checksum repairs the record."** It only says no. The bytes are lost.
- **"With the checksum I do not need `fsync`."** They do different jobs. `fsync` makes a record safe. The checksum tells you after the accident whether it was. Without `fsync`, a perfect log may simply end much earlier than you think.
- **"The length is correct, I wrote it myself."** After an accident, any four bytes can stand there. Check it before you use it, as in Chapter 09.

**Limit.** A CRC finds accidents. Whoever changes a record on purpose also calculates the new checksum. And it cannot tell you **why** a record is bad.

## 6. Knowledge Check

1. The program adds `door-07 open` to the file of section 3. At which position does the new record begin, which four bytes stand there first, and how long is the file afterwards?
2. A line-based log puts `END` behind each entry. Describe a torn write of an entry with 1,500 bytes that this reader accepts, and say what the checksum does with it.
3. A disk returns `ff` for every byte of a lost sector. Which length does the reader find there? Which check says no first, and what could happen if it was missing?

## 7. Micro-exercise

You read a record by hand. The bytes of a small log from position 8 on are `0d 00 00 00 2e b2 d4 4b`, and then `door-31 08:00`. `gzip` writes the CRC-32 of its input near its end, so you can use it as a calculator: `printf 123456789 | gzip -c | tail -c 8 | head -c 4 | xxd -g1`. Calculate the checksum of `door-31 08:00` alone, and then of the four bytes of the length followed by the text. `printf '\x0d\0\0\0door-31 08:00'` prints them. Which of the two is in the file? Then change one letter and look again. A good answer has all three results, and says how many of the 8 digits changed with the letter.

## 8. Feedback and correction

Send your results and answers with `READY`. The instructor will give you a dump with one wrong byte, and you say at which position a reader stops. If you wrote "the reader skips the bad record and goes on behind it", ask yourself which four bytes told you where "behind it" is.
