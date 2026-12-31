---
sidebar_label: "05 · Stopping well"
mdx:
  format: md
---

# Lesson 05 — Five seconds were not enough

> **Chapter 12** · **Phase 1** · **Estimated time**: 25 min

## 1. The restart

`badger` gets a new version. The script for it was written by somebody in a hurry: send `SIGTERM`, wait 5 seconds, send `SIGKILL`, start the new one. 42 visitors have just asked for a badge. The result:

```text
Killed
$ ./badger
badger: badger.lock exists, is it running already?
$ wc -l printed
23 printed
$ cat names
cat: names: No such file or directory
```

23 badges are printed, 2 of them before the `SIGTERM`. The list with the other 19 is gone. And the new version does not even start.

## 2. Whose fault is it?

`badger` had a handler and did what its author wanted: on `SIGTERM`, print everything that is still open, then tidy up and end. A badge takes 0.25 seconds:

```text
40 badges × 0.25 s = 10 s needed
                      5 s given
```

The script had never asked how long it takes. The program had never asked how much time it gets. Each part is reasonable, and together they lose 19 visitors.

## 3. Stopping is an agreement

Whoever stops a program does it in two steps: **politely** with `SIGTERM`, and after a while **firmly** with `SIGKILL`. The time in between is the **grace period**. You find it everywhere, with different numbers:

| Who stops | Grace period by default |
| --- | ---: |
| `docker stop`, for programs in containers (Chapter 28) | 10 s |
| Kubernetes, a system that runs programs on many servers | 30 s |
| `timeout -k 5 60 job` | 5 s, as you wrote it |

For the program this means: after `SIGTERM` the clock is running. It should do five things, in this order:

1. **Take nothing new.** Otherwise it never comes to an end.
2. **Finish the current piece, or write down that it is not finished.** Choose what surely fits into the time.
3. **Remove what the next start would stumble over**: temporary files, a lock file.
4. **Stop your own children**, and wait for them.
5. **End in a way that the parent understands.**

For step 5, a program that was stopped by a signal should also **end by this signal**. Then its parent sees 143 and not a 0 that sounds like "all badges printed". For that you put the default action back and send the signal to yourself:

```c
signal(SIGTERM, SIG_DFL);
raise(SIGTERM);
```

## 4. The same stop, once more

In the second version, `badger` stops after the current badge. It writes the names that are left into the file `names`, removes `badger.lock` and ends by `SIGTERM`:

```text
$ kill $!; wait $!; echo $?
143
$ wc -l printed names
  2 printed
 40 names
 42 total
```

It needed 9 milliseconds, a **measured result**. The next start found the 40 names, printed them and three new ones, and nobody was missing: 2 + 40 + 3 = 45.

![Two time lines of 10 seconds. Above, the first version prints on until SIGKILL at 5 seconds and loses the rest. Below, the second version saves the open names right after SIGTERM and has ended long before.](../figures/12-05-grace.svg "The first version needs the whole width. It gets half of it.")

**And if `SIGKILL` comes all the same?** Then no line of your program runs any more. The kernel still does its part:

| The kernel cleans up | Stays behind |
| --- | --- |
| The memory | Files, also half-written and temporary ones |
| Open descriptors, also pipes and connections | A lock file such as `badger.lock` |
| Locks on open files, made with `flock` | Child processes. They run on. |
| | The settings of a terminal (Chapter 14) |

The **start** of your program has to cope with the right column. A power failure is a `SIGKILL` for everybody, and nobody sends a `SIGTERM` before it.

`badger.lock` is a typical mistake of this kind. The file says "somebody was here". It does not say "somebody is here". A lock with `flock` belongs to an open file. It disappears when no process has this file open any more, whatever the reason was.

## 5. Trade-offs and misconceptions

- **"More grace is always better."** With 300 seconds, a hanging program holds up every update for 5 minutes. Too short loses work. Measure how long a normal stop takes and add a reserve.
- **"Finish everything" sounds careful and is often wrong.** "Save where you are" takes a short, known time. It only needs a start that can go on from there.
- **The second Ctrl+C.** Somebody who presses it twice is not willing to wait. Many programs tidy up at the first and end at once at the second.
- **`sleep 5` in the script waits too long or too short.** Better: ask again and again whether the program is still there, and go on as soon as it is gone.
- **After the waiting, the PID may belong to somebody else.** Once a parent has collected its child, the number is free again. Only the parent can be sure, because it is the one that collects. For everybody else, a pause of 5 seconds between two `kill` is a small risk.
- **A shell script in between can swallow the signal.** If a script starts your program and gets the `SIGTERM`, your program hears nothing. `exec` in the last line of the script lets your program take its place.

**Limit.** A tidy stop is for the normal day. It is not what makes data safe. If a file must be complete after every stop, also after a `SIGKILL`, it has to be written in a way that is right at every moment. Chapters 26 and 27 are about that.

## 6. Knowledge Check

1. A program takes uploads of photos. An upload takes up to 40 seconds, the grace period is 30 seconds, and nobody may change it. What does the program do with uploads that are running when `SIGTERM` comes? Give your rule for an upload that began 5 seconds ago and for one that began 38 seconds ago.
2. After a `SIGKILL`, which of these things need care at the next start, and why: 200 MB of memory, `report.tmp` with half a report, a connection to the database, a child `sort` that works on a large file, a line `state=running` in a status file?
3. A night job is `badger && mail-the-boss "all printed"`. The old `badger` calls `exit(0)` at the end of its handler's work. What happens at a restart in the middle of the night? What changes with the two lines from section 3?

## 7. Micro-exercise

Decide and defend. For each of three programs, choose what it does after `SIGTERM` (finish, save or give up), the grace period, and what its start has to check: a) a program that converts a video for 50 minutes and writes one large file, b) a door controller that has just opened a door which must be locked again after 4 seconds, c) a service that answers 200 requests per second, each in 30 milliseconds. A good answer has a table with these three columns, one calculation per row, and for each row the sentence "and if `SIGKILL` comes anyway, then …". At one of the three, `SIGKILL` can cause real harm outside of the computer. Say which one, and what must not depend on the program there.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will shorten one of your grace periods to a third, and you say what is lost. If your answer to a problem was "then we wait longer", look for the smallest step that makes it safe to stop now.
