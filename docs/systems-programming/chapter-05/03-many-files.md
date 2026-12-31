---
sidebar_label: "03 · Many files"
mdx:
  format: md
---

# Lesson 03 — Undefined reference

> **Chapter 05** · **Phase 1** · **Estimated time**: 20 min

## 1. The same bug, repaired four times

Fieldkit has grown. Four tools contain the same function that finds the longest name, because Tomas copied it each time. On Monday you repaired it, in one of the four. On Tuesday the badge printer had the old bug again. So Tomas moves the function into a file of its own, `names.c`, and removes the copies. Now the compiler says:

```text
undefined reference to `longest_name'
```

The function exists. Tomas points at the screen: "There it is!"

## 2. Who has to know what?

If a program consists of several files, two different parties work on it, one after the other:

1. The **compiler** translates **one** `.c` file at a time. It never looks into another one. When it meets the call `longest_name(line)`, it only needs to know the types: what goes in, and what comes out?
2. The **linker** puts the translated files together. It needs the function itself, exactly once.

`gcc` starts both, so they look like one program. The two kinds of error tell them apart. `error:` with a line number of your file comes from the compiler. `undefined reference` comes from the linker, and there is no `error:` in front of it. It names a line only if you compiled with `-g`.

## 3. Declaration, definition, header

- A **declaration** tells the types and ends with a semicolon: `int longest_name(const char *line);`
- A **definition** contains the code.

A declaration may appear in many files. So you write it once, into a **header file** that ends in `.h`, and every file that needs it includes it:

```c
// names.h
#ifndef NAMES_H
#define NAMES_H
int longest_name(const char *line);
#endif
```

`#include "names.h"` puts the text of the file at this place. Nothing more happens. The quotes mean "look in this folder first", and `<stdio.h>` in angle brackets means "look where the system keeps its headers". The three lines with `#` are a guard. If the header is included twice, directly and through another header, its content counts only once.

`names.c` includes its own header as well. Then the compiler notices if the two do not match.

![The compiler turns names.c into names.o and badge.c into badge.o. Both read names.h. badge.o contains a note, needs longest_name, and names.o contains the note, has longest_name. The linker joins them into the program badge. If names.o is missing, the need stays open.](../figures/05-03-link.svg "Each .c file is translated alone. Only the linker sees the whole program.")

## 4. Three errors, three causes

Tomas had typed `gcc badge.c -o badge`. The compiler was satisfied, because it had read the header. The linker did not find the code:

```text
$ gcc badge.c -o badge
in function `main':
badge.c:(.text+0x13): undefined reference to `longest_name'
collect2: error: ld returned 1 exit status
$ gcc badge.c names.c -o badge
$ ./badge
8
```

Without the `#include`, the compiler already complains, and it names a line:

```text
b2.c:5:20: error: implicit declaration of function ‘longest_name’
```

And if two files define a function with the same name, the linker has one too many:

```text
multiple definition of `longest_name'; names.c:(.text+0x1b): first defined here
```

**Private functions.** `names.c` contains a small helper `max`. Another file may have its own `max`, and then the third error appears. Write `static` in front of functions that only this file needs: `static int max(int a, int b)`. Then the linker does not see the name at all. This is the second meaning of `static`. The first one, inside a function, you know from Chapter 03.

**Hide the inside.** A header may even say `struct table;` and nothing else. Others can then hold a `struct table *`, but they cannot look into it. Only `table.c` knows the fields. If you change them later, no other file has to change. Task 1 uses this.

**What `make` does with it.** You can keep the translated files: `gcc -c names.c` makes `names.o`. If only `badge.c` changes, only `badge.c` is translated again, and then the linker runs. In a project with thousands of files, that is the difference between seconds and an hour.

## 5. Trade-offs and misconceptions

Each file more is a border. It hides details and gives a group of functions a name. It also costs a header and a jump when you read. A good question is: could somebody use this file by reading only the header? If the answer is yes, the border is in a good place.

- **"I included the header, so the function is there" is wrong.** The header is a promise. The `.c` file keeps it.
- **Never write `#include "names.c"`.** It works as long as one file does it. The second one gives you two definitions.
- **Do not put definitions into a header.** Every file that includes it would then define the function.
- **The type in the header must be true.** If a file declares the function by hand and wrongly, the compiler believes it, and the linker compares only the names. That is why the declaration should exist only once.

**Limit.** We translated a few files in one folder. Libraries, which are collections of finished `.o` files, follow in Chapter 17.

## 6. Knowledge Check

1. For each message say who speaks, the compiler or the linker, and what you check first: `undefined reference to 'buffer_add'`; `implicit declaration of function 'buffer_add'`; `multiple definition of 'max'`.
2. `sort.c` calls `buffer_add`. You change one line **inside** the function `buffer_add` in `buffer.c`. Which files must be translated again? And if you add a field to `struct buffer` in `buffer.h`?
3. `printf` works although you have never typed `printf.c`. What does `<stdio.h>` contain, and where could the code come from?

## 7. Micro-exercise

Split one of your older programs with at least two functions into `main.c`, `tools.c` and `tools.h`. Translate it in three steps with `gcc -c` and look at the `.o` files with `ls -l`. Then provoke each of the three errors on purpose, and write down the command and the exact message. A good answer has a table with the message, the speaker and the cause, and one helper function that is `static`, with a reason.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will send an error message from a stranger's project and ask what is missing. If you answered an `undefined reference` with another `#include`, read section 2 again: which of the two parties has a question?
