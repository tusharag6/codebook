---
sidebar_label: "02 · Fork"
mdx:
  format: md
---

# Lesson 02 — The count that stayed at zero

> **Chapter 10** · **Phase 1** · **Estimated time**: 20 min

## 1. 112 guests, and none of them counted

On the open day, `door-12` shall count the visitors. Checking a card takes a while, so Tomas wants the program to do it on the side. He has read that `fork()` gives you a second process, and he writes the check into it. The second process also adds 1 to `guests`.

In the evening 112 people have walked in. The display says: `guests: 0`.

## 2. One process is not enough

A process does one thing at a time. A shell that ran `ls` in itself would have to become `ls`, and then nobody would be left to read the next command. So whoever wants to start something needs another process for it. In Linux there is one basic way to get one.

You might expect a call like `start("/usr/bin/ls")`. Linux has cut this into two halves: one call that makes a new process, and one that puts a program into it. This Lesson is about the first half, and Lesson 03 about the second.

## 3. The call that returns twice

**`fork`**, from `<unistd.h>`, makes a copy of the process that calls it. The copy is the child. It has its own PID, and otherwise nearly everything is the same:

- the same program, at the same line;
- all variables, the stack and the heap, with the same values, as copies;
- its own table of descriptors, with the same entries. These lead to the same notes in the kernel, so both share the position in each open file, as in Chapter 06.

After `fork` there are two processes, and both come back from the same call. They need to find out who they are. The return value tells them:

| `fork()` returns | Who reads this? |
| --- | --- |
| 0 | the child |
| a number above 0 | the parent. It is the PID of the child. |
| -1 | the caller. There is no child, and `errno` holds the reason. |

So nearly every use has this shape:

```c
pid_t pid = fork();
if (pid == -1) { perror("fork"); return 1; }
if (pid == 0) {
    /* only the child comes here */
} else {
    /* only the parent comes here */
}
```

From now on the two run independently. Nobody promises you an order. Sometimes the parent is faster, sometimes the child.

## 4. Two processes, two variables

```c
int guests = 7;
pid_t pid = fork();
if (pid == 0) {
    guests = guests + 1;
    printf("child:  fork gave %d, guests %d\n", pid, guests);
    return 0;
}
wait(NULL);
printf("parent: fork gave %d, guests %d\n", pid, guests);
```

`wait`, from `<sys/wait.h>`, lets the parent pause until the child has ended. Lesson 04 explains it. The output:

```text
child:  fork gave 0, guests 8
parent: fork gave 568, guests 7
```

The child has added 1 to **its** `guests`. The variable of the parent is another one, in other memory. When the child ended, its 8 was gone.

![Before fork there is one process with guests 7. After fork there are two. The parent has pid 568 and guests 7. The child has pid 0 and guests 8, after adding 1.](../figures/10-02-fork.svg "One line of code, two processes, two separate variables with the same name.")

That is what happened to Tomas's 112 guests. Each child counted to 1 and disappeared.

**Copied is really everything**, also what you cannot see. This program prints one text before and one after the `fork`:

```c
printf("checking door-07 ");
fork();
printf("done\n");
```

With its output in a file, it writes this:

```text
checking door-07 done
checking door-07 done
```

The first `printf` ran once, and its text appears twice. You have the explanation from Chapter 06: the text was still in the buffer. The buffer is memory, so it was copied, and later each process flushed its own. The repair is `fflush(stdout)` before the `fork`.

## 5. Trade-offs and misconceptions

Copying everything sounds expensive. In fact the kernel delays the copying and does only as much of it as is needed. Chapter 15 shows how. The result for you is the same as with a full copy.

- **"The child starts at the beginning of `main`" is wrong.** It continues after the `fork`, like its parent. Whatever the parent had done before is already done for the child, too.
- **A missing `return` or `_exit` in the child is a classic.** The child leaves the `if` and goes on with the code of the parent. In a loop with 10 rounds that each `fork`, the children then `fork` as well.
- **-1 must not be ignored.** The number of processes is limited. If you store -1 as "the PID of the child" and use it later, other calls can take it to mean "all processes". One of them is the call that ends processes.
- **`fork` in a loop without a limit** makes the whole computer useless within seconds. Never try that out for fun on a shared server.

**When you want shared data**, processes are inconvenient on purpose. The child can report a number from 0 to 255 when it ends, as Lesson 04 shows, or send bytes through a pipe, as in Chapter 11. Threads, in Chapter 21, do share their variables, and that brings its own problems.

**Limit.** `fork` is the traditional way on Linux and similar systems. The usual way on Windows is a single call that makes the process and names the program.

## 6. Knowledge Check

1. How many lines does this print, and how many processes were there at the end? `fork(); fork(); printf("x\n");` Draw the tree.
2. A program opens a file, reads the first 10 bytes with `read`, and then calls `fork`. Both processes now `read` 10 bytes each. Which bytes do they get? Which entry of the list in section 3 answers this?
3. Somebody writes `if (fork() == 0) puts("child"); puts("both");`. What do you see on the screen, and which orders are possible?

## 7. Micro-exercise

Write a program that shall start three children in a loop. Each one prints its number 1, 2 or 3 and its PID with `printf`, and then ends. At first leave out the `return 0;` in the child on purpose. Predict the number of lines, run the program on the terminal, and draw the tree that explains the result. Then run it again with `| wc -l`. The number is different, and section 4 tells you why. Repair the program, and run it ten times to see the order of the lines. A good answer has the prediction, both counts, the drawing with all processes of the wrong version, and one sentence about the order.

## 8. Feedback and correction

Send your drawing and answers with `READY`. The instructor will put a `fork` at another line of a short program and ask what each process prints. If you wrote that the child changes a variable of its parent, name the memory that this variable lies in, for each of the two.
