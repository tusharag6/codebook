---
sidebar_label: "03 · End of file"
mdx:
  format: md
---

# Lesson 03 — Three lines, and no answer

> **Chapter 11** · **Phase 1** · **Estimated time**: 20 min

## 1. wc knows everything and says nothing

Tomas's next program counts new cards. It starts `wc -l` with a pipe as its input, writes three names into the pipe, closes it, waits, and prints `done`. It writes 12 bytes, so nothing can be full. It even waits only after writing. And still:

```text
$ ./count

```

Nothing. `wc` has received all three lines. Why does it not print a 3?

## 2. When is there nothing more?

`wc` cannot know that three lines are all. Perhaps a fourth one comes in a minute. It prints its number when `read` returns 0, and 0 means "the end". For a file, that is simple: the end is where the file stops. For a pipe, "empty at the moment" and "finished" look the same from outside. The kernel must tell them apart, and it has only one way to do it.

## 3. The end is a matter of counting

The kernel counts, for each pipe, how many open descriptors lead to its writing end, in **all** processes together. The rule for `read` on an empty pipe is this:

- at least one writing end is open somewhere: sleep, because something could still come;
- no writing end is open any more: return 0.

So the end of file is not a sign that somebody sends. It is the moment in which the last writing descriptor is closed. Whether its owner ever wanted to write does not matter.

Now count the descriptors in `count`:

1. `pipe` makes two: 3 for reading, 4 for writing.
2. `fork` copies the table. Parent and child each have 3 and 4. The pipe has **two** writing ends.
3. The child calls `dup2(3, 0)` and becomes `wc`. Its 3 and 4 stay open, because `execv` closes nothing.
4. The parent writes its 12 bytes and closes its 3 and 4. **One** writing end is left.

Who has it? The kernel can tell you. This is the table of the hanging `wc`, shortened:

```text
$ ls -l /proc/50872/fd
lr-x------  0 -> pipe:[146827]
lr-x------  3 -> pipe:[146827]
l-wx------  4 -> pipe:[146827]
```

`146827` is the number of the pipe. The letters in front say what the descriptor may do: `r` for reading, `w` for writing. Number 4 may write, and it belongs to `wc` itself. **`wc` waits for the end of a pipe whose last writer is `wc`.**

![The pipe in the middle, the parent on the left, wc on the right. The parent's writing end is closed. An orange arrow goes from wc's own number 4 back to the writing side of the pipe, and number 0 of wc reads from it.](../figures/11-03-writers.svg "As long as one arrow leads into the pipe, there is no end of file.")

## 4. Two ways to let go

**Close it yourself.** After `fork`, each process closes the ends that it does not need. In the child that is one line before `execv`: `close(ends[1])`. With it the program answers:

```text
$ ./count
3
done
```

The rule is easy to remember and easy to break. With two pipes there are four descriptors, and each new child inherits all that are open at that moment. The usual advice: open each pipe as late as possible, and close each end as soon as its user has been started.

**Let `execve` do it.** A descriptor can carry a mark that says "close me when another program is started". The mark is called **close-on-exec**. You set it when you open: `open(path, O_RDONLY | O_CLOEXEC)`, and for a pipe `pipe2(ends, O_CLOEXEC)`. For `pipe2`, write `#define _GNU_SOURCE` above the first `#include`.

Then the program that is started gets nothing by accident. And how does it get anything on purpose? A copy made by `dup2` does not have the mark. After `dup2(ends[0], 0)`, number 0 stays open, and 3 and 4 disappear.

The mark works at `execve`, and only there. A child that never starts another program keeps everything, and so does the parent. There you still have to call `close`.

## 5. Trade-offs and misconceptions

The rule has a strength: nobody has to announce the end. If a writer crashes, the kernel closes its descriptors, and the reader sees the end as usual. That is also a weakness. The reader cannot tell a finished writer from one that crashed in the middle.

**A program can hold a pipe for a very long time without knowing it.** `x=$(command)` puts the output of a command into a variable, and `bash` reads it through a pipe. This command says `ready` at once and leaves another one running on the side, as programs do that start a service:

```text
$ time x=$(echo ready; sleep 3 &)
3.0 s
$ time x=$(echo ready; sleep 3 > /dev/null &)
0.0 s
```

In the first line, `sleep` has inherited the writing end as its number 1. It never writes a letter, but `bash` has to wait until it ends. In the second line, its 1 leads elsewhere. A service that runs for a year would hold the script for a year.

- **"I have closed it" is only true for your own table.** Every `fork` since `pipe` has made more copies.
- **"The program that hangs is the one with the bug" is often wrong.** `wc` hangs, and Tomas's code forgot the `close`. List the holders with `/proc`, and look for a `w`.
- **A forgotten reading end does damage as well.** Then a writer that nobody listens to does not learn about it. Lesson 04 shows what should happen there.
- **Leaks are also a question of safety.** An open file with secrets, or a waiting network connection, goes to every child that you start. Since version 3.4, Python marks its new descriptors close-on-exec by itself for this reason.

**Limit.** The mark must be set in the same call that opens. If you first call `open` and then set the mark with a second call, another thread can call `fork` in between. Threads come in Chapter 21. Until then, take the flags above.

## 6. Knowledge Check

1. A shell runs `a | b | c` and makes both pipes **before** the first `fork`. How many descriptors for pipes does `b` have right after its `fork`? Which two does it need? It calls `dup2` twice. How many calls of `close` does it need after that? Nothing is marked close-on-exec.
2. In the same shell, all children do their work correctly. But the shell itself forgets to close the writing end of the **second** pipe and then waits for its children. Which of the three programs ends, and which one does not?
3. Invented listings: `wc` (71) has `0 -> pipe:[900]` with `r`. `sort` (70) has already ended. `backup` (65) has `5 -> pipe:[900]` with `w`, and `mail` (66) has `5 -> pipe:[900]` with `r`. Why does `wc` not answer? Which one process would you look at, and why not the other?

## 7. Micro-exercise

Build `count` with the mistake. Find the PID of the hanging `wc` in a second window with `ps`, and look at its table in `/proc`. Then repair the child. Now make the opposite mistake: leave out the `close(ends[1])` in the **parent**, and predict which process has the extra arrow this time. A good answer is a table with three rows, for the first version, the repaired one and the last one. Each row has the holders of the writing end by name and number, and whether `wc` answers. Stop a hanging program with Ctrl+C.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will draw a pipeline with three programs, leave one descriptor open, and ask who hangs. If you wrote that the writer "sends an end of file", say which system call that should be, and what happens if two processes hold the writing end.
