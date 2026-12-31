---
sidebar_label: "05 · Manuals and exit codes"
mdx:
  format: md
---

# Lesson 05 — Did it work? Ask the machine

> **Chapter 00** · **Phase 1** · **Estimated time**: 20 min

## 1. The backup that never was

A small script runs every night at Harborline. It copies a customer's files and then writes `backup finished` into a log. In March the customer needs a file back. There is no copy. The disk for backups had been full for eleven weeks. On each of those nights the copy failed, and the next line still wrote `backup finished`.

## 2. Why is the text not enough?

A person can read `No space left on device` and understand it. A script cannot, and the wording may change with the next version or with the language of the computer. Programs need an answer that another program can test: yes or no.

The second problem that night was different. Nobody on the team knew what the copy tool reports when it fails, and nobody looked it up. The answer was already on the server.

## 3. A number at the end

Every program hands one number back when it ends. This is its **exit code**, also called exit status.

- `0` means success.
- Any other number, up to 255, means that something was not as asked. Each tool decides what its numbers mean.

There is one way to succeed and many ways to fail, so success gets the single value. The shell keeps the last code in `$?`:

```text
$ true
$ echo $?
0
$ cat nosuch.txt
cat: nosuch.txt: No such file or directory
$ echo $?
1
```

Read `$?` at once. The next command replaces it, and `echo` is a command too.

You rarely print the code. You let the shell decide with it:

- `A && B` runs B only if A succeeded.
- `A || B` runs B only if A failed.
- `A ; B` runs B in any case. This is what the backup script did.

`if` tests a command in the same way. Everything between `then` and `fi` runs only on success:

```text
if grep -q refused door.txt
then
    echo "somebody was refused"
fi
```

`-q` means quiet: `grep` prints nothing, and only its exit code counts.

## 4. Look it up in the manual

What does `grep` return when it finds nothing? Do not guess, and do not search the web. Your computer carries a manual for the exact version you have. Type `man grep`. It opens in `less`, so **/** searches and **q** quits.

A page always has the same parts. These four matter most:

| Part | Answers |
| --- | --- |
| NAME | What is this, in one line? |
| SYNOPSIS | What may I type? `[ ]` marks optional parts, `...` means "one or more" |
| DESCRIPTION, OPTIONS | What does each option do? |
| EXIT STATUS | Which number comes back? Not every page has this part |

For `grep` the last part says: 0 if a line was selected, 1 if no lines were selected, 2 if an error occurred. Check it on the file from Lesson 03:

```text
$ grep -q refused door.txt ; echo $?
0
$ grep -q thief door.txt ; echo $?
1
$ grep -q refused nosuch.txt ; echo $?
grep: nosuch.txt: No such file or directory
2
```

So 1 is not a crash. It is the honest answer "nothing found", and 2 means "I could not look".

![Two versions of the backup script side by side. In the first, copy fails with exit code 1, the semicolon ignores it and the log says backup finished. In the second, copy fails with exit code 1, the double ampersand sees it, echo does not run and the log has no such line.](../figures/00-05-exit-code.svg "Same failure, same number. Only the second script looks at it.")

**Sections.** The manual has numbered sections. Section 1 holds commands, 2 holds requests to the kernel, the core of the system that the next Lesson introduces, and 3 holds functions for C programs. Some names appear twice: `man 1 printf` is the command, and `man 3 printf` is the C function you meet in the next Chapter. If you do not know the name, `man -k 'copy files'` searches all the one-line descriptions.

## 5. Trade-offs and misconceptions

Manual pages are complete and exact, and they are written for looking things up. They seldom teach. When you start with a tool, `--help` gives a shorter list, and a tutorial gives the reason behind it. When you want to know what an option does in **your** version, the manual wins against any website.

- **"Exit code 1 means it crashed" is wrong.** It means what the tool's manual says. For `grep` it is a normal answer.
- **A pipeline reports only its last command.** `false | true` gives 0. If the first tool in `grep … | sort` fails, the code still says success. In `bash` and `zsh` you can change that with `set -o pipefail`.
- **Zero proves little by itself.** The program *says* it succeeded. A copy tool can return 0 after copying the wrong folder.
- **A script returns the code of its last command,** unless it ends with `exit` and a number.

## 6. Knowledge Check

1. A script runs `pack-photos ; rm -r photos` every Sunday. Rewrite the line so that a failed packing never costs the photos, and so that `send-alert` runs when packing fails. Then check your line: what happens in it if packing succeeds and `rm` fails?
2. Somebody tests a log with `grep -q ERROR app.txt || echo "all good"`. Name the two different situations in which this prints `all good`. Which of them is dangerous?
3. `grep -c ERROR app.txt | sort` runs, and `app.txt` does not exist. What is the value of `$?` afterwards, and why?

## 7. Micro-exercise

Use only `man` and your terminal, no website. Find out how `sort` can (a) ignore upper and lower case, (b) sort by the second field, and (c) only check whether a file is already sorted, without printing it. For (c), test a sorted and an unsorted file and write down both exit codes. A good answer names the options, the words you searched for in the page, and a use for (c) in a script.

## 8. Feedback and correction

Send your findings and answers with `READY`. The instructor will name a tool you have not used and ask you to find one of its exit codes. If you answered question 2 with only one situation, read the three results in section 4 again.
