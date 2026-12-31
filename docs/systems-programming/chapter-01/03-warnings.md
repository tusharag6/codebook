---
sidebar_label: "03 · Warnings"
mdx:
  format: md
---

# Lesson 03 — The compiler knew

> **Chapter 01** · **Phase 1** · **Estimated time**: 20 min

## 1. Zero megabytes on every server

Monday, 09:10. A new tool reports `0 MB free` for all 40 servers, and the alarm rings on every phone in the team. The disks are fine. The programmer had forgotten to fill in one variable and typed `=` where `==` was meant. `gcc` translated the file without a word. It had seen both mistakes, but nobody had asked for its opinion.

## 2. Why does it stay silent?

The rules of C allow many things that make no sense. A compiler must accept them, because somebody might mean it. `if (limit = 0)` is legal: it stores 0 in `limit` and then tests the 0. So the compiler sorts its complaints into two groups:

- An **error** breaks the rules of the language. No program is written.
- A **warning** marks something legal that is probably a mistake. The program is written anyway.

Most warnings are switched off unless you ask for them.

## 3. Ask for the warnings

```c
#include <stdio.h>

int main(void)
{
    int free_mb;
    int limit = 500;

    if (limit = 0)
        printf("no limit set\n");
    printf("%d MB free, limit %d\n", free_mb, limit);
    return 0;
}
```

Without options it compiles silently and prints `0 MB free, limit 0`. Now add two options. `-Wall` switches on a large group of warnings and `-Wextra` some more:

```text
$ gcc -Wall -Wextra warn.c -o warn
warn.c:8:9: warning: suggest parentheses around assignment used as truth value [-Wparentheses]
    8 |     if (limit = 0)
      |         ^~~~~
warn.c:10:5: warning: ‘free_mb’ is used uninitialized [-Wuninitialized]
   10 |     printf("%d MB free, limit %d\n", free_mb, limit);
      |     ^~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
```

The first message sounds odd. It says: if you really want to store and test in one go, add a second pair of brackets to show it. You wanted to compare, so write `==`.

The second one matters more. A variable inside a function has **no value** until you give it one. It holds whatever was left at that place in memory. C++ behaves the same for an `int`. On this computer that happened to be 0. On another day, or with another compiler, it could be 32,767.

## 4. Undefined behaviour

Using a variable without a value is one case of a larger idea. For some mistakes the C standard gives no rule at all about what happens. This is called **undefined behaviour**. The program may crash, print nonsense, or seem to work. All three are allowed, and the result may change when you change something else.

"It works on my computer" says nothing here. A program with undefined behaviour is wrong even when its output is right.

The compiler finds only some of these mistakes, because it reads the text and does not run it. So this Track adds a second pair of eyes. The tests build your program with a **sanitizer**: extra checks inside the program that watch it while it runs and stop it at the first forbidden step.

![Three nets one above the other. A missing semicolon is caught by the compiler as an error, before the program exists. An uninitialized variable is caught as a warning, if you ask. Reading past the end of an array with a number typed by the user is caught by a sanitizer, only when that line runs. A wrong formula passes all three and is caught only by a test.](../figures/01-03-nets.svg "Each net catches what the one above lets through. Only a test knows what you wanted.")

The options for both are already in this Track's build files, so you do not have to type them. When you compile by hand, use at least:

```text
gcc -Wall -Wextra -g -fsanitize=address,undefined -fno-sanitize-recover=all tool.c -o tool
```

`address` watches the memory, and `undefined` watches calculations and other steps without a rule. `-fno-sanitize-recover=all` makes the program stop at the first report instead of going on. `-g` keeps the line numbers in the program, so that reports can name the line.

## 5. Trade-offs and misconceptions

Sanitizers make a program slower, often about twice as slow, and hungry for memory. They are for building and testing, not for the version you carry to a customer. Warnings cost nothing when the program runs.

- **"`-Wall` means all warnings" is wrong.** The name promises more than it does. `-Wextra` adds some, and many others have to be named one by one.
- **"It is only a warning" is a habit to drop.** In this Track, treat each one as an error. If the compiler is wrong, change the code so that a reader does not stumble either.
- **Do not silence a warning by accident.** Writing `int free_mb = 0;` makes the message disappear, and the tool still reports 0 MB. Ask where the real value should come from.
- **No warnings does not mean correct.** The compiler does not know what the tool is for. It also looks less closely when it translates quickly. With `-O2` it tries to make the program fast, studies the code harder and finds more, such as an uninitialized variable inside a loop.

**Limit.** A sanitizer only sees the lines that run. If no test ever types a very long name, the mistake with long names stays hidden.

## 6. Knowledge Check

1. For each mistake, name the first net that can catch it (error, warning, sanitizer or test), and say why the earlier ones cannot: a call to `prinft`; `%d` used for a text; adding the prices without the tax; writing to element 12 of an array with 10 elements, where the 12 was typed by the user.
2. A program has printed the right answer for two years. After a new version of the compiler it prints nonsense, and nobody touched the code. Who is most likely to blame? Use the term from section 4.
3. A colleague wants to ship the tool with sanitizers switched on, "so that it is safe". Give one argument for it and two against it.

## 7. Micro-exercise

The next program contains three mistakes: `int main(void) { int total; int seats[3] = {4, 5, 6}; for (int i = 0; i <= 3; i++) total += seats[i]; printf("%s seats\n", total); }`. Write it into a file with the missing `#include`, and find all three. Make four builds and run the last one: without options, with `-Wall -Wextra`, with `-Wall -Wextra -O2`, and with the sanitizers. A good answer is a table: each mistake, every build that showed it, the exact words, and your repair.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will name a mistake that none of your four builds can find and ask how you would notice it. If you set `total = 0` only because the message told you to, explain why 0 is the right value in this program.
