---
sidebar_label: "03 · Interrupted calls"
mdx:
  format: md
---

# Lesson 03 — It stops as soon as somebody visits

> **Chapter 12** · **Phase 1** · **Estimated time**: 30 min

## 1. The desk that will not close

`desk` reads the names of visitors from a pipe and prints a badge for each. In the evening it shall close. Tomas has learned his lesson: the handler only sets the flag `stop`, and the loop is `while (!stop)`. Ada has been here. Then he sends `SIGTERM`:

```text
badge for Ada
$ kill 36829
$ ps -o pid,stat,args -p 36829
    PID STAT COMMAND
  36829 S+   ./desk
```

Nothing. He waits. Next morning Bela comes in, and only now:

```text
badge for Bela
closing the desk
```

## 2. A flag wakes nobody

The handler did run, at once. It set `stop` to 1. But the program does not look at `stop`. It sleeps in `read`, and it will look when `read` returns. That is when a visitor comes.

So the signal also has to get the program out of its sleep.

## 3. Broken off, or started again

You know the answer from Chapter 06, where it was an annoyance: a call that waits can end with -1 and `errno == EINTR`, "interrupted". It happens when a signal handler has run during the wait. Now you need it.

But you can choose, for each signal, in `sa_flags`:

| `sa_flags` | After the handler, a waiting `read`, `write` or `waitpid` |
| --- | --- |
| `SA_RESTART` | is started again by the kernel. The program notices nothing. |
| `0` | returns -1 with `EINTR`. The program can look at its flag. |

Tomas had copied `SA_RESTART`. With 0 he gets:

```text
badge for Ada
read: Interrupted system call
closing the desk
```

`SA_RESTART` is right when the signal is no reason to stop waiting, as in Lesson 02. Take 0 when it is one. Then **every** waiting call in your program needs an answer for `EINTR`. And do not rely on `SA_RESTART` everywhere: `sleep`, `poll` and some others always return early.

**There is still a gap.** Look at the loop once more:

```text
while (!stop)          the flag is 0, go on
                       ← SIGTERM arrives here: stop = 1
    read(…)            sleeps
```

The handler ran before `read` had begun, so there was no call to break off. The program sleeps with the flag set. The gap is about a millionth of a second long. You will not find it in a test. On a thousand servers, somebody finds it.

A second look does not help. There is always a moment after the last look.

## 4. Hold the signal back

A signal that you have **blocked** is not delivered. It stays pending until you unblock it. `sigprocmask` changes the set of blocked signals:

```c
sigset_t set, old;
sigemptyset(&set);
sigaddset(&set, SIGTERM);
sigprocmask(SIG_BLOCK, &set, &old);   // old: what was blocked before
```

Now nothing can happen between the look and the sleep. But a program that sleeps with a blocked `SIGTERM` is deaf. You need one call that unblocks **and** falls asleep, in a single step, with nothing in between. There are several:

| Call | Sleeps until |
| --- | --- |
| `sigsuspend(&old)` | a handler has run. While it sleeps, only the signals in `old` are blocked. |
| `ppoll(…, &old)` | data can be read, or a time is over, or a handler has run |
| `sigtimedwait(&set, NULL, &time)` | one of the **blocked** signals in `set` is pending, or the time is over |

The last one needs no handler. It takes the signal away and returns its number, and -1 with `EAGAIN` when the time is over.

This fits well to `SIGCHLD`, which the kernel sends to the parent when a child ends. With it, a parent can wait for "my child has ended, or two seconds are over, or somebody wants me to stop", all in one place.

![Two time lines. Above: the program looks at the flag, the signal sets it in the gap, and the program sleeps on. Below: the signal is blocked during the look, stays pending, and is delivered in the moment when the program falls asleep, so it wakes at once.](../figures/12-03-gap.svg "Same moment, same signal. Below, the kernel holds it until somebody can be woken.")

**Pending is one bit, not a list.** A test program blocked `SIGUSR1`, sent it to itself five times and then unblocked it:

```text
while blocked: 0
after: 1
```

Five signals became one. So after a `SIGCHLD` you know that **at least one** child has ended. Ask with `waitpid` and `WNOHANG` until nobody is left.

## 5. Trade-offs and misconceptions

- **"I set the flag, so the program will stop."** It will stop at its next look. Ask for each waiting call who breaks it off.
- **"Call `read` with a timeout and look every second."** This works, and the gap then costs at most one second. But the program wakes up 86,400 times a day for nothing.
- **The set of blocked signals is inherited.** It survives `fork` and also `exec`. A program that you start is then deaf to this signal, and its author does not know. So put `old` back in the child before `exec`. For ignored signals it is the same. Handlers do not survive `exec`, because their code is gone: these signals get their default action again.
- **Blocked is not ignored.** An ignored signal is thrown away. A blocked one comes later.
- **While a handler runs, its own signal is blocked.** `sa_mask` can add other signals.

**Limit.** All this is for a program with one path through its code. With several threads (Chapter 21), a signal goes to one of them, and you do not know which. Often one thread then waits for all signals.

## 6. Knowledge Check

1. `desk` uses `sa_flags = 0`, and the handler for `SIGUSR1` still only sets a flag, `asked`. The loop treats -1 from `read` like the end of the input. What does the user see after a `SIGUSR1`? Correct it in one sentence.
2. A server of the company is asked to stop once a day. The gap is 1 microsecond long, and the program passes it 100 times per second. What is the chance that one stop falls into the gap? How often does that happen per year on 1,000 servers? Mark it as a theoretical estimate.
3. A program blocks `SIGCHLD`, starts four children, and then calls `sigtimedwait` once. Meanwhile three of them have ended. How many answers does it get at the next calls? What must it do after the first one so that no zombie remains?

## 7. Micro-exercise

A program prints badges and waits for names with `sigsuspend(&old)`. `SIGUSR1`, "a name is there", is blocked at all other times. Its handler sets `news = 1`. The loop is: look at `news`; if it is 1, set it to 0 and print all names that are there; otherwise call `sigsuspend(&old)`. Write a table with one line per step and the columns: what the program does, `news`, blocked, pending. Let one signal arrive while the program prints, and two more directly after the look at `news`. Then change one thing: the signal is not blocked. Mark the first line in which the two tables differ. A good answer has both tables, shows in which line two signals become one, and says which name would wait, and for how long.

## 8. Feedback and correction

Send your tables and answers with `READY`. The instructor will put a signal between two of your lines and ask when it is delivered. If your repair of the gap was "look at the flag once more", put the signal behind the second look.
