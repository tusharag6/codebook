---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 13 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — files without a disk

- **[You can be a kernel hacker!](https://jvns.ca/blog/2014/09/18/you-can-be-a-kernel-hacker/)** — Julia Evans, 2014. **What happened.** The author started a small program, deleted its file, and got it back from `/proc`. **Why it matters here.** It is section 4 of the Lesson, done by somebody else. **Look for** "Reason 2", and name the file she reads.
- **[/proc](https://wizardzines.com/comics/proc/)** — Julia Evans. **What happened.** One page with drawings shows the most useful files of one process. **Why it matters here.** You can keep it beside your terminal. **Look for** one file that the Lesson did not mention, and read it for your own shell.

## Lesson 02 — states

- **[Uninterruptible Sleep](https://eklitzke.org/uninterruptible-sleep)** — Evan Klitzke, 2015. **What happened.** A company had moved its pictures to drives in the network. When such a drive stopped answering, one web server process after the other went into `D`, until nobody was left to answer visitors. **Why it matters here.** It shows how fast one silent disk can stop a whole service. **Look for** what kind of repair was possible, and what was not.
- **[TASK_KILLABLE](https://lwn.net/Articles/288056/)** — Jonathan Corbet, LWN, 2008. **What happened.** The kernel got a state between `S` and `D`. **Why it matters here.** It is the compromise from section 5. **Look for** the reason why a program cannot be harmed by a signal that kills it.
- **[Zombie Processes are Eating your Memory](https://randomascii.wordpress.com/2018/02/11/zombie-processes-are-eating-your-memory/)** — Bruce Dawson, 2018. **What happened.** A Windows computer was short of memory although no program used it. The author found 506,000 dead processes that another program still held on to. **Why it matters here.** It is the same idea under other rules. **Look for** how much memory each of them kept, and compare it with a zombie on Linux.

## Lesson 03 — hostile names

- **[Exploiting crash handlers: LPE on Ubuntu](https://alephsecurity.com/2021/02/16/apport-lpe/)** — Itai Greenhut, 2021. **What happened.** Ubuntu has a program that writes a report when another one crashes. It runs as root and reads `/proc`. The author gave a process a name with spaces, and in the end was root. **Why it matters here.** Three Lessons of this Chapter meet in one attack: the name, the start time, and the number used again. **Look for** the sentence that explains how column 22 became column 24.
- **[proc_pid_stat(5)](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html)** — Linux manual pages. **What happened.** The page lists every field with its number. **Why it matters here.** You need it open for Task 1. **Look for** field 2, and say what the page does not tell you about it.

## Lesson 04 — time and load

- **[Linux Load Averages: Solving the Mystery](https://www.brendangregg.com/blog/2017-08-08/linux-load-averages.html)** — Brendan Gregg, 2017. **What happened.** The author wanted to know why Linux counts `D` in the load. He searched in old mail, found the change from 1993, and wrote to the person who had made it. **Why it matters here.** A strange number in your tool has a reason and an author. **Look for** the answer that he got, and decide whether you agree with it.
- **[High System Load with Low CPU Utilization on Linux?](https://tanelpoder.com/posts/high-system-load-low-cpu-utilization-on-linux/)** — Tanel Poder, 2020. **What happened.** A server showed a load in the thousands and quiet processors. The author finds the reason with a few commands. **Why it matters here.** It is question 3 of the Lesson on a real computer. **Look for** the first `ps` line that he uses, and explain every letter in it.

## Lesson 05 — gone

- **[Toward race-free process signaling](https://lwn.net/Articles/773459/)** — Marta Rybczyńska, LWN, 2018. **What happened.** Kernel developers discussed how a program can send a signal without hitting a stranger. **Why it matters here.** It is the gap from the script in section 1. **Look for** the condition under which the wrong process is hit.
- **[execsnoop For Linux: See Short-Lived Processes](https://www.brendangregg.com/blog/2014-07-28/execsnoop-for-linux.html)** — Brendan Gregg, 2014. **What happened.** Something used processor time, and `top` showed nobody. The author built a tool that reports each new program. **Why it matters here.** It sees what your tools cannot see. **Look for** the difference between looking again and again, and being told.

## After the Tasks

- **[/proc/pid/stat parsing bugs](https://www.openwall.com/lists/oss-security/2022/12/21/6)** — Dmitry Vyukov, 2022. **What happened.** An engineer looked at public code that reads this file and listed well-known projects with the same mistake. **Why it matters here.** You have just written the correct version. **Look for** the second kind of damage he saw, besides wrong values.
- **[ps.c in ubase](https://git.suckless.org/ubase/file/ps.c.html)** — suckless. **What happened.** A group that likes small programs wrote a `ps` in less than 200 lines. **Why it matters here.** Yours has about the same size. **Look for** the place where it prints the brackets, and compare the condition with yours.
- **[ps.c in toybox](https://github.com/landley/toybox/blob/master/toys/posix/ps.c)** — Rob Landley and others. **What happened.** One file contains `ps`, `top` and `pgrep`. **Why it matters here.** Three tools share one reader, like yours. **Look for** the comment about embedded `)`.
