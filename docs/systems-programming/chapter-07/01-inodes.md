---
sidebar_label: "01 · Inodes"
mdx:
  format: md
---

# Lesson 01 — A name is not a file

> **Chapter 07** · **Phase 1** · **Estimated time**: 20 min

## 1. The backup that changed too

Tomas wants to change the prices for the canteen, and he is careful this time. First he makes a second copy of the file, in case something goes wrong. He finds a command that is much faster than `cp`:

```text
$ ln menu today
$ echo cake >> today
$ cat menu
soup
bread
cake
```

He added a line to `today`, and it is in `menu` as well. Ines looks at it for a second and says: "You have no copy. You have one file with two names."

## 2. Why names and files are separate things

Until now you could think that a file is a thing with a name on it, like a box with a label. This picture cannot explain what happened, and it cannot explain some other things: why you can rename a file of 6 GB in no time, and why a program can go on reading a file that somebody has deleted.

The real picture has two parts. The **file** is a record in the file system, and its contents. The **name** is a line in a folder that points to this record.

## 3. The inode

The record is called an **inode**. It holds everything about the file except its name:

- the type: a normal file, a folder or something else;
- the owner, the group and the permissions;
- the length in bytes, and where on the disk these bytes are;
- three times: the last change of the content, the last reading, and the last change of the inode itself;
- the number of names that point to it, the **link count**.

Each inode has a number, unique on its file system. You have used it already: `st_ino` in your `cp`. The program `stat` shows the record, and so does the call with the same name:

```c
struct stat info;
if (stat(argv[1], &info) == -1) { perror("stat"); return 1; }
printf("%lu %lu %ld\n", info.st_ino, info.st_nlink, info.st_size);
```

**A folder is a file too.** Its content is a table with two columns: a name and an inode number. That is all. The path `photos/mon` means: take the current folder, find `photos` in its table, go to that inode, find `mon` in *its* table, and go to that inode.

With this picture, commands that you know become small changes of a table:

| Command | What it does with the table |
| --- | --- |
| `ln a b` | A new line `b` with the inode number of `a`. The link count grows by 1. |
| `mv a b` | The line gets a new name, or moves to another table. The content stays where it is. |
| `rm a` | The line is deleted, and the link count shrinks by 1. |

A second name that was made with `ln` is a **hard link**. It is as good as the first. Nobody can say which one was there earlier.

When is the content really deleted? When the link count is 0 **and** no program has the file open. Lesson 03 is about the second half of this sentence.

## 4. Watch the numbers

`ls -li` puts the inode number in front of each line. The number after the permissions is the link count. You saw it in Chapter 00, and there it had no explanation:

```text
$ ls -li
56267 -rw-r--r-- 2 you you 11 Dec 24 15:07 menu
56267 -rw-r--r-- 2 you you 11 Dec 24 15:07 today
$ echo cake >> today
$ rm menu
$ ls -li
56267 -rw-r--r-- 1 you you 16 Dec 24 15:07 today
```

One inode, first with two names, then with one. The content was never in danger.

![A folder table with the names menu and today. Both lines carry the number 56267 and both arrows lead to one inode with link count 2, length 11 and the content.](../figures/07-01-inode.svg "Two lines in the table, one file. The name stands only in the table.")

Folders have more than one name as well. This is the same folder three times:

```text
$ ls -ldi d d/. d/a/..
56270 drwxr-xr-x 4 you you 4096 Dec 24 15:07 d
56270 drwxr-xr-x 4 you you 4096 Dec 24 15:07 d/.
56270 drwxr-xr-x 4 you you 4096 Dec 24 15:07 d/a/..
```

In each folder, `.` is a name for the folder itself, and `..` a name for the one above. The kernel makes them. You cannot make such names yourself: `ln d d2` answers `hard link not allowed for directory`. Otherwise folders could contain each other in a circle, and every program that walks through them would walk for ever.

## 5. Trade-offs and misconceptions

- **A hard link is not a backup.** It protects against deleting one name. It does not protect against changes, because there is only one content.
- **Hard links stay inside one file system.** The number in the table has no meaning on another disk. `ln today /dev/shm/x` answers `Invalid cross-device link`. For the same reason, `mv` to another disk is slow: it has to copy the bytes and delete the old name.
- **"Change" in the output of `stat` is not the day of birth.** It is the last change of the inode, for example a new permission or a new name. Many people read it wrongly in an investigation.
- **An inode number is not a name for ever.** When a file is really gone, its number can be given to a new one.

Hard links are useful when many versions share most of their files. Some backup tools make a complete folder for each day, and each file that did not change is only one more name for yesterday's inode. Thirty full folders then cost little more than one. The price: a program that changes such a file in place changes all thirty days.

**Limit.** This is the picture of the usual Linux file systems, such as `ext4`. Others keep their records differently and invent inode numbers so that programs still work. Your Windows disk under `/mnt/c` does that. Then link counts and permissions may be less exact.

## 6. Knowledge Check

1. Tomas opens `today` in his editor, changes a word and saves. Afterwards `today` has the new text, and `menu` still has the old one, although both were one inode before. What must the editor have done instead of writing into the file? How can you prove it?
2. A folder contains three normal files and two folders, and nothing else. What is the link count of the folder itself, and which names does it consist of?
3. `mv film /mnt/usb/` needs four minutes, and `mv film old/` is done at once. Explain both with the table and the inode.

## 7. Micro-exercise

Write the program from section 3 with a `main`, and call it `ino`. Make a file and test it. Then predict all three numbers before each of these steps, and check afterwards: `ln file second`; `printf more >> second`; `mv second third`; `cp file fourth`; `rm file`. Which of the five steps made a new inode? A good answer is a table with the predicted and the real numbers for the names that exist after each step.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will name an everyday command and ask which table changes and which inode. If you wrote that `rm` deletes a file, look at step five again: which command could still print the content afterwards?
