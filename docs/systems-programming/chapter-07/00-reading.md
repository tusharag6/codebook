---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 07 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — inodes

- **[rsnapshot HOWTO](https://rsnapshot.org/rsnapshot/docs/docbook/rest.html)** — the rsnapshot project. **What happened.** This backup tool keeps several full folders from different hours and days. Files that did not change are only stored once, with hard links. **Why it matters here.** It is section 5 of the Lesson as a working system. **Look for** what the tool does with the old name when `/etc/passwd` has changed, and say why it must not write into the old file.
- **[ext4 directory entries](https://www.kernel.org/doc/html/latest/filesystems/ext4/directory.html)** — Linux kernel documentation. **What happened.** The makers describe each byte of a folder on the disk. **Why it matters here.** You see that the table really is a table. **Look for** the two columns of the Lesson, and for the field that saves an `lstat`.

## Lesson 02 — symbolic links

- **[Atomic symlinks](https://temochka.com/blog/posts/2017/02/17/atomic-symlinks.html)** — Artem Chistyakov, 2017. **What happened.** While repairing a tool that puts new releases on servers, the author looked at `ln -sf` with a tracing tool. It is two calls, and between them there is no link. **Why it matters here.** It is the switch of `current` on `web-03`. **Look for** the call that does it in one step.
- **[Issue 3671: it deleted everything](https://github.com/valvesoftware/steam-for-linux/issues/3671)** — a user of Steam for Linux, 2015. **What happened.** Somebody moved a folder and put a symlink in its place. A start script could not find its own folder, and then ran `rm -rf` on the wrong path. **Why it matters here.** An unexpected place, a missing check and one command. **Look for** the line of the script, and for the value of the variable that makes it so dangerous.

## Lesson 03 — space

- **[Copying 432 million files, 39 TB](https://lists.gnu.org/archive/html/coreutils/2014-08/msg00012.html)** — Rasmus Borup Hansen, 2014. **What happened.** A server had to be copied, with all hard links. `cp` stopped for hours and made no system calls. **Why it matters here.** It must remember each file with several names, as your `du` does. You also meet a hash table that grows, and a buffer that nobody had emptied. **Look for** the reason why `cp` did not end after the last file.
- **[Sparse file](https://wiki.archlinux.org/title/Sparse_file)** — ArchWiki. **What happened.** A community has collected how files with holes are made, found and copied. **Why it matters here.** You can use it for the Experiment. **Look for** the way to make a hole in an existing file.

## Lesson 04 — permissions

- **[Permissions](https://wizardzines.com/comics/permissions/)** — Julia Evans. **What happened.** One page with drawings shows the bits, the letters and the numbers. **Why it matters here.** Good to print and hang up. **Look for** what `x` means for a folder there, and compare it with your words.
- **[path_resolution(7)](https://man7.org/linux/man-pages/man7/path_resolution.7.html)** — Linux manual pages. **What happened.** This page tells step by step how the kernel walks along a path and what it checks on the way. **Why it matters here.** It is the exact version of Lessons 02 and 04. **Look for** the order in which owner, group and others are asked.

## Lesson 05 — walking

- **[Fixing Unix/Linux/POSIX Filenames](https://dwheeler.com/essays/fixing-unix-linux-filenames.html)** — David A. Wheeler, since 2009. **What happened.** The author shows how many ordinary scripts break when a name contains a newline or begins with `-`. **Why it matters here.** Your tools get such names too. **Look for** one line that you have written yourself in this form.
- **[The trouble with symbolic links](https://lwn.net/Articles/899543/)** — LWN, 2022. **What happened.** A developer of the file server Samba explains how a symlink can be put in place between a check and the use. **Why it matters here.** It is the last question of the design Task. **Look for** why `O_NOFOLLOW` alone does not help.

## After the Tasks

- **[strmode.c](https://github.com/openbsd/src/blob/master/lib/libc/string/strmode.c)** — OpenBSD, since 1990. **What happened.** The ten letters have a function in the library of this system. **Why it matters here.** It is your Task 1. **Look for** how it treats the last three bits.
- **[du.c](https://github.com/openbsd/src/blob/master/usr.bin/du/du.c)** — OpenBSD, since 1989. **What happened.** The tool leaves the walk to a library, `fts`. **Why it matters here.** The rest is the same as yours. **Look for** the function `linkchk`, and compare what it remembers with your list.
