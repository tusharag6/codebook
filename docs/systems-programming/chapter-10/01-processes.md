---
sidebar_label: "01 · Processes"
mdx:
  format: md
---

# Lesson 01 — A black screen that works

> **Chapter 10** · **Phase 1** · **Estimated time**: 20 min

## 1. The new door computer

A box with a new door computer arrives, `door-12`. Tomas connects a screen and a keyboard and switches it on. The door opens for the right cards and stays shut for the wrong ones. The screen stays black. He types `ls`, and nothing happens.

He calls the supplier. "It works," they say. "It runs exactly one program, and that program opens doors. Who should answer you?"

## 2. Who has been answering you all this time?

When you typed `ls` so far, somebody read the letters, found the program, started it, and waited until it was done. This somebody was your shell, and the shell is only a program itself. Nothing in Linux is special about it. On `door-12` it is missing, so nobody reads the keyboard.

In this Chapter you build one. For that you need to know what "to start a program" means.

## 3. Program and process

A **program** is a file. You have made many: `build/cat`, `build/ls`. A file does nothing. It lies on the disk.

A **process** is a program that is running. The kernel keeps a record for each one, with everything that belongs to this one run:

- its own memory, with the stack and the heap of Chapters 03 and 04;
- its table of open descriptors, from Chapter 06;
- its working directory and its user;
- the place in the code where it is at the moment;
- a number, the **process ID**, or **PID**. No two living processes have the same one.

One program can be running many times at once. Then there is one file and there are many processes, and none of them sees the variables of another one.

**Every process was started by another process.** The one that starts is the **parent**, and the new one is its **child**. A program can ask for both numbers:

```c
#include <stdio.h>
#include <unistd.h>

int main(void)
{
    printf("I am %d, started by %d\n", getpid(), getppid());
}
```

Since each process has one parent, all of them together form a **process tree**. At its root stands the first process, with the PID 1. The kernel starts it when the computer has booted, and everything else comes from it. On your Ubuntu it is a program called `systemd`. On `door-12` it is the program that opens doors.

## 4. Your own family

The program from above is called `who`. Here it runs twice, and then the shell prints its own number, which stands in `$$`:

```text
$ ./who
I am 556, started by 542
$ ./who
I am 557, started by 542
$ echo $$
542
```

The same file, two processes, two PIDs. The parent is the shell both times.

![A tree with four boxes. Process 1, systemd, is at the top. Below it stands process 542, the shell. Below the shell stand 556 and 557, and both run the file who.](../figures/10-01-tree.svg "One file on the disk, two processes in the tree. The shell is an ordinary process in the middle.")

There are tools for looking around. `ps` lists processes, and `-o` chooses the columns. `pstree -p` draws the tree with the PIDs. The tree on your computer has a few more steps between 1 and your shell. They belong to WSL and to your terminal window.

```text
$ ps -o pid,ppid,comm
    PID    PPID COMMAND
    542     540 bash
    558     542 ps
```

`ps` shows itself, too. While it was looking, it was a process like all the others.

**What happens to a process when its file changes?** You know the first half of the answer from Chapter 07: deleting a file does not take it away from a program that has it open. A running process has its program file open in this sense. So if you replace `build/cat` with a repaired version, all processes that started before go on with the old code, for days if need be. Only a new start brings the new file. Writing into the old file is not possible meanwhile. Linux refuses it with `Text file busy`, so the new version has to come as a new file with the old name, as `mv` does it.

## 5. Trade-offs and misconceptions

Having one process per command costs something: the kernel must build and remove a record each time. You will measure it in the Experiment. In return, a crash stays small. If `ls` writes to a forbidden address, `ls` dies, and your shell does not notice more than an exit code.

- **"The program is running" is not precise enough** when something is wrong at night. Which process, started when, by whom, from which version of the file? Four times the same name can be four different stories.
- **A PID is not a name for ever.** When a process is gone, its number can be given to a new one later. A PID that you wrote down yesterday may be something else today.
- **A child does not go away with its parent.** If the shell ends, a program that it started can go on. Lesson 04 shows who takes care of it.
- **`$$` is not a process.** It is a text that the shell replaces with its own PID before it starts anything.

**Limit.** "One process does one thing at a time" holds for all your programs so far. Chapter 21 puts several threads into one process, and then the record above gets a second layer.

## 6. Knowledge Check

1. You start `bash` inside of your shell, then `./who` inside of that, and then you type `exit` and run `./who` again. Draw the tree at each of the two runs. Which number is the same in both, and which is not?
2. At 14:00 Tomas repairs a mistake in the program `report` and puts the new file in the place of the old one with `mv`. The numbers on the web page are wrong until the evening. The new file is correct. What has he forgotten, and which two facts about the process would have shown him that?
3. Two processes run the same program, and each has a global variable `count`. One adds 1 to it. What does the other one read, and which entry of the list in section 3 explains it?

## 7. Micro-exercise

Open two terminal windows. In the first one, run `sleep 300`, which does nothing for 300 seconds. In the second, find it with `ps -e -o pid,ppid,lstart,args | grep sleep`. Note its PID and its parent. Then run `pstree -p` with the parent's PID as its last word. Follow the parents upwards with `ps -o pid,ppid,args -p NUMBER` until you reach 1, and write down each step. End `sleep` with Ctrl+C and look again. A good answer is the list of steps from `sleep` up to 1, with one sentence per step about what this program is for, or an honest "I do not know yet". Explain also why `grep` found one line too many.

## 8. Feedback and correction

Send your list and answers with `READY`. The instructor will name a situation, such as "three windows, two of them run the same editor", and ask for the number of files and of processes. If you wrote that the file is running, say it again with the words program and process.
