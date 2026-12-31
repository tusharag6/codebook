---
sidebar_label: "02 · Walking an archive"
mdx:
  format: md
---

# Lesson 02 — From header to header

> **Chapter 09** · **Phase 1** · **Estimated time**: 20 min

## 1. The second name is nonsense

Tomas can read the first header. For the second one he skips the content: 11 bytes, as the size says. Then he reads the next 512 bytes and gets this:

```text
menu
(damaged header)
```

The archive is fine. The real `tar` lists both files. Tomas has done exactly what the size told him, and landed in the middle of nothing.

## 2. Why there is padding

A tape could only be read in whole blocks. So `tar` fills everything up to the next multiple of 512 bytes. After the 11 bytes of `menu`, there are 501 zeros. They belong to nobody and are called **padding**.

It still has a use today: each header begins at a multiple of 512. You can jump there without reading what is in between, and a damaged archive can be searched for the next header.

You have seen the same idea in Chapter 07, where files take whole blocks on the disk, and in Chapter 05, where a struct has gaps.

## 3. The walk

An archive is a row, and a program walks along it:

1. Read one block.
2. Is it a header? Then you know the size of the content.
3. The content takes as many blocks as it needs, and the last one is filled up. Read them or skip them.
4. Go back to 1.

How many blocks are needed for `size` bytes? Division in C throws the rest away, so `size / 512` is too small for 11, and right for 512. Find a form that is right for 0, 1, 511, 512 and 513 before you go on. The Knowledge Check asks for it.

**The end** needs an agreement too. A file simply ends. A tape does not, and behind the archive there may be older data. So an archive ends with **two blocks of zeros**. Your reader stops at the first one. What stands behind it does not count.

`tar` also fills up the whole archive to 10,240 bytes by default, once more because of tapes. That is why the smallest archive is so large:

```text
$ ls -l lunch.tar
-rw-r--r-- 1 you you 10240 Dec 24 15:24 lunch.tar
```

![An archive as a row of blocks. Header, one block of content for menu with padding, header, three blocks of content for prices with padding, and two blocks of zeros.](../figures/09-02-blocks.svg "Every header begins at a multiple of 512. The grey rest behind a content belongs to nobody.")

## 4. Three ways an archive can stop

You read with `fread(block, 1, 512, file)`, or with your `read_full` from Chapter 06. Both say how many bytes they got. Look at the possibilities at the place where a header should come:

| What you get | What it means |
| --- | --- |
| 512 bytes, all 0 | The proper end |
| 512 other bytes | A header, or damage. Lesson 03 can tell. |
| 0 bytes | The file ends without the agreed end. Something is missing. |
| between 1 and 511 bytes | Cut in the middle of a header |

And in the content: the header promised 5,000 bytes, and after 600 the file ends. A transfer that broke off looks exactly like this. The archive may have been complete once, and this copy is not.

Two of these cases look like success if you do not pay attention. A loop such as `while (fread(…) == 512)` ends quietly in the third and the fourth row, and the program returns 0. The supplier's transfer broke off, and Harborline imports half of the doors. **A short archive must be louder than a complete one.**

**Skipping, two ways.** You can read the content and throw it away. Or you jump with `fseek`. Jumping is faster for large files. But it has two traps: it does not work on a pipe, as in `curl … | tar -xf -`. And it jumps happily **behind the end of the file**, without an error. If a header promises 8 GB, and the file has 1 KB, you only notice it at the next read. So whoever jumps must compare with the length of the file.

## 5. Trade-offs and misconceptions

- **"The size contains the padding."** It is the size of the content. If you write the padding into the file as well, `menu` gets 512 bytes, 501 of them zeros. Text editors show nothing special. `cmp` does.
- **"The archive has a table of contents."** It does not. To list the names, `tar` must walk through everything. The format `zip` has such a table at its end, so it can find a single file quickly. But you need the end first, and a stream from the network has none yet.
- **"I load the archive into memory first."** For 10 KB that is comfortable. An archive can be larger than the memory. One block of 512 bytes is enough for all of them.
- **"A zero block is the end, so I need not check anything else."** Correct. But why it is the end is the agreement, not the fact that the data stops there.

**Why is this format still alive?** Because it is so simple that it can be written and read in one direction. `tar` can send an archive into a pipe while it is being made, `gzip` presses it together, and a computer on the other side unpacks it, before the first one has finished. That is the reason for `.tar.gz`: two tools, each with one job. Container images consist of such archives too.

**Limit.** A walk like this finds the next header only through the size of the last one. If one size is wrong, everything behind it is read at the wrong place. Real `tar` then searches for the next block that looks like a header, and reports it. Your tool stops. For an import, that is the better choice.

## 6. Knowledge Check

1. Give the formula for the number of blocks for `size` bytes, with whole numbers only. Test it with 0, 1, 511, 512 and 513.
2. An archive contains a folder, a file with 1,300 bytes and an empty file, in this order. At which offsets do the three headers and the end begin? How large is the archive at least?
3. For `-tf`, Tomas writes `while (fread(block, 1, 512, file) == 512)`, prints the name and jumps with `fseek` over the content. After the loop he returns 0. Describe a damaged archive for which his tool prints a name and returns 0, although the content is missing. Which comparison notices it?

## 7. Micro-exercise

Walk by hand. Use the archive `tests/data/lunch.tar` in this Chapter's folder, and only `xxd` with `-s` for the start and `-l` for the length, both in bytes: `xxd -s 0 -l 160 tests/data/lunch.tar`. Find the first size, calculate the offset of the next header, and go there, until the end. A good answer is a table with the offset, name, type and size of each entry, and the offset of the first block of zeros. Check it with `tar -tvf`.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will change one size in your table, and you say what a reader finds at the next place. If your walk arrived in the middle of a text, check whether you added the header itself.
