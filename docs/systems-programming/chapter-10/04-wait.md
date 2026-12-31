---
sidebar_label: "04 · Wait"
mdx:
  format: md
---

# Lesson 04 — Four thousand dead

> **Chapter 10** · **Phase 1** · **Estimated time**: 20 min

## 1. The door that lasted nine days

The door program on `door-12` starts a small helper for each card. The helper looks up the card and ends after a tenth of a second. For nine days all is well. On the tenth morning the door stays shut for everybody. The log says, for each card: `fork: Resource temporarily unavailable`.

Ines connects a tool computer and lists the processes. There is one door program, and below it stand 4,000 lines that all say `<defunct>`. Not one of them is running.

## 2. Somebody wants to know how it went

A shell must know when a program has ended, or it cannot show the next prompt. It must also know **how** it ended: `make` stops at the first command that fails, and `&&` depends on it.

So when a process ends, there is a last message for its parent: the exit code. And the parent may be busy at that moment. The kernel has to keep the message until somebody asks for it.

## 3. The end of a process

When a process ends, the kernel takes back its memory and closes its descriptors at once. A small record remains, with the PID and the way it ended. In this state the process is called a **zombie**: it is dead, and it is still in the list.

The parent collects the message with one call from `<sys/wait.h>`:

```c
int how;
pid_t who = waitpid(pid, &how, 0);
```

`waitpid` pauses the parent until the child with this number has ended. If it ended long ago, the call returns at once. It fills `how` and removes the record. Now the zombie is gone, and its number is free. `wait(&how)` does the same for whichever child ends first. If there is no child to wait for, the answer is -1.

`how` is not the exit code. It packs several facts into one number, and macros take them out:

| Question | Then |
| --- | --- |
| `WIFEXITED(how)`: did it end by itself, with `return` or `exit`? | `WEXITSTATUS(how)` is the exit code, 0 to 255 |
| `WIFSIGNALED(how)`: was it ended from outside, or by a crash? | `WTERMSIG(how)` is the number of the **signal** that ended it. A signal is a short message from the kernel or from another process, and Chapter 12 is about them. |

A shell has to make one number out of both cases, for the user. By an old agreement, the second kind becomes 128 plus the number of the signal. That is why a program that crashed at a forbidden address "returns" 139 in the shell: 128 + 11.

## 4. A dead child, and a dead parent

This program makes a child that ends at once with 3. The parent does not collect it. It sleeps:

```text
$ ./warden &
$ ps -o pid,ppid,stat,args --ppid 612
    PID    PPID STAT COMMAND
    614     612 Z    [warden] <defunct>
```

The `&` at the end lets a program run on the side, so that the shell reads on. `Z` stands for zombie. Nobody can end it, because it has ended already. The strongest tool for ending programs, `kill -9 614`, reports success and changes nothing. The line disappears only when the parent waits, or when the parent itself is gone.

![Two time lines. The child works until it ends with 3. From there until the parent calls waitpid it is a zombie. The parent does other work, then waitpid returns 614 and 3 and the zombie is gone.](../figures/10-04-zombie.svg "The orange part has no memory and no code. It is only a message that waits for its reader.")

**If the parent ends first**, the child becomes an **orphan**. It goes on running, and it gets a new parent, which is normally the process 1. One duty of the process 1 is to call `wait` again and again, so that all the orphans of the system are collected. In your WSL, an orphan from the terminal goes to another process with the same duty, called `Relay`.

**What happened to `door-12`?** Its program never waits for its helpers. Each card leaves a zombie. This small system allows 4,096 processes, and about 450 cards are used per day:

```text
4,096 processes / 450 cards per day = 9.1 days
```

That is a **theoretical estimate**, and it fits the nine days of the story. Note that the program had no memory leak and no error in its own work. What it lost was space in a table of somebody else.

## 5. Trade-offs and misconceptions

- **One zombie is no problem.** It costs a line in a table. A number that grows is the problem, and the fault is always in the **parent**. Look at the PPID.
- **"Zombies eat memory" is mostly wrong.** Their memory was given back when they ended. What they use up is the number of possible processes.
- **Waiting too eagerly is a fault as well.** If the door program called `waitpid` directly after each `fork`, it could not check a second card while a helper is slow. `waitpid(-1, &how, WNOHANG)` asks "is anybody done?" for any child and does not pause. The answer 0 means: nobody yet.
- **An exit code above 255 does not arrive.** Only the lowest 8 bits are kept. `exit(256)` looks like success.

**A program that becomes process 1** gets the duty without being asked. In a container, your own server program is often the process 1. It has never heard of orphans, and zombies collect below it. Chapter 28 comes back to this.

**Limit.** The limit of 4,096 belongs to this invented small computer. Your Ubuntu allows many more, and further limits per user and per service. With `ulimit -u` you see the one for your user.

## 6. Knowledge Check

1. A parent starts a child that needs 5 seconds, sleeps for 8 seconds itself, and then calls `waitpid`. For how long is the child a zombie, and for how long does the call pause? Now exchange the 5 and the 8.
2. A build tool starts `test`, and `test` crashes. The build tool looks only at `WEXITSTATUS(how)` and finds 0. What does it report, and which question did it forget?
3. The same door program runs on `door-13`, with the same limit and as many cards, but there `systemd` is the process 1. It has 4,000 zombies too. Ines restarts the door program, and all of them disappear within a second, although the program still contains the mistake. Who has collected them? When will she have to come back?

## 7. Micro-exercise

Build `warden` yourself: a parent that makes a child which returns 3, then sleeps for 20 seconds, then waits, prints the exit code and sleeps for another 20 seconds. Start it with `&`, and look at it with `ps -o pid,ppid,stat,args --ppid PID` in each of the two halves. Try `kill -9` on the zombie. Then change the child so that it runs `abort();` instead of returning, and print the result with both macros. A good answer has the three outputs of `ps`, the two results, and the number that a shell would show for the second child.

## 8. Feedback and correction

Send your outputs and answers with `READY`. The instructor will show a list with several zombies and ask which program has the bug. If you answered with the name of the zombie itself, look for the one who has not asked how it went.
