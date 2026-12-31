---
sidebar_label: "04 · Mode bits"
mdx:
  format: md
---

# Lesson 04 — Nine bits and a letter

> **Chapter 07** · **Phase 1** · **Estimated time**: 20 min

## 1. Read-only, and deleted anyway

The list of emergency numbers must never be lost. So Tomas takes away the permission to write, even his own, and tests it:

```text
$ chmod 444 numbers
$ echo x >> numbers
bash: numbers: Permission denied
$ rm -f numbers
$ ls numbers
ls: cannot access 'numbers': No such file or directory
```

He was not allowed to add one letter, but he was allowed to delete the whole file. Is that a mistake in Linux?

## 2. Who is asked, and about what

With Lesson 01 you can answer it yourself. Writing changes the **inode's content**, so the kernel looks at the permissions of the file. Deleting changes the **table of the folder**, so it looks at the permissions of the folder. Permissions always belong to the thing that is changed.

To build `ls -l`, you must read these permissions from the inode. They are nine bits in one number.

## 3. What is in `st_mode`

`info.st_mode` is a number that holds two things: the type of the file and its permissions. You know the tools for this from Chapter 02, `&` and base 8.

The last nine bits are the permissions. In base 8, each digit is exactly one group of three bits: owner, group, others. In each group, 4 stands for read, 2 for write and 1 for execute:

```text
0640  =  110 100 000
         rw- r-- ---
```

To ask one question, take one bit. `mode & 0400` is not 0 if the owner may read. `mode & 0001` asks whether others may execute.

The type is in the bits above. Do not take them apart yourself. `<sys/stat.h>` has a question for each type:

| Question | Letter in `ls -l` | Type |
| --- | --- | --- |
| `S_ISREG(mode)` | `-` | normal file |
| `S_ISDIR(mode)` | `d` | folder |
| `S_ISLNK(mode)` | `l` | symbolic link, only from `lstat` |
| `S_ISCHR(mode)` | `c` | device that works byte by byte, such as `/dev/null` |
| `S_ISBLK(mode)` | `b` | device with blocks, such as a disk |
| `S_ISFIFO(mode)` | `p` | pipe with a name |
| `S_ISSOCK(mode)` | `s` | socket, from Module 4 |

![The 16 bits of the mode of a normal file with 0640. Four bits for the type, three special bits, and three groups of three bits for owner, group and others, with the letters below.](../figures/07-04-mode.svg "One number, read from left to right. Three bits make one digit in base 8.")

Between type and permissions there are three special bits. One of them you can see on `/tmp`: `drwxrwxrwt`. The `t` means that everybody may put files into this folder, but only the owner of a file, or of the folder, may delete it. The optional Task is about all three.

**How the kernel decides.** It asks one question after the other and stops at the first yes:

1. Is the program running as `root`? Then nearly everything is allowed.
2. Does the file belong to you? Then **only** the owner's group of bits counts.
3. Are you in the file's group? Then only the second group counts.
4. Otherwise the third one counts.

"Only" is important. Here the owner has no permission, and everybody else has:

```text
$ ls -l f
----r--r-- 1 you you 3 Dec 24 15:10 f
$ cat f
cat: f: Permission denied
```

## 4. Folders read the letters differently

A folder is a table of names. So its three letters mean:

| Letter | For a folder |
| --- | --- |
| `r` | You may read the names. |
| `w` | You may add, rename and delete lines, if you also have `x`. |
| `x` | You may go through: use a name to reach the inode behind it. |

Here a folder has first only `rw-` and then only `-wx`:

```text
$ chmod 600 z
$ ls z
f
$ cat z/f
cat: z/f: Permission denied
$ chmod 300 z
$ ls z
ls: cannot open directory 'z': Permission denied
$ cat z/f
hi
```

With `r` you see the name and cannot reach the file. With `x` you reach the file if you know its name. For a long path you need `x` in **every** folder on the way. When Ines hears "Permission denied" and the file looks right, she checks the folders above it.

## 5. The other columns

**Names instead of numbers.** The inode knows its owner only as a number, `st_uid`. The names are in the file `/etc/passwd`. `getpwuid(info.st_uid)` from `<pwd.h>` looks there and returns a pointer to a struct with the name in `pw_name`. For groups there is `getgrgid` from `<grp.h>` with `gr_name`. Both return `NULL` if the number has no name, for example for files from another computer. And both use **one** struct again and again: the next call overwrites the last answer. If you need it longer, copy the text with `strdup`.

**The time.** `st_mtime` counts seconds since the start of 1970 in UTC, the time from which all time zones are counted. `localtime(&info.st_mtime)` divides this into year, month, day, hour and minute in your time zone, and `strftime` from `<time.h>` writes them as text in the form you want.

- **"`x` is only for programs."** For folders it is the most important bit.
- **`chmod 777` is not a repair.** It hides the question "who needs what?", and every account on the computer may change the file. Find the person and the bit.
- **`access` before `open` is no protection.** Between the two calls the file can be exchanged. Open it, and look at the error.
- **Read-only protects against accidents, not against the owner.** The owner can always give the permission back.

**Limit.** Linux knows further rules that `ls` hardly shows: lists of extra permissions, limits for services, and containers with their own numbers. If all nine bits say yes and the kernel says no, look there.

## 6. Knowledge Check

1. Write as nine letters and say in one sentence what it is for: `0755`, `0600`, `0711` on a folder.
2. Protect the file from section 1 so that Tomas cannot delete it by accident, but everybody can still read it. Which permissions of what do you change? What can he then no longer do in this place?
3. A report belongs to the account `web` and the group `office`, with `-rw-r-----`. Ines is not in the group and gets "Permission denied". Tomas suggests `chmod 777`. Give a better solution and say which question of the kernel it changes.

## 7. Micro-exercise

Write a program `may` that takes a path and prints three lines: the type as a word, the permissions as three digits in base 8, and the name of the owner. Compare it with `stat -c '%F %a %U'` for a normal file, a folder, `/dev/null`, `/tmp` and a symlink. For one of the five your digits differ from those of `stat` if you print only the last nine bits. Which one, and what is missing? A good answer is the program, the five results and this explanation.

## 8. Feedback and correction

Send your program and answers with `READY`. The instructor will describe a "Permission denied" and ask which bit of which file or folder you check first. If you added up the bits of owner and others, read section 3 again: the kernel stops at the first yes.
