---
sidebar_label: "05 · Opening to write"
mdx:
  format: md
---

# Lesson 05 — The list that ate itself

> **Chapter 06** · **Phase 1** · **Estimated time**: 20 min

## 1. Everybody has left the building

Mia has a new job, and somebody has to take the name off the list for `door-07`. Tomas types:

```text
$ grep -v Mia names > names
grep: names: input file is also the output
$ wc -c names
0 names
```

At eight o'clock nobody can get in. The message of `grep` was correct and came too late. When `grep` started, the list was already empty.

## 2. When exactly was it emptied?

Chapter 00 said that `>` empties the file first, even before the program starts. Now you can say more precisely who does it: the shell opens `names` for writing, and one of the flags says "make it empty". No byte has to be written for that. **The opening itself destroys.**

Every tool that writes files makes this decision: what shall happen if the file is already there?

## 3. Flags, and permissions for a new file

`open` can take several flags. They are put together with `|`, which you know from Chapter 02:

```c
int out = open(name, O_WRONLY | O_CREAT | O_TRUNC, 0666);
```

| Flag | Meaning |
| --- | --- |
| `O_RDONLY`, `O_WRONLY`, `O_RDWR` | Read, write, or both. Exactly one of them. |
| `O_CREAT` | If the file is missing, make it. Then `open` needs a third value. |
| `O_TRUNC` | If the file is there, cut it to 0 bytes, at once |
| `O_APPEND` | Every `write` goes to the end, wherever that is at this moment |
| `O_EXCL` | Together with `O_CREAT`: fail if the file is already there |

`>` in the shell is `O_WRONLY | O_CREAT | O_TRUNC`, and `>>` has `O_APPEND` instead of the last one.

**Without `O_TRUNC` or `O_APPEND`** you write over the old bytes from the front. If the new text is shorter, the end of the old one remains behind it.

**The third value** is the permissions for a **new** file. An old file keeps its own. The number is written in base 8, with a leading 0. Each digit stands for one group of three from Chapter 00: read counts 4, write 2 and execute 1. So `0640` is `rw-r-----`. The kernel then takes away what your **umask** forbids. That is a setting of your shell, here `0022`: nobody but the owner gets write permission. A program that asked for `0666` got this:

```text
-rw-r--r-- 1 you you 0 Dec 24 15:01 n1
```

## 4. The order of the steps

A copying tool opens two files. Look at what happens if both names mean the same file. This is Tomas's first attempt, with `list` as source and target, and `list` contains `Mia`:

```text
in  = open("list", O_RDONLY)                 = 3
out = open("list", O_WRONLY | O_TRUNC)       = 4     the file has 0 bytes now
read(3, …)                                   = 0     the end, already
```

No call fails. The program copies zero bytes successfully and returns 0. The real `cp` answers `'list' and 'list' are the same file`.

![Four steps. Before, and after opening the list for reading, it contains Mia. After opening it for writing with O_TRUNC it is empty. The read that follows answers 0.](../figures/06-05-same-file.svg "The orange step destroys the content, long before the first read.")

**How can a program notice that?** Comparing the names is not enough. `list` and `./list` are the same file, and there are other ways to give a file two names. But the kernel has a number for each file. `fstat(fd, &info)` fills a `struct stat` with everything the kernel knows about an open file. Two fields together identify it: `st_dev`, the disk, and `st_ino`, the number on this disk. If both are equal, it is one file. Chapter 07 is all about this struct. For now you also need `S_ISDIR(info.st_mode)`, which says whether it is a folder, and `info.st_mode & 0777`, the permissions as a number. If you have only a path and no descriptor, `stat(path, &info)` does the same. It returns -1 if nothing is there.

So a careful tool has an order: **first check everything that can go wrong, then open the target.** Everything after that is too late.

## 5. Trade-offs and misconceptions

Even a careful copy can fail in the middle, because the disk is full or the cable is pulled. Then the old target is gone and the new one is half there. If that must not happen, write into a **new** file beside the old one, and give it the old name only when it is complete. Chapter 27 builds that.

- **"I closed it, so it is saved" needs two corrections.** `close` can report an error that `write` did not see, for example on a network disk. And saved in the kernel is not yet on the disk.
- **"First ask whether the file is there, then make it" has a gap.** Between the question and the creation, another program can be faster. `O_CREAT | O_EXCL` does both in one step.
- **`0666` and 666 are different numbers.** Without the leading 0, C reads base 10. The result is a strange set of permissions, and no warning.
- **A tool that forgets the third value** compiles without a problem on many systems. The new file gets whatever lay in memory at that place.

**A test disk that is always full.** `/dev/full` looks like a file. Each `write` to it fails with "No space left on device". With it you can test in one second what otherwise happens at night after eleven weeks.

**Limit.** The check with the two numbers protects against your own mistake. It does not protect you if somebody exchanges files on purpose while your tool is running. Chapter 09 returns to that.

## 6. Knowledge Check

1. For each task, choose the flags: a log file to which three programs write at the same time; a temporary file that must not exist yet; a report that is made anew every night.
2. A file contains `closed\n`. A program opens it with `O_WRONLY` only and writes `open\n`. What does the file contain now, byte by byte?
3. A copying tool opens the target first, and then the source. The source has a typing error in its name. What does the user see, and what have they lost? Give the better order.

## 7. Micro-exercise

Write a program that takes a file name and a text, and writes the text into the file with `open` and `write`. Build it in three versions: with `O_TRUNC`, with `O_APPEND`, and with neither. Run each version twice on a file that contains `0123456789`, with the text `abc`. Predict the content of the file after each of the six runs. Then use `O_CREAT | O_EXCL` on the existing file and print the reason with `perror`. A good answer is a table with six predictions and six results, and the words of the error.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will name a tool and ask what it should do if its target already exists. If you repaired section 1 with "write quickly", find the moment at which the list became empty, and who did it.
