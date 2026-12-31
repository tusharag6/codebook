---
sidebar_label: "05 · Shell loop"
mdx:
  format: md
---

# Lesson 05 — The folder that did not change

> **Chapter 10** · **Phase 1** · **Estimated time**: 25 min

## 1. Success, and nothing happened

Tomas has the first version of a shell for `door-12`. `ls` works, `cat` works. `cd` is missing, so he writes a program for it. It calls `chdir`, which changes the working directory, and it checks the answer:

```text
$ pwd
/home/you
$ cd /tmp
cd: now in /tmp
$ pwd
/home/you
```

The program tells the truth. It **was** in `/tmp`.

## 2. Who needs a shell at all?

You now have all three pieces: `fork` makes a process, `execve` puts a program into it, and `waitpid` tells how it went. A shell is the loop around them. It reads a line, starts what the line asks for, waits, and reads the next line. The rest is about two questions. Does this command need a process of its own? And where is the program file?

## 3. Itself or a child?

The working directory belongs to a process. Tomas's `cd` ran as a child. It changed **its own** working directory, said so, and ended. The shell was never touched. No child can change its parent, as you saw with the guests in Lesson 02.

So there are commands that the shell must do itself, without `fork`. They are called **builtins**. A command must be a builtin if it changes the shell's own process: `cd` changes its folder, and `exit` ends it. The people who built Unix learned this by surprise. When they had added `fork`, their command for changing the folder suddenly stopped working.

For everything else the shell looks for a program file. You type `ls`, and the file is `/usr/bin/ls`. How does the shell know?

Every process has a list of texts of the form `NAME=value`. One of them is an **environment variable**, and the whole list is the environment. You met it as the third value of `execve`: a child gets a copy from its parent. `printenv` prints the list, and `getenv("HOME")` returns one value in C, or `NULL`. The returned text belongs to the environment, so you do not free it.

One of these variables is **`PATH`**, a list of folders with `:` between them:

```text
$ printenv PATH
/usr/local/bin:/usr/bin:/bin
```

The shell tries the folders from left to right and takes the first one with a program of this name. If the name contains a `/`, there is no search at all. Then the user has said exactly which file is meant. That is why you start your own programs with `./who`: the current folder is not in the list.

## 4. One line through the loop

![The way of a line through a shell. It is cut into words. The first word decides. A builtin such as cd is done in the shell itself. For a program, the shell searches PATH, makes a child with fork, the child calls execve, and the shell waits. Both ways lead back to reading the next line.](../figures/10-05-loop.svg "The left way stays in the shell. The right way needs a second process.")

Take the line `cut -f 2 'week 1.txt'`, and follow it:

1. **Cut into words.** Blanks separate, and quotes hold together: `cut`, `-f`, `2`, `week 1.txt`. Four words. The quotes themselves are gone. `cut` never learns that there were any.
2. **A builtin?** `cut` is not one.
3. **Search.** `/usr/local/bin/cut` does not exist. `/usr/bin/cut` does and may be started.
4. **`fork`**, and in the child `execve("/usr/bin/cut", …)` with the four words and the environment.
5. **`waitpid`**, and remember the code.

You see now why quotes, `*` and `$HOME` are the business of the shell. The program receives a finished array of words. Whoever starts `cut` in another way, for example from a C program with `execv`, needs no quotes, because nobody cuts anything.

**A shell also reads from files.** With `sh < commands` or a script, the input is no terminal. Then a prompt such as `$ ` would only be in the way. `isatty(0)` from `<unistd.h>` tells whether descriptor 0 is a terminal.

## 5. Trade-offs and misconceptions

The search makes commands short and moves the decision about **which** program runs into a variable. That is powerful, and it can go wrong:

- **The wrong one comes first.** If two versions of a tool are installed, the order in `PATH` decides. `type -a python3` in `bash` shows all candidates in their order.
- **Your own folder in the list is dangerous.** With `.` at the front, a file called `ls` in a downloaded folder runs as soon as you type `ls` there. An empty part, as in `/usr/bin:` or `::`, means the current folder as well, and it is easy to write by accident.
- **Another parent, another `PATH`.** A nightly job is not started from your terminal. It has a shorter list, and `command not found` appears only there. In scripts that must work, write the full path or set `PATH` in the first line.
- **A child cannot set a variable for its parent.** `export` is a builtin for the same reason as `cd`.

`echo`, `printf` and `test` are builtins in most shells, too. That is only for speed. `/usr/bin/echo` exists and works, as you know: you have built one.

**Limit.** A real shell knows a whole language: variables, loops, functions. The loop at its centre is the one in the figure. Real ones also remember where they found a program, so that they do not search each time.

## 6. Knowledge Check

1. For each of these, decide whether it must be a builtin, and why: `umask`, `sleep`, `pwd`, `kill`, and `exec`, which puts another program in the place of the shell. Two of them are not clear at first sight. Say what each choice would cost.
2. `PATH` is `/opt/new:/usr/bin`. In `/opt/new` lies a file `sort` without the `x`, and `/usr/bin/sort` is fine. What should a shell do with `sort names`, and why? What should it say if `/usr/bin/sort` did not exist?
3. A script calls `report`, and it works in the terminal of Ines and fails at night. Ines says: "The program is the same, the script is the same. So what is different?" Give the shortest command that shows the difference.

## 7. Micro-exercise

Make two folders in `~/play`, `first` and `second`. In each, make a script called `hello` that prints the name of its folder, and give both the `x`. In a new `bash`, set `PATH="$HOME/play/first:$HOME/play/second:$PATH"` and run `hello`. Predict and try what happens after each of these steps: `rm` the first script, then `hello` again; set `PATH=""`, then `ls`, then `/usr/bin/ls`, then `cd ..`, then `echo hi`. A good answer is a table with prediction and result. Two results usually surprise people. One of them comes from the shell's memory, and `hash -r` clears it.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will name a new command and ask whether it could be a separate program, and what would break. If you think that `ls` still worked after `PATH=""`, check whether your shell has `ls` as a builtin, with `type ls`.
