---
sidebar_label: "01 · Redirection"
mdx:
  format: md
---

# Lesson 01 — The report that stayed empty

> **Chapter 11** · **Phase 1** · **Estimated time**: 20 min

## 1. The time is on the screen

Tomas writes a program that starts `date` and keeps the result in a file. He opens the file first, as in Chapter 06, and then calls `execv`, as in Chapter 10:

```c
int file = open("report.txt", O_WRONLY | O_CREAT | O_TRUNC, 0666);
fprintf(stderr, "the file has the number %d\n", file);
execv("/usr/bin/date", words);
```

```text
$ ./report
the file has the number 3
17:51
$ wc -c report.txt
0 report.txt
```

The file is there and open. `date` ran. But the time went to the screen, and `report.txt` has 0 bytes.

## 2. Nobody told date about number 3

`date` has the open file. Descriptors stay open through `execv`, so number 3 leads to `report.txt` in the new program, too. `date` does not know that, and it does not ask. Its code writes to descriptor **1**, always.

There are thousands of such programs, and all of them write to 1 and read from 0. You could add an option for a file name to each of them. That would be thousands of changes. It is much less work to change **where the number 1 leads**, before the program begins.

## 3. Let a number lead to another place

A descriptor is a position in a table, and each place of the table leads to a note in the kernel. You know that from Chapter 06. One system call, from `<unistd.h>`, copies one place of the table onto another:

```c
dup2(file, 1);
close(file);
```

**`dup2(old, new)`** makes `new` lead to the same note as `old`. If `new` was open before, it is closed first. The answer is `new`, or -1 after a failure. Say it as a sentence: "1 shall lead to where `file` leads."

After `dup2`, two numbers lead to one note. That is why `close(file)` follows. The number 3 has done its job, and the note stays, because 1 still uses it.

With these two lines before `execv`, the same program gives this:

```text
$ ./report
the file has the number 3
$ cat report.txt
17:51
```

Changing the place that a standard descriptor leads to is called **redirection**. The three signs of the shell are three ways to open the file:

| Sign | Descriptor | How the file is opened |
| --- | ---: | --- |
| `< file` | 0 | for reading. It must exist. |
| `> file` | 1 | for writing. It is made, or emptied. |
| `>> file` | 1 | for writing at the end. It is made if it is missing. |

![The table of descriptors before and after dup2. Before, places 0, 1 and 2 lead to the terminal and place 3 leads to report.txt. After dup2 and close, place 1 leads to report.txt and place 3 is empty.](../figures/11-01-dup2.svg "The program is the same. Only the orange arrow has moved.")

**Where does a shell do that?** Not in itself. Otherwise its own 1 would lead to the file, and the output of all later commands with it. It does it in the child, after `fork` and before `execve`. In this gap the child still runs the code of the shell, but its table is already its own.

## 4. Watch bash, and then turn the order around

This is `bash` with the command `/bin/dash -c "echo hi" > report.txt`, seen with `strace -f` and cut down to the child:

```text
[pid 50818] openat(AT_FDCWD, "report.txt", O_WRONLY|O_CREAT|O_TRUNC, 0666) = 3
[pid 50818] dup2(3, 1)                  = 1
[pid 50818] close(3)                    = 0
[pid 50818] execve("/bin/dash", ["/bin/dash", "-c", "echo hi"], …) = 0
```

`dash` never sees the words `>` and `report.txt`. They are instructions for the shell.

**A command can have several redirections**, and the shell does them from left to right. The order matters as soon as one refers to another. `2>&1` means "2 shall lead to where 1 leads **now**", which is `dup2(1, 2)`. The little script `check` prints three lines, and the second one goes to standard error:

```text
$ ./check > all 2>&1        $ ./check 2>&1 > all
$ cat all                   door-08: no answer
door-07 open                $ cat all
door-08: no answer          door-07 open
door-09 open                door-09 open
```

On the left, 1 goes to the file first, and then 2 goes to the same place. On the right, 2 is copied while 1 still leads to the screen. Afterwards only 1 moves. 2 does not follow it, because it was a copy of the arrow, not a connection between the two numbers.

## 5. Trade-offs and misconceptions

Why not simply open the file twice? This is `./check > all 2> all`:

```text
$ cat all
door-08: no adoor-09 open
```

Now there are two notes with two positions. The first line, `door-07 open`, has 13 bytes. The error has 19 and was written over it, from the beginning. Then 1 went on at **its** position, byte 13, in the middle of the error. With `dup2` there is one note and one position, so each line stands behind the one before.

- **"The program writes into the file, so the program opens it" is wrong.** The shell opens it, in the child, with the rights of the user, before the program exists. If the file cannot be opened, the program never starts.
- **A failed command can still empty your file.** When the program begins, or turns out not to exist, the file has long been opened. The list that ate itself, in Chapter 06, is the same trap.
- **`dup2(1, file)` is the most common slip.** It lets the wrong number move. Nothing fails, and the text goes to the screen.
- **Programs notice more than you think.** They can ask with `isatty(1)` whether 1 is a terminal. That is why `ls` prints one name per line into a file, and why the buffer of Chapter 06 works differently there.

**Limit.** Redirection works for programs that use the descriptors they were given. A program can also open `/dev/tty`, the terminal itself. Password questions do that, and `>` does not catch them.

## 6. Knowledge Check

1. Tomas types `sudo echo "door-31" > /etc/doors`. Only root may write to this file, and `sudo` runs a command as root. The answer is still `Permission denied`. Who opened the file, and when?
2. Before `dup2` existed, shells wrote `close(1); open("report.txt", …);` and never looked at the result. Why did that work? Chapter 06 has the rule. Give one state of the descriptors in which it goes wrong for number 1.
3. Predict where each of the three lines goes: `./check 2> errors > list 2>&1`. What is in `errors` afterwards?

## 7. Micro-exercise

The folder `/proc/self/fd` shows a program its own table. Draw the table with arrows for each of these two commands first, and then run them: `ls -l /proc/self/fd > list 2>&1 < /dev/null` and `ls -l /proc/self/fd 2>&1 > list < /dev/null`. After each one, look at `list`. A good answer has two drawings with the numbers 0, 1 and 2, the two outputs, and for each difference one sentence that names the redirection responsible. Ignore the number that `ls` opened for the folder itself.

## 8. Feedback and correction

Send your drawings and answers with `READY`. The instructor will write three redirections in another order and ask for the table after each step. If you wrote that `2>&1` "connects" the two outputs, look again at the right half of the example in section 4.
