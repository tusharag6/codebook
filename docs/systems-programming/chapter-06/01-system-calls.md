---
sidebar_label: "01 · System calls"
mdx:
  format: md
---

# Lesson 01 — A panel that only says "error"

> **Chapter 06** · **Phase 1** · **Estimated time**: 20 min

## 1. Five letters at midnight

At `door-07`, the control panel does not start. It prints `error` and ends. The supplier went out of business two years ago, and nobody has the source code. Tomas has restarted it four times. "It wants something," says Ines, "and it does not get it. We cannot ask the program. But we can ask the one who said no."

## 2. Who said no?

Your programs so far worked with memory of their own: numbers, texts, blocks from the heap. For everything outside, a program must ask somebody. It cannot open a file, write to the screen or send a message by itself.

That is on purpose. If each program could reach the disk directly, one bug could destroy the files of everybody. So the processor has two modes. In **user mode**, where your programs run, instructions for the disk or for the memory of others are forbidden. In **kernel mode** they are allowed, and only the **kernel** runs there. You know the kernel from Chapter 00: it checks the permissions of each file.

## 3. The request

A **system call** is a request from a program to the kernel. It takes four steps:

1. The program puts a number that means "open a file" and the values into fixed places in the processor.
2. A special instruction switches the processor to kernel mode and jumps to a fixed place in the kernel.
3. The kernel checks everything: does the file exist, may this user read it? Then it does the work.
4. It puts one number, the result, into a fixed place and switches back. The program goes on.

You do not write these steps yourself. The C library has a small function for each request. They stand in section 2 of the manual, so `man 2 write` shows this one:

```c
#include <unistd.h>

int main(void)
{
    write(1, "door open\n", 10);
    return 0;
}
```

`write` takes a number for the place, an address and a count of bytes. The 1 is standard output, as in Chapter 00. `printf` is something else. It stands in section 3, and it is an ordinary function that does its work in your program. At the end it calls `write` too.

![Two requests cross a line between user mode and kernel mode. On the left, write goes down, the kernel checks it and the answer 10 comes back. On the right, openat asks for setting.txt, the kernel finds no such name, and minus 1 with ENOENT comes back.](../figures/06-01-system-call.svg "Your program can only ask. The answer is always one number.")

**When the answer is no.** Nearly all system calls return -1 then, and put the reason as a number into a variable called `errno`. The number 2 is called `ENOENT`, "no such entry". `perror("menu.txt")` turns it into words. You used it in Chapter 02. Look at `errno` at once, because the next failing call overwrites it.

## 4. Listen to the requests

`strace` runs a program and prints each of its system calls with the answer. It needs no source code. Here is the panel. The option `-e trace=openat` shows only the requests to open files:

```text
$ ./panel
error
$ strace -e trace=openat ./panel
openat(AT_FDCWD, "/etc/ld.so.cache", O_RDONLY|O_CLOEXEC) = 3
openat(AT_FDCWD, "/usr/lib/x86_64-linux-gnu/libc.so.6", O_RDONLY|O_CLOEXEC) = 3
openat(AT_FDCWD, "setting.txt", O_RDONLY) = -1 ENOENT (No such file or directory)
error
+++ exited with 1 +++
```

Read a line from left to right: the name of the call, its values in brackets, and after `=` the answer. `openat` is the newer form of `open`, and `AT_FDCWD` means "start in the working directory".

The first two lines belong to the start of every program: it loads the C library. The third is the answer to the riddle. The panel looks for `setting.txt`. In the folder lies `settings.txt`. Two minutes later the doors work.

**How many requests does a program make?** Our small program with one `write` made 31 of them. All but one prepared the start. `strace -c` counts them for you.

## 5. Trade-offs and misconceptions

The border protects everybody, and crossing it costs time. A **measured result**: reading a file of 9,288,896 bytes with one `read` per byte took 5.5 seconds, so about 0.6 millionths of a second per call. A call of your own function is more than a hundred times cheaper. Lesson 04 is about that.

- **"The kernel is a program in the background" is misleading.** For a system call no other program is started. Your own program steps over the border, runs the kernel's code and comes back.
- **"`strace` shows what a program does" is half true.** You see its requests only. A calculation in memory, however long, makes none. If `strace` is silent and the program is busy, it is calculating.
- **A `-1` is not always a bug.** Programs often try several places for a file. Look for the last failure **before** the message.
- **`strace` slows a program down a lot,** often to a hundredth of its speed if it makes many calls. On a busy server, use it briefly.

**Limit.** `strace` shows what was asked, not why. That the file should have had another name was a guess, and Ines could test it by renaming a copy.

## 6. Knowledge Check

1. Which of these need a system call: adding two numbers, `strlen`, asking how long a file is, `printf("hi\n")` on the terminal, writing into an array? Give a reason for each, and mark one of which you are not sure.
2. A tool prints `cannot save`. In the output of `strace` you see `openat(AT_FDCWD, "/var/log/door.log", O_WRONLY|O_CREAT, 0644) = -1 EACCES (Permission denied)`. Say in one sentence what happened, and name two commands from Chapter 00 with which you go on.
3. A program has been running for ten minutes. `strace` prints nothing at all. Tomas says: "It hangs, the kernel does not answer." Which other explanation fits, and how can you tell them apart?

## 7. Micro-exercise

Run `strace` on three programs: `true`, `echo hi` and `cat` with a small file. For each one, count the calls and copy the line that does the real work. In `cat` it is not called `write`. Predict first which program makes the most calls. Then give `cat` a name that does not exist and find the line in which the kernel says no. A good answer shows the three counts, the three lines with an explanation of each value, and one line that surprised you. The output goes to standard error, so `2>&1 | less` helps.

## 8. Feedback and correction

Send your lines and answers with `READY`. The instructor will send one line of `strace` from another program and ask what was wanted and what was answered. If you named `strlen` in question 1, ask where the text lies and whether anybody has to be asked for it.
