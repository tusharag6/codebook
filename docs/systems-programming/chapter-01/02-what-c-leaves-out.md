---
sidebar_label: "02 · What C leaves out"
mdx:
  format: md
---

# Lesson 02 — What C leaves out

> **Chapter 01** · **Phase 1** · **Estimated time**: 20 min

## 1. Tomas translates a tool

Tomas has a small C++ tool that reports free disk space. It uses `string`, `cout` and `vector`. The rule at Harborline says C, so Tomas renames `disk.cpp` to `disk.c` and compiles. There are 34 errors. The first complains about `iostream`, and the others follow from it. Tomas deletes the lines with errors until it compiles. Now the tool says that the servers `web-03` and `web-03` are different.

## 2. Why is so much missing?

C is from 1972. It was made to write an operating system, and it gives you what a processor can do directly: numbers, characters, arrays and functions. C++ added objects and a large library on top. When you write `a + b` with two C++ strings, hidden code finds memory, copies both texts and cleans up later. In C nothing is hidden. If work happens, you can see the line that does it.

That is exactly why this Track uses it. You want to know what the tools do.

## 3. What you use instead

| In C++ | In C | Where you learn it |
| --- | --- | --- |
| `cout << x` | `printf("%d", x)` | Here |
| `cin >> x` | `getchar`, `fgets` and others | Chapters 02 and 03 |
| `string` | An array of `char` that ends with a zero | Chapter 03 |
| `vector` | An array you make bigger yourself | Chapter 04 |
| `unordered_map` | A hash table you build | Chapter 05 |
| `new`, `delete` | `malloc`, `free` | Chapter 04 |
| Classes with methods | `struct` for the data, plain functions beside it | Chapter 05 |

Loops, `if`, functions, `int`, `double` and arrays look the same as in C++. For `bool`, `true` and `false`, add `#include <stdbool.h>`.

**Printing.** `printf` takes a **format string** first. Each `%` in it is a hole, and the letter behind it says what kind of value fills the hole:

| Hole | For | Example |
| --- | --- | --- |
| `%d` | `int` | `412` |
| `%s` | Text | `web-03` |
| `%c` | One character | `w` |
| `%.2f` | `double`, 2 digits after the point | `0.76` |
| `%%` | A real percent sign | `%` |

The values follow after the format string, in the same order as the holes.

**Two outputs.** `printf` writes to standard output. For messages about problems, write to standard error, so that they stay out of pipes and files: `fprintf(stderr, "cannot read %s\n", name);`

## 4. The same text, and still not equal

```c
#include <stdio.h>
#include <string.h>

int main(void)
{
    char host[] = "web-03";
    int free_mb = 412;
    double load = 0.756;

    printf("%s has %d MB free, load %.2f\n", host, free_mb, load);

    if (host == "web-03")
        printf("== says equal\n");
    else
        printf("== says different\n");

    if (strcmp(host, "web-03") == 0)
        printf("strcmp says equal\n");
    return 0;
}
```

```text
web-03 has 412 MB free, load 0.76
== says different
strcmp says equal
```

In C, a text is a row of characters somewhere in memory. The name `host` stands for **where** that row begins. So `==` asks "do both begin at the same place?" and not "do both contain the same letters?". There are two rows here, each with the same seven characters, in two places. The answer is no.

`strcmp`, "string compare", looks at the characters. It returns **0 when the texts are equal**. That looks upside down. It returns a negative number if the first text comes earlier in the order, a positive one if it comes later, and 0 for "no difference".

![Two rows of memory cells, each holding w, e, b, dash, 0, 3 and a zero at the end. One belongs to host, the other to the text written in the comparison. The double equals sign compares the two starting places, which differ. strcmp walks along both rows and finds no difference.](../figures/01-02-strcmp.svg "Same letters, two places. == looks at the orange labels, strcmp at the blue cells.")

You will see in Chapter 03 what the last cell with the zero is for.

## 5. Trade-offs and misconceptions

You write more lines in C, and each of them is simple. The program stays small, and you can predict its cost. The price is that C trusts you. It checks very little while the program runs.

- **`if (strcmp(a, b))` means "if they differ".** In C, 0 counts as false and any other number as true. Write `== 0` in full, so that a reader need not think.
- **The holes are your promise.** `printf("%d", 41.2)` compiles, with a warning at best. The value does not fit the hole, and the output is nonsense. The next Lesson is about such warnings.
- **"A C file is a C++ file with fewer features" is mostly true.** There are differences. In C a single character such as `'a'` has the type `int`, and some C code is not valid C++. Compile files that end in `.c` with `gcc`, and not with `g++`.
- **`%` in user text is dangerous.** Never write `printf(name)`. If the name contains a `%`, `printf` looks for a value that is not there. Write `printf("%s", name)`.

## 6. Knowledge Check

1. Predict the output of `printf("%s: %d%% of %d MB\n", "door-07", 91, 512);`. Then say what is wrong with `printf("%d is full\n", "door-07");`.
2. A tool should stop when its first word is `stop`. Somebody wrote `if (strcmp(word, "stop")) return 0;`. For which words does it stop? Repair it.
3. A tool prints a list of files, and also `warning: disk nearly full`. A colleague pipes the list into `wc -l` and gets one line too many. Which function call caused this, and what should it be?

## 7. Micro-exercise

Write a program with three values of your own: a name, a whole number and a number with a fraction. Print them in one line, and print a warning to standard error if the whole number is above 90. Run it twice, the second time with `> out.txt`. A good answer shows the program, what appeared on the screen in each run, and the content of `out.txt`. Predict all three before you run it.

## 8. Feedback and correction

Send your program, predictions and results with `READY`. The instructor will change one hole in your format string and ask what happens. If you compared texts with `==` in any answer, draw the two rows of cells first and then correct it.
