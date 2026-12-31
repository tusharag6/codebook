---
sidebar_label: "01 · Patterns"
mdx:
  format: md
---

# Lesson 01 — What a pattern says

> **Chapter 08** · **Phase 1** · **Estimated time**: 20 min

## 1. Too many answers

The computer with the address `10.0.0.1` behaves strangely. Ines asks for all lines about it, and Tomas types what seems obvious:

```text
$ grep '10.0.0.1' log
10.0.0.1 ok
10.0.0.10 ok
10.0.0.1 failed
110.0.0.1 ok
10x0y0z1
```

Two lines belong to the computer. The other three do not, and one of them is not even an address. `grep` has made no mistake. Tomas has asked a different question from the one he had in his head.

## 2. Why a language for text

Searching for a fixed word is easy. But most questions are not about one word: "lines that end with `failed`", "`door`, then a number, then `open`", "everything that is not empty". You could write a C program for each question. Or there is one program, and the question itself is written in a small language.

This language is called **regular expressions**, and a text in it is a **pattern**. You have probably used it in JavaScript, between two `/`. `grep`, `sed`, editors, databases and web servers understand it too. In this Chapter you build the program that reads it.

## 3. Five signs

Your language is small. All that is not in this table is a normal letter and means itself:

| Sign | Meaning |
| --- | --- |
| `.` | Exactly one letter, whichever it is |
| `x*` | The letter `x` as often as you like, also **not at all** |
| `^` at the start | The start of the text |
| `$` at the end | The end of the text |
| `\.` | The letter after `\` means itself, here a dot |

So `.*` means "any number of any letters", and that is anything, even nothing.

A pattern consists of **items** in a row. An item is one letter, one `.` or one letter with `\`, each with or without a star. For `do*r$` they are: `d`, then `o*`, then `r`, and the end.

**A pattern is searched, not compared.** `grep 'door'` prints each line in which `door` occurs somewhere. If the whole line must fit, you need both anchors: `^door$`. In JavaScript, `/door/.test(line)` does the same.

With this, Tomas's question can be repaired step by step. The dots must be dots, the address must begin at the start of the line, and something must end it:

```text
$ grep '10\.0\.0\.1' log
10.0.0.1 ok
10.0.0.10 ok
10.0.0.1 failed
110.0.0.1 ok
$ grep '^10\.0\.0\.1 ' log
10.0.0.1 ok
10.0.0.1 failed
```

![Two patterns above the line 110.0.0.1 ok. Without an anchor the pattern fits in the middle of the line. With the anchor the first item already fails at the second letter.](../figures/08-01-pattern.svg "Without the anchor, the pattern may lie anywhere in the line.")

## 4. Two languages that look alike

You know a `*` already, from the shell: `rm *.txt`. That is **another language**, and it is read by another program.

| | Shell pattern | Regular expression |
| --- | --- | --- |
| Who reads it | The shell, **before** the program starts | `grep` |
| Compared with | Names in the folder | Lines of text |
| `*` | Any number of any letters | The item before it, any number of times |
| "Anything" | `*` | `.*` |
| Must it fit completely? | Yes | No, only with `^` and `$` |

What happens if you forget the quotes? In this folder there is a file `door.txt`, and in `list` there are the lines `doooor`, `door.txt` and `dr`:

```text
$ echo grep do* list
grep door.txt list
$ grep do* list
door.txt
$ grep 'do*' list
doooor
door.txt
dr
```

`echo` shows what `grep` really gets. The shell has replaced `do*` by the name of a file. In a folder without such a file, the same command gives another result. **So put a pattern into single quotes, always.**

Look at the third command too: why does `dr` fit `do*`? Because "as often as you like" contains zero. `do*` is found in every line that has a `d`.

## 5. Trade-offs and misconceptions

- **"`*` means anything."** Only in the shell. In a pattern, `*` alone means nothing. It needs an item before it. At the start, where there is none, `grep` takes it as a normal letter.
- **"It printed the right lines, so the pattern is right."** Also look at lines that must **not** fit. With `grep -v` you see the rest.
- **"The more exact the pattern, the better."** A pattern for each valid email address is longer than this page, and still wrong. Often a rough search and a second check in a normal program are easier to read.
- **For a fixed text you need no pattern.** `grep -F '10.0.0.1'` takes all signs as normal letters. If the text comes from a user, that is what you want.

**Every tool speaks a dialect.** In plain `grep`, `+`, `?`, `|` and brackets `( )` are normal letters. With `grep -E` they have a meaning: `x+` is "at least once" and `x?` is "once or not at all". JavaScript has many more signs. Your five are the same nearly everywhere.

**Limit.** Your matcher works with bytes. The letter `ü` has two bytes in UTF-8, so in your language `.` fits only half of it. The real `grep` can do it properly, depending on the setting of your language.

## 6. Knowledge Check

1. Write a pattern for each: lines that are empty; lines that end with a dot; lines that contain `door`, and later in the same line `failed`.
2. Which of these texts does `^ab*c` fit: `ac`, `abbbcd`, `abab`, `xac`? Name for one of the others the item at which it fails.
3. A script contains `grep error* messages`. It has worked for months. Since this morning it finds nothing, although nobody changed the script or the lines. Explain what could have happened, and give the repair.

## 7. Micro-exercise

Use `/usr/share/common-licenses/GPL-3`, a long text on your computer. First write down the pattern, then predict roughly how many lines it finds, then count with `grep -c`: lines that begin with a space; lines that end with a comma; lines that have `free` and then `software`; lines with a dot somewhere; lines without any small `e`. For the last one there are two ways. A good answer is a table with pattern, prediction and result, and for one line of it the reason why you were wrong.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will give you a pattern and three lines, and you mark which part of the line belongs to which item. If you said that `do*` needs an `o`, read the word "also" in the table of section 3 again.
