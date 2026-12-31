---
sidebar_label: "02 · Signal handlers"
mdx:
  format: md
---

# Lesson 02 — Badges that were printed twice

> **Chapter 12** · **Phase 1** · **Estimated time**: 25 min

## 1. 5,678 too many

Tomas gives `badger` a function for `SIGUSR1`. It shall answer how many badges are done:

```c
static void on_usr1(int sig)
{
    printf("%ld are done\n", badge);
}
```

He tests with 3,000,000 badges, written into a file, and asks 38 times while it runs. The program ends with 0. Then he looks into the file:

```text
$ grep -c '^badge [0-9]*$' out
3005670
$ grep '^badge [0-9]*$' out | sort | uniq -d | wc -l
5678
$ grep -c 'are done' out
2
```

There are more badges than he ordered. 5,678 numbers occur twice. Only 2 of the 38 answers arrived. And some lines look like this:

```text
151790151790
baddge 331500
bbadge 482422
563290 are dobadge 563291
```

This is a **measured result**, and other runs damage other lines.

## 2. A function that nobody calls

His function is correct C, as long as **he** calls it.

But he does not. The kernel does, at the moment when the signal is delivered. That can be between any two instructions of the processor, also in the middle of another function, and also in the middle of `printf`.

## 3. What a signal handler may do

A **signal handler** is a function that the kernel starts when a signal is delivered. The program is paused at the place where it is. When the function returns, it goes on there, and it does not notice anything.

You install it with `sigaction` from `<signal.h>`. You pass the name of your function without parentheses, as you did for `qsort` in Chapter 04:

```c
struct sigaction act = {.sa_handler = on_usr1, .sa_flags = SA_RESTART};
sigemptyset(&act.sa_mask);
sigaction(SIGUSR1, &act, NULL);
```

`sa_flags` is the subject of the next Lesson, and so is `sa_mask`, which stays empty here. Instead of a function, `SIG_IGN` stands for "ignore" and `SIG_DFL` for "default action".

**What went wrong in `printf`?** You know from Chapter 06 that it collects text in a buffer, here 4,096 bytes, about 300 badges. When it is full, `printf` has to do two things:

```text
1. write the 4,096 bytes
2. note: the buffer is empty
```

If the signal comes between the two, the second `printf` finds a buffer that still looks full. It writes the same badges **again**. The mistake is not in the code of `printf`. It was never made to be started a second time while it is half done.

![Two rows. The program writes the buffer, is paused, and then notes that the buffer is empty. During the pause the signal handler calls printf, finds a buffer that looks full, and writes the same badges again.](../figures/12-02-twice.svg "The orange part runs in the gap between two steps that belong together.")

Functions that are safe even then are called **async-signal-safe**. `man 7 signal-safety` lists them all. Most are system calls: `write`, `read`, `kill`, `waitpid`, `_exit`. Not on the list are `printf`, `malloc`, `free` and `exit`, and therefore everything that uses one of them.

## 4. Raise a flag, and do the work later

So the handler does very little. It leaves a note, and the program looks at it at a place where nothing is half done:

```c
static volatile sig_atomic_t asked;

static void on_usr1(int sig)
{
    (void)sig;
    asked = 1;
}
```

In the loop, after each badge:

```c
if (asked) {
    asked = 0;
    fprintf(stderr, "%ld are done\n", badge);
}
```

With this version, 30 signals at least a millisecond apart gave 3,000,000 lines, no damaged one and 30 answers. Such a variable is called a **flag**.

Both words before its name matter:

- **`sig_atomic_t`** is a whole number that is written in one step. The handler never finds it half written.
- **`volatile`** tells the compiler: read this from memory each time, because it can change without a visible reason. Here is a loop that does nothing but wait for a flag, `while (!stop) {}`, compiled with `gcc -O2`:

| Declaration | After `SIGTERM` |
| --- | --- |
| `static int stop;` | runs for ever, until `SIGKILL` |
| `static volatile sig_atomic_t stop;` | ends |

In the first program, the compiler saw that nothing in the loop changes `stop`. It read the variable once and never again. Without `-O2` the same code worked.

## 5. Trade-offs and misconceptions

- **"It has worked a thousand times."** Then the signal was lucky a thousand times. In 2006 a fault of this kind was repaired in OpenSSH, the program behind most logins on servers. In 2020 the protection was removed by mistake, and in 2024 researchers showed that strangers could take over some computers with it. A handler had called a function for log messages.
- **A flag costs time.** The answer comes at the next look, and not at once.
- **`write` in the handler is allowed.** It suits one short, fixed message. A number would need `printf`, or your own few lines that make text out of it.
- **A handler can change `errno`.** If it calls `write`, for example, the program behind it may read the wrong reason. So a handler that calls something saves `errno` first and puts it back at the end.
- **`signal(SIGUSR1, on_usr1)`** is the old way, and its behaviour differs between systems. For `SIG_IGN` and `SIG_DFL` it is fine. For your own functions take `sigaction`.

**Limit.** "One thing at a time" ends here for the first time. Your program has one path through the code, and still something can run in between. A flag repairs that for one number. If the handler has to pass on several values that belong together, you need the next Lesson: signals can be held back for a while.

## 6. Knowledge Check

1. A handler for `SIGTERM` calls `free(list)` and then `_exit(0)`, "so that there is no leak". Name the moment at which this can go wrong. Which of the two calls can simply be left out, and why is nothing lost?
2. Each badge takes 0.25 seconds, and the flag is looked at after each one. How long can an answer take at most? How long can it take if `badger` now waits for the next visitor in a `read`, and nobody comes for ten minutes?
3. A colleague's handler calls no function of the C library except `write`. It makes the digits by hand, in an array. In version A the array is a normal local variable of the handler. In version B it is `static`, and the main program uses the same function for its own output. Which version is safe, and what can happen in the other one?

## 7. Micro-exercise

Build the first version of this Lesson yourself: a loop with `printf("badge %ld\n", badge)` up to 3,000,000, and the handler with `printf`. Start it with `./count > out &` and send signals while it runs: `while kill -USR1 $! 2>/dev/null; do sleep 0.001; done`. Then count with the two `grep` lines from section 1. Do this three times. Then build the version with the flag, and count again. A good answer has the numbers of all six runs, one damaged line with an explanation of how it came about, and one sentence that says why the first version ended with 0 every time. If a run ends with 138, explain that too: what did the program not yet have when the signal came?

## 8. Feedback and correction

Send your numbers and answers with `READY`. The instructor will show a handler of six lines and ask which of them may stay. If you answered that `printf` is slow or forbidden, look at the two steps in section 3 again and say what the second `printf` finds.
