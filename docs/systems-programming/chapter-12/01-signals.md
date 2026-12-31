---
sidebar_label: "01 · Signals"
mdx:
  format: md
---

# Lesson 01 — He only asked it to read a list

> **Chapter 12** · **Phase 1** · **Estimated time**: 20 min

## 1. Hangup

On `web-03` runs `badger`, a program that prints badges for visitors. Today it needs another list of printers. Tomas has seen how Ines does this with `nginx`, the web server: she types `kill -HUP` and the PID, and `nginx` reads its settings again without stopping. So Tomas does the same for `badger`. In its window he sees:

```text
$ ./badger > /dev/null
Hangup                     ./badger > /dev/null
$ echo $?
129
```

`badger` is gone, and no visitor gets a badge. "But it worked for `nginx`," says Tomas.

## 2. How do you talk to a program that is not listening?

`badger` reads no keys. It is busy with a printer. Still you must be able to tell it something from outside: end, wait, or read your settings again.

This way must work at every moment and for every program, also if its author never thought of it. So somebody has to decide what happens when the program has prepared nothing. That is the kernel.

## 3. A number, and what follows from it

A **signal** is a short message to a process. It consists of a number, without text or data. You have already met two: `SIGPIPE`, number 13, in Chapter 11, and the signal that ends a program after a forbidden address, 11.

The command `kill` sends a signal to a PID. Despite its name, it sends any signal you ask for, and `SIGTERM` if you name none. `kill -l` prints all the names. In commands, you may leave out the `SIG`.

For each signal, the kernel has a **default action**. It is used if the program has prepared nothing:

| Signal | Number | Meant as | Default action |
| --- | ---: | --- | --- |
| `SIGHUP` | 1 | The terminal is gone | End |
| `SIGINT` | 2 | Ctrl+C | End |
| `SIGQUIT` | 3 | Ctrl+\\ | End, and keep a copy of the memory for a debugger |
| `SIGKILL` | 9 | End at once | End, **always** |
| `SIGUSR1` | 10 | Whatever the program wants | End |
| `SIGSEGV` | 11 | Forbidden address | End, with a copy of the memory |
| `SIGPIPE` | 13 | Nobody reads this pipe | End |
| `SIGTERM` | 15 | Please end | End |
| `SIGCHLD` | 17 | One of your children has ended | Nothing |
| `SIGCONT` | 18 | Go on | Go on, if it was stopped |
| `SIGSTOP` | 19 | Pause | Stop, **always** |
| `SIGTSTP` | 20 | Ctrl+Z | Stop |

The numbers are those of Linux on usual computers. Use the names.

A program can prepare something else for a signal. It can **ignore** it, or it can name a function that shall run, a **signal handler**. The author of `nginx` wrote such a function for `SIGHUP`: read the settings again. The author of `badger` wrote none. The next Lesson builds one.

For two signals, nothing can be prepared: **`SIGKILL` and `SIGSTOP`**. Without them, nobody could get rid of a program that ignores everything.

## 4. Watch a stopped program

"End" and "stop" are different things. A stopped program still exists, with its memory and its files. It gets no processor. In `ps` it has the letter `T`, and Lesson 04 explains the `+`:

```text
$ kill -STOP 36252
$ ps -o pid,stat,args -p 36252
    PID STAT COMMAND
  36252 T+   ./badger
$ kill -TERM 36252
$ ps -o pid,stat,args -p 36252
    PID STAT COMMAND
  36252 T+   ./badger
$ kill -CONT 36252
$ ps -o pid,stat,args -p 36252
    PID STAT COMMAND
```

`SIGTERM` had arrived, and nothing happened. A signal is handled when the program runs again. Until then it is **pending**: noted, and not yet delivered. `SIGCONT` woke the program, and then the note took effect. Only `SIGKILL` does not wait for that.

![A signal arrives. If it is KILL or STOP, the kernel acts. Otherwise the kernel looks at what the program has prepared: nothing leads to the default action, ignore leads to nothing, and a signal handler runs a function of the program.](../figures/12-01-ways.svg "badger took the orange way, and nginx takes the blue one.")

**What the shell reports.** `waitpid` tells the parent which signal ended the child (Chapter 10), and the shell makes 128 plus this number out of it:

```text
SIGHUP   128 +  1 = 129
SIGINT   128 +  2 = 130
SIGKILL  128 +  9 = 137
SIGTERM  128 + 15 = 143
```

If you find a 137 in a log, somebody did not ask politely, or the kernel ran out of memory.

## 5. Trade-offs and misconceptions

- **"`kill -9` is the proper way, because it always works."** It works because the program is not asked. It cannot save or remove anything. Use `SIGTERM` first. Lesson 05 is about the time in between.
- **"The signal says what the program must do."** It is only a number. `SIGHUP` once meant that a telephone line was cut. Programs without a terminal had no use for it, and many chose it for "read your settings again". That is only a habit. Read the manual of the program first.
- **"`kill` reported no error, so the program has ended."** It only says that the signal was sent.
- **A normal user reaches only their own processes.** For the others, `kill` says `Operation not permitted`.

**Why only a number?** It can be noted in one bit. A longer message would need storage, and a program that takes the time to read it. For data, use a pipe or a file.

**Limit.** The process 1 is protected, and signals for which it has prepared nothing are not delivered to it. And a program that waits deep inside the kernel, for example for a broken disk, does not even end at `SIGKILL` before this wait is over. Chapter 13 shows how to see that.

## 6. Knowledge Check

1. In a log you find the codes 143, 137, 139 and 1. What has probably happened to each program? In which case is it certain that no line of the program ran after the signal?
2. Tomas wants to know whether `badger` is still alive. He sends `SIGUSR1`, "because it means nothing". What does he learn, and what has he done? What happens if he takes `SIGCHLD` instead?
3. The new version of `badger` ignores `SIGHUP`, `SIGINT` and `SIGTERM`, "so that nobody can stop it by accident". Name two ways in which it can still be stopped or ended. What do the people on call lose through this version?

## 7. Micro-exercise

Start `sleep 100 &` seven times, one after the other, and send each one another signal: `TERM`, `INT`, `KILL`, `USR1`, `CHLD`, `WINCH`, `STOP`. `kill -WINCH $!` reaches the last program that you started with `&`. Write down before each one: does it end, does it stop, or does nothing happen? Then look with `ps -o pid,stat,args` and, if it has ended, at the code with `wait $!; echo $?`. A good answer is a table with prediction, result and code, and the calculation for each code above 128. Wake up the stopped one before you end it. `WINCH` is not in the table above. Find its default action with `man 7 signal`.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will name a signal and a state of the program, and you say what happens and when. If you wrote that `kill` ends programs, say what it does in the one line where nothing happened.
