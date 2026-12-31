---
sidebar_label: "04 · Process groups"
mdx:
  format: md
---

# Lesson 04 — The script is dead, the badges go on

> **Chapter 12** · **Phase 1** · **Estimated time**: 25 min

## 1. The wrong half

For a meeting, a script prints badges for 300 guests. Its name is `meeting.sh`, and it only starts `badger`. The meeting is cancelled. Tomas looks up the PID of the script and ends it:

```text
    PID    PPID    PGID COMMAND
  47630   42118   42118 /bin/sh ./meeting.sh
  47636   47630   42118 ./badger
$ kill 47630
```

The script is gone, with the code 143. The printer goes on:

```text
    PID    PPID    PGID COMMAND
  47636   42117   42118 ./badger
```

`badger` has a new parent, as you know from Chapter 10, and no reason to stop. Yesterday Tomas had started the same script in his terminal and pressed Ctrl+C. Then both had ended. Why?

## 2. You think in lines, the kernel in processes

For you, `./meeting.sh` is one thing, and so is `sort names | uniq -c | head`. For the kernel, these are two processes and three. `kill` with a PID reaches exactly one of them.

Whoever presses Ctrl+C means the whole thing. So "everything that belongs to this line" needs a name.

## 3. Process groups, and one in the foreground

Each process belongs to a **process group**. It has a number, the PGID, which is the PID of its first member. A new process is born into the group of its parent. So a script and everything that it starts stay together, unless somebody changes it. Three facts explain the two results:

1. **`kill` with a negative number sends to a whole group.** `kill -- -42118` reaches every member, here also the program that had started `meeting.sh`. The `--` says that no more options follow. In C it is `kill(-group, SIGTERM)`.
2. **An interactive shell gives each line a group of its own.** All programs of a pipeline get the same one.
3. **A terminal remembers one group, the foreground process group.** When you press Ctrl+C, the terminal sends `SIGINT` to all members of this group, and to nobody else.

The shell itself is not in this group while your command runs. That is why it survives.

All other groups are in the **background**. They run as usual, but only the foreground may read from the terminal. Whoever tries it from the background gets `SIGTTIN`, "terminal input", and by default this stops them.

## 4. Look at the terminal

`ps` can show the PGID and the foreground group of the terminal, TPGID. Here a pipeline and the script were started with `&`, that is, in the background:

```text
$ sleep 30 | sleep 30 &
$ ./meeting.sh &
$ ps -o pid,ppid,pgid,tpgid,stat,args
    PID    PPID    PGID   TPGID STAT COMMAND
  47718   47716   47718   47746 Ss   bash
  47721   47718   47721   47746 S    sleep 30
  47722   47718   47721   47746 S    sleep 30
  47723   47718   47723   47746 S    /bin/sh ./meeting.sh
  47725   47723   47723   47746 S    ./badger
  47746   47718   47746   47746 R+   ps -o pid,ppid,pgid,tpgid,stat,args
```

There are four groups. The foreground is `ps` itself. In the column STAT, `+` means: in the foreground. Now `kill -- -47723` ends the script and `badger`, and nothing else.

![A terminal and four boxes for process groups: the shell, the two sleep, the script with badger, and ps. An arrow leads from the terminal to ps, the foreground group.](../figures/12-04-groups.svg "Ctrl+C follows the orange arrow. All other groups do not hear it.")

**What the shell does for this.** Three calls are enough:

| Call | Effect |
| --- | --- |
| `setpgid(pid, group)` | Puts the process `pid` into `group`. A 0 as `pid` means "myself", and a 0 as `group` means "a new group with this PID as its number". |
| `tcsetpgrp(0, group)` | Makes `group` the foreground of the terminal behind descriptor 0 |
| `getpgrp()` | Tells you your own group |

Two things are surprising:

- **Who calls `setpgid`, the shell or the child?** Both. Nobody knows who runs first after `fork`. If only the child does it, the shell may give the terminal to a group that does not exist yet. If only the shell does it, the child may already read from the terminal. Done twice, it does no harm. The same holds for `tcsetpgrp` in the foreground.
- **The shell has to take the terminal back** when the line has ended. At this moment the shell itself is in the background. A process that calls `tcsetpgrp` from there gets `SIGTTOU` and is stopped. So a shell ignores `SIGTTOU`. And as ignored signals are inherited, its children must get the default action back before `exec`.

## 5. Trade-offs and misconceptions

- **"Ctrl+C ends the program."** It sends a signal to a group. Each member decides, and one that has a handler may go on.
- **"The child of a dead parent dies too."** No. Whoever wants to end a family must say so.
- **A script has no groups for its lines.** Only an interactive shell does this. In a script everything stays in one group, so that a single Ctrl+C ends the script and its current program together.
- **A program can leave its group on purpose.** Then `kill` to the old group misses it. Chapter 28 shows a stronger fence, the control group.
- **Ctrl+Z sends `SIGTSTP`** in the same way. The program is stopped, and `bash` offers `fg` and `bg` to let it go on in front or behind. In a shell without these two commands, nobody could wake the program.

**When the window closes**, `SIGHUP` goes to the shell, and `bash` passes it on to all its groups. So a long job ends when your connection breaks. `nohup` starts a program that ignores this signal.

**Limit.** Groups stand in a larger box, the **session**: all groups of one terminal. A process can only join a group in its own session. A server program that `systemd` has started has no terminal, and no Ctrl+C reaches it.

## 6. Knowledge Check

1. In a new terminal, `bash` has the PID 500. You start `sort big | uniq -c &`, which gets 510 and 511, and then `./report.sh`, which gets 520 and has started `sort` with 521. Write down the PGID of each process. You press Ctrl+C. Who gets the signal, and what runs on?
2. Tomas writes his own shell. It gives each command a group of its own, and he has forgotten `tcsetpgrp`. What happens when he starts `cat` and types a word? What does Ctrl+C do?
3. A script on `web-03` starts three helpers and then wants to end all of them with `kill -- -$$`. `$$` is its own PID, and the script was started from an interactive `bash`. Which four processes get the signal? What changes if another script has started it?

## 7. Micro-exercise

Write a script `family.sh` that starts `sleep 200 &`, then `sleep 201 &`, and then `sleep 202`. Start it in a terminal and look at it from a second one with `ps -e -o pid,ppid,pgid,tpgid,stat,args | grep '[s]leep 20'`. Predict before each step what will be left, then do it: end only the script with its PID; start it again and end the group; start it again and press Ctrl+C. The third one may surprise you: a script shell starts programs with `&` so that they ignore `SIGINT`. A good answer has three predictions and three lists of what was left, and it names the group in each. Clean up the leftovers by PID.

## 8. Feedback and correction

Send your lists and answers with `READY`. The instructor will draw a tree with groups and ask who hears a Ctrl+C. If you sorted by parent and child, look at the column PGID again: that is the only one the terminal cares about.
