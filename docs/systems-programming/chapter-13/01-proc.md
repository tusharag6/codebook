---
sidebar_label: "01 · Proc"
mdx:
  format: md
---

# Lesson 01 — A folder that is on no disk

> **Chapter 13** · **Phase 1** · **Estimated time**: 20 min

## 1. Something is running, but what?

At 03:10, `web-04` answers slowly. Tomas logs in and wants to see which programs are running. Nobody has installed `ps` on this server yet. He tries the only thing he can do without tools, and lists the folder `/` and then the folder `/proc`:

```text
$ echo /proc/[0-9]*
/proc/1 /proc/113 /proc/114 /proc/115 /proc/119 /proc/1213 /proc/147 …
```

"Forty-three folders, and all of them have numbers instead of names," he reports. "And they all have size 0." Ines writes back: "Those are not folders. Those are the programs."

## 2. Whom can a program ask about other programs?

A process sees only its own memory. Chapter 06 explained why: it runs in user mode, and everything outside belongs to the kernel. So only the kernel knows which processes exist. It keeps a list of them, because it has to share the processor among them.

How does a tool get this list? One way would be a new system call for each question. Linux has chosen another one: the kernel shows its knowledge as **files**. Then every tool that can read a file can read the list, even `cat`.

## 3. Files that are made while you read them

The folder `/proc` is a file system without a disk. Behind it stands the kernel. When a program opens `/proc/uptime` and reads, the kernel looks at its clock, writes the answer as a text and hands it over. Nothing is stored anywhere. Read it again and you get a new text.

For each process there is a folder with its PID as the name. These files are the most useful for a start:

| File in `/proc/PID` | Content |
| --- | --- |
| `cmdline` | The words with which it was started, the `argv` of Chapter 01 |
| `stat` | One line with about 50 fields, made for programs |
| `status` | Some of the same facts, made for people |
| `cwd`, `exe` | Symbolic links to its working directory and to its program |
| `fd` | A folder with one link for each open descriptor |

`/proc/self` leads each process to its own folder.

![Two ways of a read. On the left, a program reads menu and the kernel takes 11 stored bytes from the disk. On the right, a program reads /proc/uptime and the kernel looks at its own clock and writes a new text at this moment.](../figures/13-01-two-files.svg "Both calls look the same to the program. On the right, nothing existed before the question.")

This has consequences for the code that reads such files:

- **The size is 0.** The kernel does not know the length before somebody asks, and says 0. A program that asks `fstat` for the length and then reads that many bytes gets nothing. Read until `read` gives 0.
- **Each opening gives a new state.** Two files that you read one after the other show two different moments.
- **Permissions count here too.** Everybody may read `/proc/1/cmdline`. But the links in `/proc/1/fd` belong to another user, and you get `Permission denied`.

## 4. A program that no longer has a name

Tomas started a small program, `doorlog`, with two words, and deleted its file while it was running. Its folder in `/proc` still tells everything:

```text
$ ./doorlog night "door 7" &
$ rm doorlog
$ xxd /proc/3339/cmdline
00000000: 2e2f 646f 6f72 6c6f 6700 6e69 6768 7400  ./doorlog.night.
00000010: 646f 6f72 2037 00                        door 7.
$ ls -l /proc/3339/exe
lrwxrwxrwx 1 you you 0 Dec 24 16:02 /proc/3339/exe -> /tmp/trial/doorlog (deleted)
```

Look at the bytes of `cmdline`. After each word stands a byte with the value 0, also after the last one. This is how the words lie in the memory of the process. With a space between them, nobody could say whether `door 7` was one word or two. `cat` sends the zeros to the terminal, which shows nothing for them, so the words seem to stick together. `tr '\0' ' ' < /proc/3339/cmdline` makes them readable.

And `exe` is more than a text. The path behind the arrow is gone, but `cp /proc/3339/exe back` still copies the complete program. You know why from Chapter 07: the inode lives as long as a process uses it.

## 5. Trade-offs and misconceptions

Text is a slow way to pass numbers. The kernel writes `1289` as four letters, and the tool turns them back into a number. For each process, `ps` opens several files. For 43 processes, `strace -c` counted 752 calls for reading files (**measured result**). On a server with 10,000 processes, this is work that one can feel. In return, the format can be read by any language and by a human at 3 a.m.

- **"`/proc` needs disk space" is wrong.** `du -s /proc` reports 0. A copy of `/proc` is of little use: it would hold answers from many different moments.
- **`cmdline` is not a proof.** It lies in the memory of the process, and the process may change it. Its manual page says: think of it as the command line that the process *wants you to see*. `exe` comes from the kernel and is harder to forge.
- **`cmdline` can be empty.** This is the case for a zombie, whose memory is gone, and for **kernel threads**. These are workers of the kernel itself that appear in the list and have no program file.
- **Passwords do not belong into arguments.** Normally, every user of the computer can read the `cmdline` of every process.

**Limit.** This is how Linux does it. macOS and Windows have the same information, but no such folder. A tool that reads `/proc` works on Linux only.

## 6. Knowledge Check

1. A program reads a file into memory: `fstat`, then `malloc(info.st_size + 1)`, then one `read` with this length. It works for all your texts. What does it get for `/proc/7/cmdline`, and how do you repair it?
2. `cat /proc/88/cmdline` prints `cpreportbackup`. Name two different commands that could have been started. Which command shows you the right one?
3. Tomas sees `exe -> /usr/bin/door-sync (deleted)` for a process that has run since Monday. On Tuesday he installed an update. Which version is running, and what must he do so that the new one runs?

## 7. Micro-exercise

Answer five questions about your own shell, using only `cat`, `ls`, `tr`, `readlink` and `/proc/$$`. The shell replaces `$$` by its own PID. Which program is it, with its full path? In which folder does it stand, and what changes after `cd /tmp`? Where do its descriptors 0, 1 and 2 lead? What is the PID of its parent, and what is the parent called? Then run `ls -l /proc/self/exe` and `readlink /proc/$$/exe`. A good answer has the command and the output for each question, and explains why the last two commands give different programs.

## 8. Feedback and correction

Send your five answers with `READY`. The instructor will name a question about a running program and ask in which file you would look. If you called the files "saved", say where on the disk they would be, and what would happen to them when the power fails.
