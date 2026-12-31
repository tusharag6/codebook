---
sidebar_label: "03 · Exec"
mdx:
  format: md
---

# Lesson 03 — The line that never runs

> **Chapter 10** · **Phase 1** · **Estimated time**: 20 min

## 1. "date finished"

Tomas has found the other half, the call that starts a program. He tries it alone first:

```c
char *words[] = {"date", "+%H:%M", NULL};
printf("before, I am %d\n", getpid());
fflush(stdout);
execve("/usr/bin/date", words, environ);
printf("date finished\n");
```

```text
before, I am 589
16:01
```

The time is right. The last line is missing, with no error and no crash. He puts a second `printf` behind it. That one is missing as well.

## 2. Two calls instead of one

After `fork` you have two processes with the same program. That alone is of little use to a shell: it wants `ls` to run, and not a second shell. So the child must become another program.

It is a strange idea at first that a process can change its program. But look at the list in Lesson 01. A process has a PID, descriptors, a working directory and memory. The program is only what lies in the memory. It can be exchanged.

## 3. The same process, another program

**`execve`** throws away the whole memory of the calling process and fills it with another program, which then begins at its `main`. The PID does not change, and no new process appears. The call takes three things:

```c
execve(path, words, environ);
```

1. **The path** of the program file.
2. **The words.** This array becomes `argv` of the new program. It ends with `NULL`, and the first item is the name of the program, by convention.
3. **The environment**, a list of settings. `environ` passes your own on unchanged. Lesson 05 says what is in it. For `environ`, write `#define _GNU_SOURCE` above the first `#include`.

`execv(path, words)` is the same with the third value filled in for you. People speak of "exec" when they mean any call of this family.

**If it works, it does not return.** There is nobody left to return to: the code that made the call has been overwritten. That is why Tomas never saw his last line. If `execve` does return, it has failed, and the reason is in `errno`. So the line behind it needs no `if`:

```c
execv("/usr/bin/dote", words);
perror("dote");      /* only reached after a failure */
_exit(127);
```

| Stays | Is lost |
| --- | --- |
| PID and parent | all variables, stack and heap |
| open descriptors, with their positions | everything in buffers that was not flushed |
| working directory, umask, user | the rest of the old program |

The left column is the reason why Linux has two calls. **Between `fork` and `execve`, the child still runs your code.** There you can prepare everything that the new program shall find: open another file as descriptor 1, or change the folder. The new program does not notice. Chapter 11 makes `>` and `|` in this gap.

## 4. Before and after

![One process, number 589, before and after execve. Before, the memory holds Tomas's program with the line date finished. After, it holds the program date. The PID and the descriptors 0, 1 and 2 are the same on both sides.](../figures/10-03-exec.svg "Only the memory was exchanged. The missing line was in the orange part.")

You can watch a shell do both. `strace -f` follows the children as well. This is `bash` with the command `ls /nosuch`, shortened to the lines that matter:

```text
clone(…)                                  = 642
[pid 642] execve("/usr/bin/ls", ["ls", "/nosuch"], … /* 22 vars */) = 0
[pid 642] exit_group(2)                   = ?
wait4(-1, [{WIFEXITED(s) && WEXITSTATUS(s) == 2}], 0, NULL) = 642
```

`clone` is the kernel's name for what the C library calls `fork`. The process 642 begins its life as a copy of `bash`. One line later it is `ls`.

**When the program cannot be started**, there are two groups of reasons, and shells report them with two exit codes. 127 means that no such program was found. 126 means that something was found and could not be started, because the `x` is missing, or because the kernel does not know this kind of file. These numbers come from the shell, or from its copy in the child. The program that you wanted never ran, so it cannot have an opinion.

## 5. Trade-offs and misconceptions

- **`_exit` instead of `exit` or `return` after a failure.** The child is still a copy of your program, with a copy of all full buffers. `exit` would flush them, and texts would appear twice. `_exit` ends the process without that.
- **Forgetting the `_exit` is worse.** Then the child goes on with your code, and one more copy of your program is running than you wanted. It does everything that comes next in it.
- **The first word may lie.** `argv[0]` is only a text. You can start `/usr/bin/sleep` with the first word `backup`, and `ps` can show you `backup`. If you must know what is running, look at the program file, not at the name.
- **Open descriptors stay open.** That is wanted for 0, 1 and 2. A file with passwords that you forgot to close is open in the new program, too.

**Why does the kernel accept a script?** It reads the first two bytes of the file. If they are `#!`, it starts the program that is named there and gives it the path of the script as a word. This is the shebang of Chapter 00. A text file without this line is refused with `Exec format error`.

**Limit.** Between `execve` and the first line of the new `main`, more happens than this Lesson shows: libraries have to be found and loaded. That happens in the new program and is a part of Chapter 17.

## 6. Knowledge Check

1. A program prints its PID, calls `execv` for a program that also prints its PID, and fails to start it, because the path is wrong. How many PIDs appear, and which ones? And if the path is right?
2. A process has opened a log file as descriptor 3 and has written 200 bytes to it with `write`. 50 more bytes for the file are still in a buffer of the C library. Then it calls `execv` successfully. What is in the file, and what can the new program do with descriptor 3?
3. After a wrong command, a homemade shell seems to need `exit` twice. After three wrong commands it needs four. Explain this with processes.

## 7. Micro-exercise

Write a program `disguise` that starts `/usr/bin/sleep` with the words `backup` and `60`. Run it, and look at it in a second window with `ps -e -o pid,comm,args | grep 60`. Compare the two columns. Then write a file `odd` that contains only the text `echo hello`, give it the `x`, and start it once with `execv` from your program and once from your shell. A good answer has the line from `ps` with one sentence about which column you would trust, both results for `odd`, and an explanation of why the shell could do what `execv` refused. Chapter 00 has a hint in its Lesson about permissions.

## 8. Feedback and correction

Send your output and answers with `READY`. The instructor will show a `strace -f` output with two processes and ask where the shell ends and the tool begins. If you wrote that `execve` starts a new process, count the PIDs in section 1 again.
