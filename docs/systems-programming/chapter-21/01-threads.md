---
sidebar_label: "01 · Threads"
mdx:
  format: md
---

# Lesson 01 — Two doors, one program

> **Chapter 21** · **Phase 1** · **Estimated time**: 20 min

## 1. The screen stands still

Harborline has a trade fair. The program `hall` on `web-03` reads the messages of two doors, west and east, and shows on a screen how many visitors came through each.

At 14:10 the numbers stop. At 14:16 one visitor walks through the west door, and the number of the east door jumps by 48. For six minutes, 48 messages had been waiting. The program was not broken. It was at a `read` for the west door, and nobody came there.

## 2. One of them waits, so everybody waits

The program does one thing at a time. While it waits for west, it cannot look at east.

Chapter 10 gave you an answer: `fork`, one process for each door. Then west can wait as long as it likes. But you have seen the price: the child had its own `guests`, and the parent never saw it. Here one screen shall show the numbers of both doors.

So you want two things together: work that goes on independently, and memory that is the same for both.

## 3. A second worker in the same process

A **thread** is one line of work inside a process: a place in the code, and a stack for its function calls. Every program you have written had exactly one. A process can have several, and the kernel lets them run at the same time on different processors.

| Shared by all threads of a process | Own for each thread |
| --- | --- |
| Global variables and the heap | The place in the code |
| The code | The stack, so also the local variables |
| Open files with their position | `errno` |
| The PID and the working directory | A thread number, the TID |

You start one with **`pthread_create`** from `<pthread.h>`. It gets four things: where to store the thread's identifier, which you need later, settings (`NULL` for the usual ones), a function, and one pointer for this function.

```c
int seen[2];                      // one for the whole process

void *door(void *arg)
{
    int number = *(int *)arg;
    int mine = 0;                 // one for each thread
    for (int i = 0; i < 3 + number; i++) mine++;
    seen[number] = mine;
    printf("door %d: seen is at %p, mine is at %p\n", number, (void *)seen, (void *)&mine);
    return NULL;
}
```

`void *` is a pointer to anything. That is why every thread function looks the same, and why the first line turns `arg` back into what it is. In `main`:

```c
pthread_t thread[2];
int number[2] = {0, 1};
for (int i = 0; i < 2; i++) {
    int error = pthread_create(&thread[i], NULL, door, &number[i]);
    if (error) { fprintf(stderr, "%s\n", strerror(error)); return 1; }
}
for (int i = 0; i < 2; i++) pthread_join(thread[i], NULL);
printf("main:   %d and %d\n", seen[0], seen[1]);
```

**`pthread_join`** waits until this one thread has finished, as `wait` does for a child. It also returns the thread's resources to the system.

Notice how errors arrive. These functions do not set `errno`. They **return** the error number, and 0 means success.

## 4. One address, two addresses

```text
door 0: seen is at 0x560d80840030, mine is at 0x7d18a27fee7c
door 1: seen is at 0x560d80840030, mine is at 0x7d18a1ffde7c
main:   3 and 4
```

After Chapter 15 you can read this. `seen` has the same address in both threads, and it really is the same place, because there is only one process. `mine` exists twice. The two places are 0x801000 bytes apart, or 8,392,704. That is 8 MB for the stack of one thread and one page of 4 KB that nobody may touch. As always, a page takes real memory only after its first use.

![One process holds the array seen with 3 and 4. Below it are three separate stacks: main with number, thread 0 with mine 3 and thread 1 with mine 4. Each thread writes its result into its own place in seen.](../figures/21-01-threads.svg "The variables on the stacks are separate. The array above exists once.")

**What if `main` does not wait?** Here is the same program without the `pthread_join` line, in one of three runs:

```text
door 0: seen is at 0x5c4ff28f1030, mine is at 0x76337cdfee7c
main:   3 and 0
```

Door 1 is missing completely. When `main` returns, the process ends, and with it all its threads, wherever they are.

**How do you see threads from outside?** `ps -L -o pid,lwp,nlwp,stat,comm -p PID` prints one line for each. This is a program with three extra threads:

```text
    PID     LWP NLWP STAT COMMAND
 121919  121919    4 Sl+  hall
 121919  121921    4 Sl+  hall
 121919  121922    4 Sl+  hall
 121919  121923    4 Sl+  hall
```

One PID, and four thread numbers under `LWP`. The first thread has the same number as the process. `/proc/121919/task` has a folder for each of them.

## 5. Trade-offs and misconceptions

A thread is cheaper than a process, but not free. Starting and joining 2,000 of them one after the other took 129 microseconds each on this computer, against 353 for a `fork` with `waitpid`. **Measured result.** A door that sends three messages per minute deserves its own thread. An addition does not.

- **"Threads protect each other" is wrong.** Processes are separated by the kernel. Threads are not. In a test, one thread wrote to the address `NULL`. The whole program died with a segmentation fault, exit code 139, although `main` was healthy.
- **`exit` in a thread ends everything,** not only this thread. `return` from its function ends the thread alone.
- **A local variable is not safe just because it is local.** Its address can be given to another thread. When the function returns, the address leads nowhere, as in Chapter 03.
- **"Thread 0 runs first" is luck.** The order of `pthread_create` says nothing about the order of the work.
- **When to choose a process instead:** if a crash must stay in one part, if the part is another program, or if the parts have hardly anything to tell each other.

**Limit.** In this program each thread writes only into its own place, `seen[0]` or `seen[1]`, and `main` reads them after the join. So nobody ever touches a value while another one changes it. The next Lesson takes this protection away.

## 6. Knowledge Check

1. A program starts 5 threads. Each one has a local `int count`, and there is one global `int total`. How many places in memory are there for `count` and for `total` while all of them run? What changes if you use five `fork` calls instead?
2. A function creates a struct as a local variable, starts a thread with its address, and returns at once without a join. Why can this look fine in a test, and what may the thread find at the address a moment later?
3. `if (pthread_create(&t, NULL, work, &job) == -1) perror("thread");` compiles without a warning. Give two mistakes in it, and say what happens when no more threads can be started.

## 7. Micro-exercise

Type in the program from section 3, with `<pthread.h>`, `<stdio.h>` and `<string.h>`, and run it. Then change one thing: give each thread `&i` instead of `&number[i]`. Predict the output, build it without sanitizers and run it twenty times. A good answer shows each different output once, names the memory that `arg` points to, says which thread changes it and when, and explains how a door with the number 2 can appear. Which place in memory does this door write to?

## 8. Feedback and correction

Send your outputs and answers with `READY`. The instructor will move one variable of a short program from global to local, or back, and ask what each thread sees. If you wrote that a thread gets a copy of the global variables, compare the two addresses of `seen` in section 4, and then look at your drawing for `fork` in Chapter 10 again.
