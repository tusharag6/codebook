---
sidebar_label: "04 · Words from the command line"
mdx:
  format: md
---

# Lesson 04 — How a tool hears you

> **Chapter 01** · **Phase 1** · **Estimated time**: 20 min

## 1. Deleted: everything but the one file

Tomas writes a tool that deletes old files. You give it one name, and it asks "Delete this one?". A colleague tests it with a file called `march report.txt`. The tool asks nothing about that file. It asks about `march`, then about `report.txt`, and the second one exists. It was the wrong file, and the colleague had already pressed `y`.

## 2. Why does a tool need more than questions?

You could write every tool so that it asks for its input while it runs. Then nobody could use it in a script or a pipeline, because nobody sits there to answer. A tool should get everything it needs when it starts. You saw in Chapter 00 how the shell cuts the line into words. Now look at the same moment from inside the program.

## 3. Two values for `main`

Until now `main` took nothing. It can also take two values:

```c
#include <stdio.h>

int main(int argc, char *argv[])
{
    for (int i = 0; i < argc; i++)
        printf("%d: [%s]\n", i, argv[i]);
    return 0;
}
```

- `argv`, "argument vector", is an array of texts. Each element is one word.
- `argc`, "argument count", says how many there are.

Read `char *argv[]` as "an array of texts" for now. Chapter 03 explains the star.

```text
$ gcc -Wall -Wextra args.c -o args
$ ./args copy "two words" a   b
0: [./args]
1: [copy]
2: [two words]
3: [a]
4: [b]
```

The first element, `argv[0]`, is the name the program was started with. So the words you typed begin at 1, and `argc` is one more than their number. Without any words, `argc` is 1.

The square brackets in the output are there on purpose. They make it visible where a word begins and ends, and they show an empty word, `[]`.

## 4. What the shell does before you look

The shell changes the line before it starts your program. You receive the result, not what was typed:

```text
$ ls
args  args.c  hello.c
$ ./args *.c '*.c' "$HOME" '$HOME' ""
0: [./args]
1: [args.c]
2: [hello.c]
3: [*.c]
4: [/home/you]
5: [$HOME]
6: []
```

| You type | The shell |
| --- | --- |
| `*.c` | Replaces it with all matching file names, one word each |
| `'*.c'` | Hands over the letters as they are |
| `"$HOME"` | Puts in the value of the variable, as one word |
| `""` | Hands over one empty word |

Five things typed, six words received. The program cannot know that a star was ever there.

![The typed line at the top is split by the shell into words. Star dot c becomes the two words args.c and hello.c, the quoted star stays one word, and the empty quotes become an empty word. Below, argv is drawn as numbered boxes from 0 to 6.](../figures/01-04-argv.svg "One typed word became two. The program sees only the bottom row.")

**A word is a row of characters.** You can look at single ones with a second pair of brackets. For the word `copy`, `argv[1][0]` is `'c'` and `argv[1][3]` is `'y'`. After the last one comes a character with the value zero, written `'\0'`. It marks the end, so a loop over a word runs until it meets `'\0'`.

**Options are only words.** Nothing in C knows that `-n` is special. Your program compares the text itself with `strcmp` from Lesson 02 and decides what it means.

## 5. Trade-offs and misconceptions

Arguments are simple, and every language can pass them to every program. They are only text, though. A number arrives as the characters `4`, `1`, `2`, and you have to turn it into an `int`. Their total length also has a limit, about two million bytes on this Ubuntu.

- **"The program sees my quotes" is wrong.** The shell uses them up. Quotes arrive only if you quote the quotes, as in `"it's"`.
- **Reading `argv[1]` without checking `argc` is a mistake.** If nobody gave a word, `argv[1]` is a special value called NULL that means "no text here", and printing or comparing it can crash. Compare `argc` first.
- **Names may start with `-`.** A file called `-n` looks like an option to most tools. The path `./-n` avoids this, and many tools stop looking for options after the word `--`.
- **Order is your decision.** Whether options may stand after other words differs from tool to tool. Say so in the tool's description.

**Limit.** This describes Linux. On Windows a program receives one long line and cuts it up by itself, so the same quotes can lead to different words there.

## 6. Knowledge Check

1. A folder contains `a.txt` and `b c.txt`. What is `argc` for `./args -v *.txt "" end`? Write down every element of `argv`.
2. Explain what went wrong with the file `march report.txt` in section 1. Could Tomas have noticed it inside the tool? Whose job is it to prevent it?
3. A tool starts with `if (strcmp(argv[1], "-h") == 0) help();`. It works in every test. Describe a perfectly normal use that crashes it, and add the missing check.

## 7. Micro-exercise

Write `longest.c`. It prints the longest word it was given, and it prints a message to standard error and returns 2 if it was given none. Count the characters yourself with a loop that stops at `'\0'`. Decide what happens when two words have the same length, and write your decision in a comment. A good answer shows runs with no word, with one word, with `""`, with a quoted pair of words, and with a tie.

## 8. Feedback and correction

Send your program and the five runs with `READY`. The instructor will give you a command line with a star and quotes in it and ask for `argc`. If you counted from 0 to `argc` including `argc`, find out what your loop read in the last round.
