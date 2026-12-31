---
sidebar_label: "03 · Space"
mdx:
  format: md
---

# Lesson 03 — Deleted, and still there

> **Chapter 07** · **Phase 1** · **Estimated time**: 20 min

## 1. The disk stays full

The disk of `web-03` is nearly full. Tomas finds the largest file, a log of 168,888,897 bytes, and deletes it. He is asked how much room there is now:

```text
$ df --output=used -k .
   Used
4143968
$ rm log
$ df --output=used -k .
   Used
4143968
```

Not one kilobyte. `ls` no longer shows the file, and `du` no longer counts it. Nevertheless the space is taken, and nobody can say by what.

## 2. Two questions that sound the same

"How large is this file?" and "how much room does it take?" are different questions. And "which files can I see?" is different from "which files exist?". The tools answer different ones:

- `ls -l` shows the **length**: how many bytes you can read.
- `du` walks through the **names** and adds up the room of each file it finds.
- `df` does not look at any names. It asks the file system how many blocks are taken.

If the answers do not fit together, one of the three following facts is the reason. You can find it by thinking, without guessing.

## 3. Three reasons for a difference

**Files take whole blocks.** The file system gives out room in blocks, usually of 4,096 bytes. A file with one byte takes one block:

```text
$ printf x > one
$ ls -ls one
4 -rw-r--r-- 1 you you 1 Dec 24 15:07 one
```

The first number comes from `-s`: 4 KB for 1 byte. In `struct stat` you find both: `st_size` is the length in bytes, and `st_blocks` is the room. **`st_blocks` counts in units of 512 bytes**, whatever the size of a real block is. For `one` it is 8. That comes from old disks, and nobody can change it any more.

**Files can have holes.** If a program jumps far beyond the end and writes there, or if it only sets the length, nobody writes the part in between. The file system then only remembers that there is nothing:

```text
$ truncate -s 1G hole
$ ls -lhs hole
0 -rw-r--r-- 1 you you 1.0G Dec 24 15:07 hole
```

Length: a gigabyte. Room: nothing. If you read it, you get zeros. Such a file is called **sparse**. Disks of virtual computers and databases often look like that.

**Names can be gone while the file is still open.** Lesson 01 said: the content goes when the link count is 0 **and** no program has the file open. `rm` only did the first half. The program that writes the log still has its descriptor. It writes on, into a file without a name, and the disk goes on filling.

![On the left the folder no longer has a line for the log. A program still holds descriptor 6, which leads to the inode with link count 0. Its blocks on the disk are taken.](../figures/07-03-deleted.svg "Two things can hold a file. Tomas has removed only one of them.")

That is not a mistake in Linux. A program can go on working while somebody replaces its files, and an update can replace a program that is running.

## 4. Find the hidden file

Chapter 06 mentioned the folder `/proc`. For each running program there is a folder with its number, and in it `fd` shows the table of descriptors. Here it is for `tail -f log`, which had the number 523:

```text
$ ls -l /proc/523/fd
…
6 -> /home/you/play/log (deleted)
```

`(deleted)` is written by the kernel. To search through all programs at once, use `lsof`, "list open files", with the option for files with fewer than one name. Without `sudo` you see only your own programs:

```text
$ lsof +L1
COMMAND PID USER   FD   TYPE DEVICE  SIZE/OFF NLINK  NODE NAME
tail    523  you    6r   REG   8,48 168888897     0 56298 /home/you/play/log (deleted)
```

The column `NLINK` is the link count. After this program was stopped, `df` said 3979036. The difference is 164,932 KB, and that is the log.

## 5. Trade-offs and misconceptions

- **What should Tomas do instead?** If the program may be restarted, restart it, or tell it to open its log again. Many server programs do that on a signal, and Chapter 12 explains signals. If neither is possible, cut the open file to 0 bytes instead of deleting it: `truncate -s 0 log`. The content is lost, but the room is free at once. That only works well if the program writes with `O_APPEND`.
- **"`du` says 0, so the file is worthless."** Tell this to the owner of a virtual disk. A length of 1 GB with few blocks can be completely normal.
- **Copying can fill holes.** A simple copying loop reads zeros and writes zeros. The copy then really takes 1 GB. Your `cp` from Chapter 06 does that, and the real one looks for holes first.
- **A disk can be full with room to spare.** On `ext4`, the number of inodes is fixed when the file system is made. Millions of tiny files can use them up. The error is the same, "No space left on device". `df -i` shows the inodes.

**Which tool first?** `df` answers the question "is there a problem, and on which disk?" in no time. `du` answers "which folder?", and it has to look at each file. On a disk with a hundred million files that takes hours. So ask in this order, and start `du` where you suspect something.

**Limit.** Some file systems press files together or store equal blocks only once. There even `st_blocks` is only part of the truth, and the sum over all files can be larger than the disk. `ext4`, which you are using, does neither of these by itself.

## 6. Knowledge Check

1. `ls -l` says 588,895 bytes for a file without holes. How many blocks of 4,096 bytes does it take, what is `st_blocks`, and what does `du -k` say?
2. On a server, `df` reports 90 GB used and `du` on the whole disk reports 60 GB. Name the most likely reason and the command that shows it. Then say why your explanation would be wrong if `du` was started without `sudo`.
3. A program makes a temporary file, opens it and deletes it at once, and only then works with it. Why is that clever? What happens to the file if the program crashes?

## 7. Micro-exercise

Repeat the accident in your home folder. Make a file with `seq 1 20000000 > log`, and in a second terminal start `tail -f log`. Note `df --output=used -k .`, delete the file, and note it again. Find it with `ls -l /proc/NUMBER/fd`; `pidof tail` gives you the number. **Before you stop `tail`, save the content**: the entry in `/proc` can be read with `cat` like a file. Then stop `tail` and look at `df`. A good answer has the four numbers of `df`, the line from `/proc`, and the command with which you saved the file.

## 8. Feedback and correction

Send your numbers and answers with `READY`. The instructor will give you three outputs of `ls -ls`, `du` and `df` that do not fit together, and you say which of the three reasons it is. If you calculated with 4,096 for `st_blocks`, read the sentence in bold in section 3 again.
