---
sidebar_label: "02 · States"
mdx:
  format: md
---

# Lesson 02 — Killed three times, and still there

> **Chapter 13** · **Phase 1** · **Estimated time**: 20 min

## 1. A process that does not want to go

A backup on `web-03` hangs. Tomas ends it, and then looks at the list:

```text
$ kill -9 499
$ kill -9 499
$ kill -9 499
$ ps -o pid,ppid,s,args -p 499
    PID    PPID S COMMAND
    499     498 Z [sleep] <defunct>
```

Three times SIGKILL, which nobody can refuse, and process 499 is still in the list. "It is stronger than the kernel," writes Tomas. "It is dead," answers Ines. "Read the letter."

## 2. Waiting is the normal case

`web-03` has a few processors and over a hundred processes. How can that work? Because nearly all of them do nothing. A shell waits for a key. A server waits for a request. `tee` waits for its pipe. In one count on a quiet computer, 27 of 28 processes were asleep, and the only running one was `ps` itself, which was counting (**measured result**).

So the first question about a process is not "how fast is it?" but **"what is it doing, and if it waits, for what?"**

## 3. One letter

The kernel gives each process a **state**. `ps` shows it in the column `S`:

| Letter | State | What it means for you |
| --- | --- | --- |
| `R` | Running, or ready to run | It uses a processor, or stands in the line for one |
| `S` | Sleeping | It waits for something: a key, data, a time. A signal wakes it up. |
| `D` | Sleeping, not interruptible | It waits inside the kernel, mostly for a disk. Signals have to wait. |
| `T` | Stopped | Somebody sent SIGSTOP. It continues at SIGCONT. |
| `Z` | Zombie | It has ended. Only its exit code is still there. |
| `I` | Idle | A worker of the kernel with nothing to do |

**`S` and `D` look similar and are not.** Take a process that waits in `read` for a key. When a signal arrives, the kernel can break off the call. That is the `EINTR` of Chapter 06. Some work must not be broken off in the middle, for example filling a piece of memory from the disk. In that time the process is in `D`, and even SIGKILL can have an effect only afterwards. Normally that takes a few thousandths of a second. If the disk or a network drive no longer answers, it can last for ever.

**`Z` is not a waiting process at all.** Chapter 10 introduced it: the process has ended, its memory and files are given back, and the kernel keeps one line until the parent asks with `wait`. You cannot kill it, because nothing is left to be killed.

![Five states with arrows between them. Running and sleeping change places when a process waits and when the awaited thing arrives. Not interruptible works the same way, but only for the kernel. SIGSTOP leads to stopped and SIGCONT back. From running, an end leads to zombie, and wait by the parent removes the line.](../figures/13-02-states.svg "Only what runs can react to a signal. A zombie has no way back.")

## 4. Three processes, three letters

`sleep 1000` was started, and its line in `/proc` was read at once, a moment later, and after `kill -STOP`:

```text
483 (sleep) D 469 …      it is just being loaded from the disk
483 (sleep) S 469 …      it waits for the time to pass
483 (sleep) T 469 …      somebody stopped it
```

The first line was luck: reading the program from the disk takes only a moment.

Now the backup. Its parent, 498, was a program that had started `sleep` and then turned to other work, without `wait`. So 499 is a zombie, and the thing to look at is **498**. Either it asks for the exit code after all, or it ends. In that case PID 1 takes over the zombie, asks, and the line disappears.

For each letter there is a next question:

| You see | Ask next |
| --- | --- |
| `R` for minutes | Is this work, or an endless loop? Lesson 04 measures it. |
| `S` | Normal. Is it waiting for the right thing? Look into its `fd`. |
| `D` for minutes | Which disk or network drive does it use, and does that answer? |
| `T` | Who stopped it? Often it was Ctrl+Z in a forgotten terminal. |
| `Z` | Who is the parent, and why does it not ask? |

## 5. Trade-offs and misconceptions

The kernel could make every waiting interruptible. Then no process would ever be stuck. But each program would have to expect that a `write` to a normal file ends in the middle because of a signal. Nearly no program checks for that, and files would be damaged. So `D` is a protection that costs something in bad moments. Since 2008 there is a compromise: in many places the kernel lets a **deadly** signal through even in `D`, because a process that dies cannot misunderstand anything any more.

- **"`S` means it hangs" is wrong.** `S` is the healthy state of a server without visitors.
- **"`R` means it is on a processor" is only half true.** With 12 processors and 40 processes in `R`, 28 are standing in line.
- **A few zombies are harmless.** They use no memory of their own and no time. Ten thousand of them are a sign of a parent with a bug, and in the end the numbers for new processes run out.
- **`kill -9` is not the solution for `D`.** The signal is noted. It works when the waiting ends, and not before. Repair the disk.

**Limit.** The letter is a photo of one moment. A process that changes between `R` and `D` a hundred times per second shows you one of the two, by chance. Look several times before you decide.

## 6. Knowledge Check

1. Order these five from "leave it alone" to "look at it now", with a reason each: 1 process in `D` in one look; the same process in `D` in ten looks over a minute; 300 in `S`; 1 in `Z`; 1 in `T` that should answer the visitors of a shop.
2. A tool has three children and never calls `wait`. The first child has ended, the second waits for its pipe, the third calculates. Which letter does each one show? What changes when the tool itself ends?
3. Tomas sends SIGTERM to a process in state `T`, and nothing happens. Then he sends SIGCONT, and it ends at once. Explain the order of events.

## 7. Micro-exercise

Make four letters yourself. Start `sleep 500 &` and look at it with `ps -o pid,s,args -p PID`. Stop it with `kill -STOP` and look again, then let it go on with `kill -CONT`. For `R`, start `yes > /dev/null &`. For `Z`, use `(sleep 1 & exec sleep 20) &` and look after two seconds with `ps -eo pid,ppid,s,args | grep defunct`. Write your predicted letter before each look. A good answer is a table with prediction and result, the PID of the zombie's parent, and an explanation why the zombie disappears after 20 seconds. End `yes` with `kill`.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will show you a list with ten processes and ask which two you would look at first. If you wrote "kill the zombie", say what SIGKILL does to a process, and which of these things is still left to do.
