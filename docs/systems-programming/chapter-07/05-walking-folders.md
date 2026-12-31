---
sidebar_label: "05 · Walking folders"
mdx:
  format: md
---

# Lesson 05 — Walk through a folder

> **Chapter 07** · **Phase 1** · **Estimated time**: 20 min

## 1. It says the file does not exist

Tomas writes a small tool that prints each file in `photos` with its length. The list of names is correct, and nothing else is:

```text
$ ls photos
mon
$ ./sizes
mon: No such file or directory
. 4096
.. 4096
```

The tool has just read the name `mon` from this folder. How can it be missing? And who asked for `.` and `..`?

## 2. Why every tool needs this loop

`ls`, `du`, `rm -r`, `cp -r`, `grep -r`, `git`, your editor's search, each backup: all of them walk through folders. The kernel offers no call "give me all files below here". It gives you the lines of **one** table, and the walk is your job. There are four places where nearly everybody stumbles once.

## 3. Reading the table

A folder is read with three functions from `<dirent.h>`:

```c
DIR *folder = opendir(path);
if (folder == NULL) { perror(path); return 1; }
struct dirent *entry;
while ((entry = readdir(folder)) != NULL)
    printf("%s\n", entry->d_name);
closedir(folder);
```

`opendir` opens the folder, `readdir` gives you one line of the table at each call, and `NULL` at the end. `closedir` gives back the descriptor. In `strace` you see the call behind it, `getdents64`. It gets many lines at once, and the library hands them to you one by one. That is the buffer from Chapter 06 again.

**Stumbling block 1: a name is not a path.** `d_name` is only what stands in the table. If you give `mon` to `stat`, the kernel looks for it in the **current** folder. You must put the path together: the folder, a `/`, and the name.

```c
char full[PATH_MAX];
int size = snprintf(full, sizeof full, "%s/%s", path, entry->d_name);
```

`snprintf` never writes more than `sizeof full` bytes. It returns the length that it would have liked to write. So if `size` is not smaller than `sizeof full`, the path did not fit, and you must not use it.

**Stumbling block 2: `.` and `..` are in the table.** `readdir` delivers them like all others. If your tool goes into each folder it finds, it goes into `.` for ever. Leave out exactly these two, with `strcmp`. Other names that begin with a dot are normal files, which `ls` only hides because of an old habit.

**Stumbling block 3: the order is nobody's order.** It depends on the file system and on what was there before:

```text
$ ls -f
.
..
.hidden
soup
10
bread
9
Apple
```

If you want an order, collect the names and sort them. For that you must keep them: `d_name` belongs to the library, and the next `readdir` or `closedir` may overwrite it. Chapter 03 taught you what to do then.

**Stumbling block 4: `NULL` has two meanings.** It says "end" and also "error". They differ only in `errno`. Set `errno = 0` before the call. If it is no longer 0 when `NULL` comes, reading has failed, and your list is not complete.

## 4. Down into the tree

For each entry, `lstat` tells you whether it is a folder. If it is, the same work is to be done there, with a longer path. That is recursion, and you know it from trees in DSA:

![A tree. The folder top contains a and z. The folder a contains deep and y, and deep contains x. Numbers show in which order the folders are finished: deep first, then a, then top.](../figures/07-05-walk.svg "The numbers show when a folder is finished. A folder is finished after everything below it.")

The picture shows a decision: **when** does the tool do its work on a folder, before the things below it or after them? `ls -R` does it before: first the list of this folder, then those below. `du` can only do it after, because the sum of a folder contains the sums from below. `rm -r` must do it after too, because the kernel only removes empty folders.

**What does a walk hold in its hands?** While you are deep in a tree, all folders on the way are still open. Each one costs a descriptor, and many servers allow 1,024. So close each folder as soon as you have finished with it. If you forget it, the tool works in every small test and fails after the first thousand folders.

## 5. Trade-offs and misconceptions

**The tree changes while you walk.** Between `readdir` and `lstat`, somebody can delete the file. Then `lstat` fails with "No such file or directory", and nothing is wrong. A good tool prints a message about this one name, goes on, and returns 1 at the end. It does not stop, and it does not keep quiet.

- **"One bad folder, so the tool should stop."** A backup that stops at the first closed folder saves nothing. A backup that keeps quiet about it is worse. So: message, go on, exit code.
- **"I sort with `strcmp`, so it is alphabetical."** It is the order of the bytes. `10` comes before `9`, and `Zebra` before `apple`. Real `ls` uses the rules of your language, unless `LC_ALL=C` is set.
- **"Names are normal text."** A name may contain every byte except `/` and 0, also spaces and `\n`. A program that puts names into a list, one per line, can be confused by that. For this reason `find` has `-print0` and `xargs` has `-0`.
- **"`d_type` tells me the type for free."** `struct dirent` often has this field, and it saves the `lstat`. But on some file systems it says "unknown", and then you need `lstat` anyway.

**Limit.** Putting paths together as text is simple, and good enough for this Chapter. It fails for trees that are deeper than `PATH_MAX`, 4,096 bytes. And somebody can exchange a folder for a symlink during your walk. Careful tools therefore work with open folders and calls such as `openat`, and Chapter 09 comes back to that.

## 6. Knowledge Check

1. Explain each of the three lines that the tool in section 1 printed. Which lengths did it show for `.` and `..`, those of which folders?
2. Somebody leaves out all names that begin with `.` in their own `du`. In which folder of a programmer would the sum be wrong by the largest amount?
3. On a server that allows 1,024 descriptors, a walk goes through a folder with 5,000 subfolders and stops with "Too many open files", although the tree is only two levels deep. What was forgotten? Why does a tree with 50 levels work with a correct program?

## 7. Micro-exercise

Write a program `count` that walks through a tree and prints two numbers: how many folders, the first one included, and how many other entries. It does not follow symlinks. Check it with `find PATH -type d | wc -l` and `find PATH ! -type d | wc -l`, on a small folder of your own and on `/usr/share`. Then put a symlink to `..` into your folder and run it again. A good answer has your program, both comparisons, and the four stumbling blocks with the line in which you dealt with each.

## 8. Feedback and correction

Send your program and answers with `READY`. The instructor will delete one line of your program in their head and ask what the user will see. If your numbers differ from those of `find`, begin with a folder that has three entries, and print each path before you count it.
