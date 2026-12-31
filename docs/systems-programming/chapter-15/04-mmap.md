---
sidebar_label: "04 · Mmap"
mdx:
  format: md
---

# Lesson 04 — Line 12 million in a millisecond

> **Chapter 15** · **Phase 1** · **Estimated time**: 25 min

## 1. One badge out of twenty million

`web-03` has a file with all badges that Harborline ever printed: 20,000,000 lines, each with exactly 16 bytes, together 320,000,000 bytes. Somebody at the phone wants to know what stands in line 12,345,678.

Tomas uses `sed -n '12345678p' badges`. That takes 0.42 seconds, because `sed` has to read and count all lines before it. Ines has a small program that shows the line at once. Its source contains no `read` at all. It treats the file as if it were an array.

## 2. The detour through your buffer

With `read`, the bytes make a detour. The kernel already holds the pages of a file in its memory, as you know from Chapter 06. `read` copies them into your buffer. For a copy of the whole file you would need another 320 MB, although you want 16 bytes.

Lesson 03 gives a better idea. A region of the memory map has a file name in it. The page table can lead to any frame. So the kernel could simply put **the frame that already holds the file** into your page table.

## 3. A file as a region

That is what `mmap` does. It makes a new region in your memory map:

```c
int fd = open("badges", O_RDONLY);
struct stat info;
fstat(fd, &info);
char *file = mmap(NULL, info.st_size, PROT_READ, MAP_PRIVATE, fd, 0);
if (file == MAP_FAILED) { perror("mmap"); return 1; }
close(fd);
```

The values are: `NULL`, so that the kernel chooses the address; the length; what you want to do, `PROT_READ` or also `| PROT_WRITE`; the kind; the descriptor; and the place in the file, which must be a multiple of the page size. The answer for a failure is `MAP_FAILED`, **not** `NULL`. After that, the descriptor may be closed. `munmap(file, length)` removes the region.

Nothing has been read yet. The first touch of a page causes a page fault, and the kernel brings the right page of the file. The rest of the file stays where it is.

**The kind decides who sees your changes.**

- `MAP_SHARED`: you write into the pages of the file itself. All other processes see it, and the kernel writes it to the disk later.
- `MAP_PRIVATE`: your first write into a page makes a copy for you. It is copy-on-write from Lesson 03. The file never changes.

In `/proc/PID/maps`, this is the fourth letter, `s` or `p`.

There is also a mapping without a file: `MAP_PRIVATE | MAP_ANONYMOUS` with the descriptor -1 gives empty pages. That is how a program gets fresh memory from the kernel, and Chapter 16 builds on it.

## 4. Walk to line 12,345,678

```text
place in the file   (12,345,678 - 1) × 16   =  197,530,832
page of the file    197,530,832 / 4,096     =  48,225, rest 1,232
```

So the program prints 15 bytes from `file + 197530832`. The processor finds no line for this page. The kernel brings page 48,225 of the file, and the instruction runs again. **Measured result:** the program needed 1 millisecond in all. The file has 78,125 pages, and there were 9 page faults, some of them for `printf`.

![The file as a row of pages from 0 to 78,124. Page 48,225 is orange and is led by the page table into the region of the program. All other pages have no line in the table.](../figures/15-04-mmap.svg "The region is as large as the file. Only the page that was touched is connected.")

The two kinds, seen in a file `state` that contains `open` with two spaces. Both times a program writes `closed` over it, through a mapping:

```text
$ ./two private
in memory: closed
$ cat state
open
$ ./two shared
in memory: closed
$ cat state
closed
```

You have used this all the time without knowing it. The code of every program and of the C library is a private mapping of a file. That is why `keeper` stood in its own memory map in Lesson 02, and why a program of 100 MB starts at once.

## 5. Trade-offs and misconceptions

`mmap` is not simply "the fast `read`". For reading a file once from beginning to end, `read` with a good buffer is about as fast, and simpler. Page faults cost time too. A mapping is strong when you **jump** in a large file, when many processes use the same file, or when a file is loaded only in parts.

Its weak point is errors. `read` can return -1. A pointer cannot. If the disk fails, or if somebody makes the file shorter while you hold the region, the page behind your address no longer exists. The kernel can only send a signal:

```text
$ ./shrink
x
Bus error
```

This is `SIGBUS`, and the shell shows the exit code 135. The region was there, but the file behind it was not. For this reason, SQLite has the use of `mmap` for its files switched off unless you ask for it.

- **"With `MAP_SHARED`, my change is saved."** It is in the kernel's memory, the second layer from Chapter 06. For the disk there is `msync`, the brother of `fsync`.
- **"I can write behind the end to make the file longer."** No. The mapping never changes the length. A few bytes behind the end can be written in the last page, and they are lost.
- **"An empty file gives an empty region."** The length 0 is an error. Tools must handle empty files separately.
- **"`mmap` uses as much memory as the file is long."** It uses addresses. Memory comes with each touch, and the kernel can take unchanged pages back whenever it likes.

**Limit.** The time of 1 ms was measured with a file that was already in the kernel's memory. If page 48,225 must come from a disk, the first touch takes as long as the disk needs.

## 6. Knowledge Check

1. A file holds records of 64 bytes, numbered from 0. In which page of the file does record 100,000 begin, and at which place in the page? Can a record of this file lie on two pages?
2. Choose `MAP_SHARED`, `MAP_PRIVATE` or neither, with a reason: two processes count visitors in one common number; an editor shows a file of 2 GB and lets you try out changes; a tool reads a pipe.
3. A log viewer maps a log file. Every night the log is cut to length 0, and the viewer dies. Explain how. Name the way of replacing a file from Chapter 07 with which the viewer would survive, and say what it would show then.

## 7. Micro-exercise

Make a file with `printf 'open  \n' > state`. Write the program `two` from section 4: map 7 bytes with `PROT_READ | PROT_WRITE`, copy the six letters `closed` over them with `memcpy`, and choose the kind by the first word. Predict the four outputs. Then let the program wait at the end with `getchar()`. Look from a second terminal at its line in `/proc/PID/maps`, and find the letter for the kind. A good answer has the four outputs, the two lines of the map, and an explanation of the length that these lines show for a file of 7 bytes.

## 8. Feedback and correction

Send your outputs and answers with `READY`. The instructor will name a tool from an earlier Chapter and ask whether a mapping would help it. If you answered "always, because it copies less", think of the file that is read once, and of the one that is getting shorter.
