---
sidebar_label: "03 · Checksums"
mdx:
  format: md
---

# Lesson 03 — One changed letter

> **Chapter 09** · **Phase 1** · **Estimated time**: 20 min

## 1. Which byte is wrong?

The supplier's archive went over an old modem line, and one byte has changed on the way. Nobody knows which. The real `tar` sees it at once:

```text
$ tar -tf a.tar
tar: This does not look like a tar archive
tar: Skipping to next header
tar: Exiting with failure status due to previous errors
```

How can it know? The name in the header is now `nenu` in place of `menu`. That would be a perfectly good name.

## 2. Why the reader needs a second opinion

A damaged header is worse than a missing one. If the size is wrong, the walk continues at the wrong place, and everything behind it is nonsense. If the name is wrong, the file lands somewhere else. From the damaged field alone you cannot see it.

So the writer adds something that can be calculated from the other bytes: a **checksum**. The reader calculates it again. If the two differ, something has changed between writing and reading.

## 3. The checksum of tar

It is the simplest one that exists: **the sum of all 512 bytes of the header**, each as a number from 0 to 255. The result is written as octal digits into the field at offset 148.

There is one problem. The checksum is a part of the header itself. When it is calculated, its own field must have an agreed content. The agreement: **for the calculation, these 8 bytes count as spaces**, that is 32 each, whatever stands there now.

The bytes count as `unsigned char`. With a normal `char`, a byte above 127 becomes negative on your computer, and the sum is wrong as soon as a name contains an `ü`. Some old programs made this mistake, and their archives still exist.

For `menu` above, the field contains `010222`. In base 10 that is 4,242. If the `m` becomes an `n`, the sum is 4,243. The two no longer fit together.

![Two headers. In the first, the bytes add up to 4,242 and the field says 4,242. In the second, m has become n, the sum is 4,243, and the field still says 4,242.](../figures/09-03-checksum.svg "The reader calculates the sum again. It does not know which byte is wrong, only that one is.")

## 4. What it does not see

Look at three small experiments with the same archive. Two letters of the name change places:

```text
$ tar -tf b.tar
emnu
```

No error. A sum does not depend on the order. Now one letter of the **content** changes, from `s` to `S`:

```text
$ tar -xOf d.tar
Soup
bread
$ echo $?
0
```

No error either. The checksum covers only the header. For the content, `tar` has no check at all.

And the third: somebody changes the name on purpose, calculates the new sum and writes it into the field. That takes a few lines of code. This archive is in perfect order, as far as anybody can tell.

So there are different tools for different questions:

| Question | Tool |
| --- | --- |
| Has a cable or a disk changed something **by accident**? | A checksum. Better ones than a sum exist, for example **CRC**, which also depends on the order. |
| Are these two large files the same? | A **cryptographic hash** such as SHA-256. Nobody can construct a second file with the same value on purpose. |
| Does this file really come from the supplier? | A **signature**, made with a secret key. |

A hash alone does not answer the last question. If a stranger can exchange the file on the server, they can also exchange the hash that lies beside it.

## 5. Trade-offs and misconceptions

- **"The checksum is right, so the file is good."** It says only: it has probably not changed by accident since it was written. It says nothing about what the writer had in mind.
- **"The network checks it for me."** Every packet has a checksum of 16 bits. A study of real traffic in the year 2000 found that this check had surprisingly much to do, often because of faulty computers and routers. From this the authors calculated that some damaged packets pass it. For large amounts of data, that happens. So good formats and tools check once more, from end to end. `gzip` does it, and so `.tar.gz` is better protected than `.tar`.
- **"If the check fails, I repair it."** From a sum you cannot see what it was before. There are codes that can repair, with more extra bytes. The disks and the memory of servers use them.
- **"Then I also check what is inside a correct header."** Yes, that is exactly the point. The checksum comes **first**, because without it no field means anything. Then each field needs its own check, and Lesson 04 is about that.

**What does it cost?** The sum over 512 bytes is nothing compared to reading them. Even a cryptographic hash usually runs at more than a gigabyte per second on a modern processor. Checks are rarely left out because of time, but mostly because nobody thought of the case.

**What should the tool do** when it finds damage? Three possible answers: stop, skip this entry, or go on and be quiet. The third one is never right. The first is safe, the second saves more. For an import that runs at night, stopping with a clear message and exit code 1 is best, and the old data stays valid.

**Limit.** A block of zeros has the sum 256, from the 8 spaces, and the field contains no digits. So test for the end first. Otherwise each good archive ends with "damaged header".

## 6. Knowledge Check

1. A single bit in the field `time` changes. Does the reader notice? And a single bit in the padding behind a content? Give the reason for both.
2. A program calculates the checksum and forgets the agreement about the eight spaces. It reads its own archives without a problem. When does the mistake come to light, and what does it teach about tests?
3. The supplier puts `lunch.tar` and `lunch.sha256` on the same web page. Against which of these does that help: a broken download; a full disk at the supplier; an intruder on the web server? Give a better way for the case in which it does not help.

## 7. Micro-exercise

Write a small program `sum` that reads 512 bytes from standard input, calculates the sum with the agreement, and prints it in base 8 and base 10. Compare it with the field in `head -c 512 tests/data/lunch.tar | xxd`. Then make a copy of the archive and change one byte: `printf X | dd of=copy.tar bs=1 seek=0 conv=notrunc`. Before each trial, predict whether the real `tar -tf copy.tar` complains: a byte of the name, a byte of the content at offset 1024, and a byte in the last block of the file. A good answer has the program, the sum, and three predictions with results.

## 8. Feedback and correction

Send your program and answers with `READY`. The instructor will describe a change of an archive, and you say who notices it: the sum, a hash, a signature or nobody. If your sum is wrong by a small amount, look at the type with which you add the bytes, and at the 8 spaces.
