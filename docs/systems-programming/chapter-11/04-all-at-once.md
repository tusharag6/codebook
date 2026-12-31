---
sidebar_label: "04 · All at once"
mdx:
  format: md
---

# Lesson 04 — Twenty bytes every night

> **Chapter 11** · **Phase 1** · **Estimated time**: 25 min

## 1. "ok", for three weeks

Each night a script on `web-03`, called `night`, saves the list of cards:

```text
export-cards | gzip > cards.gz && echo ok
```

The log says `ok`, every night. Then Ines needs the list. `cards.gz` has 20 bytes. Unpacked, it has 0. The files of the last three weeks look the same. That is when somebody renamed `export-cards`:

```text
night: line 2: export-cards: command not found
ok
```

The first line went into a mail that nobody reads. But why does the second one say `ok`?

## 2. Who speaks for a pipeline?

With `&&`, the shell asks for one code, and a pipeline has two programs. `export-cards` could not be started, which means 127. `gzip` got an empty input, pressed it together correctly, and returned 0. Twenty bytes is what `gzip` needs to say "nothing in here". Both codes are true, and only one can be passed on.

To see which one, you must first know what a shell does with a pipeline.

## 3. Start all, then wait for all

The shell makes a pipe between each two neighbours, starts **every** program, and only then begins to wait. Nobody waits for the program before to finish:

```text
$ time sleep 1 | sleep 1 | sleep 1
1.0 s
```

This is a **measured result**: three programs with one second each, at the same time. In fact there is no other way. If the shell waited for the first program before it started the second, everything above 64 KB would stop as in Lesson 02.

From this follow the rules that you see from outside:

- **The order of the starts is not promised.** A later program can be running before an earlier one.
- **The next command comes when all have ended**, not only the last one.
- **The code of the pipeline is the code of its last program**, even if another one ended later. That is an agreement, written down in the standard POSIX.

So `ok` speaks for `gzip` alone. In `bash` you can ask for the others:

```text
$ false | gzip > cards.gz
$ echo "${PIPESTATUS[*]}"
1 0
```

`PIPESTATUS` holds the codes of the last pipeline, from left to right. With `set -o pipefail`, the pipeline itself fails if one of its programs fails: it then has the code of the last one that was not 0. The night job needs that line at its top.

## 4. A writer whose reader has left

There is one more thing that can happen when all run at once: the **reader** ends first. `seq` wants to print 100,000 numbers, and `head` needs only one:

```text
$ seq 100000 | head -n 1
1
$ echo "${PIPESTATUS[*]}"
141 0
```

`head` was satisfied after one line and ended. Its reading end was the only one, and the kernel closed it. Now `seq` calls `write` for a pipe that nobody will ever read. To let it sleep would be pointless. So the kernel sends it a signal with the name **`SIGPIPE`**, and a program that has not prepared for it is ended by it. Its number is 13. You know from Chapter 10 how a shell reports that:

```text
128 + 13 = 141
```

![Time lines of the shell and the two programs. The shell starts seq and head, then waits. seq writes. head reads, prints 1 and ends. At its next write seq gets SIGPIPE and ends. After both have ended, the shell goes on.](../figures/11-04-timeline.svg "The end moves from right to left: first the reader is gone, then the writer.")

This is no accident but a good invention. `yes` prints `y` for ever, and still `yes | head -n 1` ends at once. The end travels backwards through a long pipeline, from program to program. For that, nobody else may hold the reading end. If the shell keeps a copy open, the pipe has a reader that never reads, and `yes` sleeps for ever as soon as the pipe is full.

## 5. Trade-offs and misconceptions

- **`pipefail` can be too strict.** `seq 100000 | head -n 1` did exactly what was wanted, and with `pipefail` it has the code 141. Decide for each pipeline which failures count.
- **Changes inside a pipeline are lost.** In `bash`, every part of a pipeline is a child, also a builtin. `cd / | cat` changes the folder of a process that ends right afterwards. After `echo 5 | read n`, the variable `n` is empty.
- **`sort old | uniq > old` destroys `old`.** All parts start at the same time, and the shell opens `old` for the last one and empties it, perhaps before `sort` has read a byte.
- **More programs are not always faster.** They can work at the same time on different processors, but the slowest one sets the speed. And some have to see everything first: `sort` prints nothing before its input has ended.
- **Some programs ignore `SIGPIPE`.** Then `write` returns -1 with `EPIPE`, and you see a message like `Broken pipe`. It is no danger. It says that a reader left before the writer was done.

A program that writes to a pipe and never looks at the result of `write` could run on for ever without a reader. The signal protects you from such programs. Chapter 12 explains signals in full.

**Limit.** The code tells whether a program was content, not whether the data are right. If `export-cards` had written half of the list and returned 0, no option of the shell would notice. A file for a bad day needs a check of its own: a size, a number of lines, or the attempt to read it back.

## 6. Knowledge Check

1. Three programs work through a large file. Alone they need 10 s, 4 s and 1 s of computing, and each passes its result on in small pieces. The computer has 4 processors. How long does it take with files in between, one after the other? How long about with pipes? Which programs spend time asleep, and at which end of their pipes? Mark this as a theoretical estimate.
2. A script begins with `set -o pipefail`. It runs `grep soup menu | sort | head -n 3`, and there is no soup today. Which code does the pipeline have, and is that a failure? Remember what `grep` returns if it finds nothing.
3. Predict `yes | sleep 5`: how long does it take, what does `yes` do in the second second, and which two codes stand in `PIPESTATUS`?

## 7. Micro-exercise

Write a script `save` that repairs the night job. It gets the name of the target as `$1`, and it uses `seq 20000` in the place of `export-cards`. It must not say `ok` if any part fails, and the good file of yesterday must survive a bad night. Then test it with three bad nights: a program that does not exist, a program that writes 10 lines and returns 1, and one that returns 0 without writing anything. A good answer has the script, the three outputs, the state of the old file after each, and one sentence that says which of the three no code can show.

## 8. Feedback and correction

Send your script and answers with `READY`. The instructor will give you four codes from a pipeline and ask what the user sees, with and without `pipefail`. If your answer to question 1 was 15 seconds for both, look again at the time of the three `sleep` commands.
