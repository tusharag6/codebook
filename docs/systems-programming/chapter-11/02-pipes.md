---
sidebar_label: "02 · Pipes"
mdx:
  format: md
---

# Lesson 02 — It worked with 12,700 badges

> **Chapter 11** · **Phase 1** · **Estimated time**: 25 min

## 1. Fine on Monday, silent on Tuesday

A program on `web-03` asks another program for the list of all badge numbers and reports its size. On Monday there are 12,700 badges:

```text
$ ./ask 12700
65094 bytes
```

On Tuesday Harborline has printed 100 more. `./ask 12800` prints nothing. It does not end, and it does not crash. In a second window, both programs are asleep:

```text
    PID    PPID STAT COMMAND
  50834   50812 S+   ./ask 12800
  50836   50834 S+   seq 12800
```

`seq` stands for the program that prints the numbers. `S` means that a process sleeps because it waits for something. The `+` belongs to Chapter 12. But each of them is waiting for what?

## 2. A file in between is not enough

One program has a result, and another one needs it. With Lesson 01 you could do it through a file: the first writes, then the second reads. That works, and it has three costs. The disk must have room for everything. The second program cannot begin before the first has finished. And somebody has to delete the file, also after a crash.

What you want is smaller: a place in memory where one program puts bytes in and the other one takes them out, both at the same time.

## 3. A small store with two ends

The kernel offers such a place. It is called a **pipe**, and one call makes it:

```c
int ends[2];
pipe(ends);
```

`pipe` fills in two descriptors. From `ends[0]` you read, and to `ends[1]` you write. The numbers are easy to remember: 0 reads and 1 writes, as with standard input and standard output. Bytes go in one direction only, and they come out in the order in which they went in.

A pipe alone is of little use, because both ends belong to one process. But `fork` copies the table of descriptors. After `fork`, parent and child both have both ends. One of them writes, and the other one reads. With `dup2`, an end can even become the standard output of a program that knows nothing about it.

The store is **small**: 65,536 bytes on Linux. So what happens at its borders? The kernel stops the process and lets it sleep:

| Situation | What the call does |
| --- | --- |
| `read`, and there are bytes | returns what is there, at most what you asked for |
| `read`, and the pipe is empty | sleeps until bytes arrive |
| `write`, and there is room | copies the bytes and returns |
| `write`, and the pipe is full | sleeps until somebody has read |

Nobody has to program this waiting. A fast writer is slowed down to the speed of its reader, and the store never grows. For example, a program that writes 1 KB again and again, and reports each time, gets this far if nobody reads:

```text
63 KB
64 KB
```

After that it is silent. This is a **measured result**.

![Two states of the pipe in ask. On the left with 12,700 badges, 65,094 of 65,536 bytes are used and seq can end. On the right with 12,800 badges the pipe is full, the list has 158 bytes too many, seq sleeps in write, and ask sleeps in waitpid.](../figures/11-02-full.svg "On the right, each one waits for the other.")

## 4. Two sleepers

Now look into `ask`. The child has its output connected to the pipe and runs `seq`. The parent does this:

```c
waitpid(pid, NULL, 0);
while ((got = read(ends[0], block, sizeof block)) > 0) total += got;
```

It sounds tidy: first let the other one finish, then read. Follow it with both numbers.

**12,700 badges.** The list has 65,094 bytes. That is less than 65,536, so everything fits into the pipe. `seq` writes, and ends. `waitpid` returns. The parent reads the bytes, which have waited in the kernel, although their writer is gone.

**12,800 badges.** The list has 65,694 bytes:

```text
65,694 - 65,536 = 158 bytes too many
```

`seq` has to wait in `write` until somebody reads. The parent would read, but only after `seq` has ended. So `seq` waits for the parent, and the parent waits for `seq`. No time limit runs, and no error comes. Such a circle is called a **deadlock**, and Chapter 23 has more of them.

The repair is a change of order: first read until the end, then `waitpid`. Whoever wants to wait for a writer must make sure that somebody reads.

## 5. Trade-offs and misconceptions

- **"Then I make the pipe larger."** The kernel allows that, up to 1 MB for a normal user on this Ubuntu. It only moves the day on which the program stops. The mistake was the order, not the size.
- **Tests with little data prove nothing here.** Everything below 64 KB behaves well. Test each program that uses pipes with 1 MB.
- **Two stores lie one behind the other.** The C library of the writer has its own buffer, as in Chapter 06. If a reader waits although the writer has called `printf`, the text may still be in there. The pipe cannot hand over what it never got.
- **A pipe has no messages.** Three `write` calls can come out as one `read`, or the other way round. Chapter 06 made you read in a loop for this reason.
- **You cannot go back.** There is no position in a pipe, so `lseek` fails. What has been read is gone for everybody.

A file is still the better choice when you need the data twice, or when you want to look at it after a crash.

**Limit.** 65,536 is the usual size, not a promise. The kernel manages the room in pieces of 4,096 bytes and frees a piece only when it has been read completely. If one user has very many pipes, new ones are smaller. Write your programs so that every size works.

## 6. Knowledge Check

1. A writer makes 30 KB per second, and its reader takes 10 KB per second. The pipe holds 64 KB and is empty at the start. After how many seconds does the writer have to sleep for the first time? How fast is it from then on? Mark your answer as a theoretical estimate.
2. A program starts `gzip` with **two** pipes, one to its input and one from its output. It writes 10 MB into the first pipe, closes it, and then reads the result from the second. With small texts it works. Describe the circle that appears with 10 MB of photos. The compressed photos have about 10 MB, too.
3. Ines says: "The writer ended an hour ago, and only now I read its data." Is that possible with a pipe? And with 200 KB of data?

## 7. Micro-exercise

Write the program `fill` from section 3: it writes 1 KB to standard output in an endless loop and prints the number of KB to standard error after each `write`. Run `./fill | sleep 2`. Then predict the last number for `./fill | (sleep 2; head -c 8000 | wc -c; sleep 2)`. The parentheses run three commands one after the other, and all of them read from the same pipe. A good answer has the prediction with a calculation, the measured number, and an explanation of the difference. The **Limit** in section 5 contains what you need.

## 8. Feedback and correction

Send your numbers and answers with `READY`. The instructor will describe a program with one pipe and ask who sleeps in which call. If your answer to question 1 was 64 / 30, think about what the reader does in the same seconds.
