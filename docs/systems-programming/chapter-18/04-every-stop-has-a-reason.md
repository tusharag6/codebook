---
sidebar_label: "04 · Every stop has a reason"
mdx:
  format: md
---

# Lesson 04 — The signal that disappeared

> **Chapter 18** · **Phase 1** · **Estimated time**: 20 min

## 1. It does not listen any more

The door program reads its settings again when it gets the signal `SIGUSR1`. Then it starts `hi` in its own place, with `exec`. Without a tracer, the output is this:

```text
reading the settings again
door open
```

Tomas starts it under his tracer. The trace looks good. But the output of the program has only one line:

```text
door open
```

The signal was sent. No error appeared. The program has never heard of it.

## 2. A stop is a question

Chapter 12 said: the kernel delivers a signal to a process. For a tracee this has one more step. The kernel stops the tracee **before** the delivery and tells the tracer: "A signal has come for this program. What shall I do?"

The tracer answers with its next `ptrace` call. The last value of `PTRACE_CONT` and `PTRACE_SYSCALL` is the number of the signal that the tracee shall get. Tomas wrote `NULL` there, as in Lesson 01. That is 0, and 0 means: **none**. His tracer has thrown the signal away.

So he changes it. At every stop, he passes on the number that `WSTOPSIG` gives him. Now it is worse. The program prints nothing at all. It is dead, killed by signal 5. Nobody had sent a signal 5.

## 3. Four reasons to stop

The mistake is to treat every stop in the same way. A tracee stops for several reasons, and only one of them is a real signal:

1. **A border of a system call.** The kernel reports it as `SIGTRAP`, number 5. It is only a message for the tracer. Tomas passed it on, and it killed the program at its first call.
2. **The start of a new program with `exec`.** Without further agreement, this is a `SIGTRAP` too, and it looks like a real one. A tracer that keeps back only the borders passes this one on. The program then prints `reading the settings again` and dies at the `exec`.
3. **A signal for the program.** Somebody sent it, or the program made a mistake, as with `SIGSEGV`. This one belongs to the program.
4. **An event that you have ordered**, such as the birth of a child.

A signal 5 for three different things is a bad design from old times. `ptrace` can repair it. At the first stop, you order better labels with the job `PTRACE_SETOPTIONS`. The options stand in its last value, put together with `|`:

- **`PTRACE_O_TRACESYSGOOD`** adds 128 to the number at the border of a system call. `WSTOPSIG` is then 133, which is `SIGTRAP | 0x80`. No real signal has this number.
- **`PTRACE_O_TRACEEXEC`** turns the start of a new program into an event. An event leaves a number above the lower 16 bits of the status: `status >> 16` is not 0.

## 4. Reading the status

This is the whole run of the door program with both options, without the many lines for system calls. The numbers are a measured result, in base 16:

```text
stop    status     output of the program
1       0x0057f
66      0x00a7f
                   reading the settings again
72      0x4057f
                   door open
end     0x00300
```

The other stops all had the status `0x0857f`. The parts of the number are easy to see:

| Status | Above 16 bits | Middle byte | Last byte | Meaning |
| --- | --- | --- | --- | --- |
| `0x0857f` | 0 | `85`, 133 | `7f`: stopped | border of a system call |
| `0x00a7f` | 0 | `0a`, 10 | `7f`: stopped | signal 10, `SIGUSR1` |
| `0x4057f` | 4 | `05`, 5 | `7f`: stopped | event 4: a new program is in place |
| `0x00300` | 0 | `03`, 3 | `00`: ended | exit code 3 |

Stop 1 is `0x0057f`. It came before the options were set, so it has the old label.

![A signal travels from the sender to the kernel, and the tracee is stopped. The tracer is asked. If it answers with 10, the handler runs. If it answers with 0, the signal is gone and the program goes on as if nothing had happened.](../figures/18-04-pass-it-on.svg "The kernel asks the tracer first. An answer of 0 removes the signal.")

**An event inside of a call.** The event 4 comes between the entry and the exit of `execve`. A signal never comes there. The kernel first brings the call to its exit, and then reports the signal. This matters for a tracer that counts "entry, exit, entry, exit".

**An answer that no program sees.** If a signal arrives while the program waits in a call, the exit can show an answer such as -514. Numbers from 512 on are notes of the kernel to itself: "decide later whether this call is repeated". The program gets `EINTR` instead, or the call starts again, as you know from Chapter 12. Only a tracer sees the note.

## 5. Trade-offs and misconceptions

- **"A tracer only looks" is wrong.** It decides at every stop. A bad tracer changes the program that it shows. If an error appears only under your tracer, or only without it, suspect the tracer too.
- **Swallowing signals is sometimes wanted.** `gdb` can keep a signal back while you look at it. It is a tool for debugging, not for watching.
- **`SIGKILL` causes no stop.** It ends the tracee at once, and nobody asks the tracer. It only learns of the end.
- **"133 is a signal" is wrong.** If you pass on the number of a border, the `ptrace` call fails with `EIO`. The tracee then stays stopped, because nobody has let it go on.

**Limit.** Signals that pause a program, such as Ctrl+Z, need more. After the delivery there is a second stop, for the pause itself. It looks nearly the same. A simple tracer lets the program run on, although it should stand still. The real `strace` begins the watching with another job, `PTRACE_SEIZE`, to do this right.

## 6. Knowledge Check

1. A tracer has set both options and always passes on `WSTOPSIG(status)` if `status >> 16` is 0. At which stop does it fail first, and what do you see on the screen if it does not check the answer of `ptrace` and calls `waitpid` again?
2. `gdb` sets a trap in the program on purpose, and the program stops with a real `SIGTRAP`. How can your tracer tell this one from the border of a system call? What would happen without the first option?
3. Tomas's first version swallowed all signals. A program under it reads address 0. The kernel sends `SIGSEGV`, and the tracer answers 0. The program then repeats the same instruction. Describe what happens next.

## 7. Micro-exercise

Take these six status numbers: `0x0137f`, `0x0b7f`, `0x857f`, `0x1057f`, `0x000f`, `0x0100`. For each one write down first, by hand: has the program stopped or ended, for which reason, and which last value should the next `ptrace` get? Then write a program of about ten lines that puts the numbers through `WIFSTOPPED`, `WSTOPSIG`, `WIFEXITED`, `WEXITSTATUS`, `WIFSIGNALED`, `WTERMSIG` and `>> 16`, and compare. `kill -l 11` tells you the name of a number. A good answer is a table with your column and the column of the program, and a mark at each row where no `ptrace` call may follow at all.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will describe a program that behaves differently under a home-made tracer, and you name the stop that was answered wrongly. If you repaired section 1 with "always pass the number on", go through the four reasons and say for which of them this kills the program.
