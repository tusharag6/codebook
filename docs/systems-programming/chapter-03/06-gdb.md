---
sidebar_label: "06 · GDB"
mdx:
  format: md
---

# Lesson 06 — Stop the program and look

> **Chapter 03** · **Phase 1** · **Estimated time**: 25 min

## 1. The badge for Leonhard

A printer at Harborline makes badges and chooses the letter size after the longest name in the list. For `Ida Tomas Leonhard` it chooses the size for 5 letters, and Leonhard's name runs over the edge. The program does not crash, the compiler has no warning, and the sanitizer is silent. Ines asks: "What was in `length` when the loop ended?" Nobody knows.

## 2. Is `printf` not enough?

You can add `printf` lines, compile, run, read, and add more lines. Often that is the fastest way. But you must know in advance what you want to see, and each new question costs a new round.

A **debugger** turns this around. It runs your program, stops it where you say, and lets you look at everything: variables, memory and the waiting calls. On Linux the usual one is `gdb`. It is also the only way to look into a program that has just crashed.

## 3. Ten words are enough

Compile with `-g`, so that the program contains names and line numbers. Then start it with `gdb ./longest`. At its first start `gdb` may ask about "debuginfod", a service that downloads extra information. Answer `n`.

| Command | Short | What it does |
| --- | --- | --- |
| `break longest`, `break 16` | `b` | Stop when this function or line is reached |
| `run word1 word2` | `r` | Start the program with these words |
| `next` | `n` | Run one line. Calls run through completely. |
| `step` | `s` | Run one line, and go into a function that is called |
| `print length` | `p` | Show a value. `print *p` and `print &x` work too. |
| `backtrace` | `bt` | Show all waiting calls, the newest first |
| `up`, `down` | | Go to the frame of the caller, and back |
| `continue` | `c` | Run until the next stop |
| `x/19cb line` | | Show 19 bytes of memory as characters |
| `quit` | `q` | Leave |

An empty Enter repeats the last command. That is handy for `next`.

## 4. Find the missing name

```c
int longest(const char *line)
{
    int best = 0;
    int length = 0;
    for (const char *p = line; *p != '\0'; p++) {
        if (*p != ' ') {
            length++;
        } else {
            if (length > best)
                best = length;
            length = 0;
        }
    }
    return best;
}
```

This is `longest.c` without its beginning and its end. `#include <stdio.h>` stands in line 1 and the function begins in line 3. Below it, `main` calls it with the three names and prints the result.

Start with a **guess**, and choose the place where it can be tested. The guess: the last name is counted, but not compared. If that is true, `length` is 8 when the loop has ended, and `best` is still 5. The loop has ended in line 16, at `return best;`.

```text
(gdb) break 16
Breakpoint 1 at 0x11c3: file longest.c, line 16.
(gdb) run
Breakpoint 1, longest (line=0x7fffffffe0d0 "Ida Tomas Leonhard") at longest.c:16
16	    return best;
(gdb) print length
$1 = 8
(gdb) print best
$2 = 5
(gdb) backtrace
#0  longest (line=0x7fffffffe0d0 "Ida Tomas Leonhard") at longest.c:16
#1  0x0000555555555212 in main () at longest.c:22
```

![A time line of the loop over the text Ida Tomas Leonhard. At the first space length 3 is compared, at the second space length 5. Behind Leonhard there is no space but the end of the text, and length 8 is never compared. A stop sign marks line 16.](../figures/03-06-gdb.svg "The comparison hangs on the spaces. The last name has none behind it.")

The guess was right. Names are compared only when a space follows, and behind the last name there is a zero byte. You needed one stop and two questions.

**After a crash.** Start the program in `gdb` with `run` and let it crash. It stops at the crash, and nothing is lost. `backtrace` shows who called whom. This is the parcel program from Lesson 04:

```text
Program received signal SIGSEGV, Segmentation fault.
(gdb) backtrace -2
#174682 0x0000555555555189 in depth (parcel=3) at loop.c:8
#174683 0x00005555555551a0 in main () at loop.c:12
```

`backtrace -2` shows only the two oldest frames. The number at the start of the line counts the frames. It is the 174,683 that you read about there.

## 5. Trade-offs and misconceptions

A debugger is slow for long lists of values, and stopping changes the timing of a program. For "how does this number develop over a thousand rounds?" a `printf` to standard error is better. For "what is the state at this one moment?" take `gdb`.

- **Do not wander through the program.** Pressing `next` a hundred times is not a method. First the guess, then the place, then one question that can prove you wrong.
- **`gdb` shows a line before it runs.** At `5  int best = 0;`, `best` still has no value, and `print best` shows some leftover number.
- **Values may be missing.** With `-O2` you will read `<optimized out>`. The compiler no longer keeps that variable. Debug without `-O`.
- **Your tools in `build/` contain the sanitizers.** They work in `gdb`, but at the end you may read `LeakSanitizer does not work under ptrace`. This message is about `gdb`, not about your program.

**Limit.** The debugger shows what happened, not what should have happened. You need an expected value before you ask, and only you have it.

## 6. Knowledge Check

1. A program crashes in `strlen`, a function that you did not write. What do you type first, and in which frame do you continue to look?
2. When do you use `next`, and when `step`? Give an example for a line with `printf` in it.
3. Your tool prints `7` instead of `8`. Write down a guess, the place where you stop, and the result that would **disprove** the guess. You may choose what the tool does.

## 7. Micro-exercise

Take the program above, find out with `gdb` what happens for a text without any name, and for one that ends with a space. Predict `length` and `best` at line 16 each time. Then walk through `Ida Tomas` with `next`, and write down `length` at each letter. Now repair the function and check all three texts. A good answer contains your predictions, the `gdb` commands with their results, and the repaired function.

## 8. Feedback and correction

Send your session and answers with `READY`. The instructor will describe a wrong output and ask for your guess and your first stop. If you stopped at five places before you had a guess, repeat the search with one stop.
