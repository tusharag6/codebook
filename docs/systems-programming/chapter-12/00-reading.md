---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 12 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — signals

- **[Controlling nginx](https://nginx.org/en/docs/control.html)** — nginx documentation. **What happened.** One program gives a meaning of its own to seven signals. **Why it matters here.** It is the program that Tomas had seen. **Look for** what happens after `HUP` if the new settings contain a mistake.
- **[Should you be scared of Unix signals?](https://jvns.ca/blog/2016/06/13/should-you-be-scared-of-signals/)** — Julia Evans, 2016. **What happened.** The author was afraid of signals, asked other people which programs they trust use them, and collected the answers. **Why it matters here.** It is a tour of everything in this Chapter in ten minutes. **Look for** the program that wants a signal every 2 milliseconds. You build something related in Chapter 20.

## Lesson 02 — handlers

- **[OpenSSH 9.8 release notes](https://www.openssh.com/txt/release-9.8)** — the OpenSSH project, 2024. **What happened.** One function too many in a handler made it possible to take over a server without a password. **Why it matters here.** It is the mistake of Lesson 02, in one of the most carefully written programs of the world. **Look for** how long the attack took on average, and calculate how many tries this means if each one needs 120 seconds and 100 can run at once.
- **[signal-safety(7)](https://man7.org/linux/man-pages/man7/signal-safety.7.html)** — Linux manual pages. **What happened.** The page explains the danger with `printf` and then lists what is allowed. **Why it matters here.** Before you write a handler, this is the page to open. **Look for** the two ways to stay safe that it offers. You have used the first one.

## Lesson 03 — interrupted calls

- **[The new pselect() system call](https://lwn.net/Articles/176911/)** — Michael Kerrisk, LWN, 2006. **What happened.** Programs that waited for data and for signals had a gap, and for many years they used a trick with a pipe. Then the kernel got a call for it. **Why it matters here.** It is the drawing of Lesson 03 with code. **Look for** how the trick with the pipe works, and why no byte can get lost in it.
- **[PEP 475 – Retry system calls failing with EINTR](https://peps.python.org/pep-0475/)** — Charles-François Natali and Victor Stinner, 2014. **What happened.** Python programs crashed now and then because nobody had thought of `EINTR`. The language took over the repeating. **Why it matters here.** They had to decide between your two rows, `SA_RESTART` and 0, for everybody at once. **Look for** "Use Case 2", and how a program can still be stopped.
- **[signalfd is useless](https://ldpreload.com/blog/signalfd-is-useless)** — Geoffrey Thomas. **What happened.** Linux got a way to read signals from a descriptor, and the author explains which problems it does not solve. **Why it matters here.** It shows what a child inherits from you. **Look for** the part about `SIGCHLD`, and compare it with "pending is one bit".

## Lesson 04 — groups

- **[Why Your Dockerized Application Isn't Receiving Signals](https://hynek.me/articles/docker-signals/)** — Hynek Schlawack, 2017. **What happened.** The author names four traps between `docker stop` and a program, and had stepped into three of them. **Why it matters here.** Two of them are the script from section 1. **Look for** the word that repairs a script in one line.
- **[Introducing dumb-init](https://engineeringblog.yelp.com/2016/01/dumb-init-an-init-for-docker.html)** — Chris K., Yelp, 2016. **What happened.** Tests in containers could not be stopped with Ctrl+C, and the company wrote a small program that passes signals on. **Why it matters here.** Its work is close to rules 5 and 7 of your `timeout`. **Look for** what is special about the process 1.

## Lesson 05 — stopping well

- **[Shutting Down the Server](https://www.postgresql.org/docs/current/server-shutdown.html)** — PostgreSQL documentation. **What happened.** A database offers three kinds of stop, and gives each one its own signal. **Why it matters here.** "Finish everything", "save" and "give up" are all there. **Look for** which of the three can take for ever, and what the page says about `SIGKILL`.
- **[Redis signal handling](https://redis.io/docs/latest/operate/oss_and_stack/reference/signals/)** — Redis documentation. **What happened.** The page lists step by step what the server does after `SIGTERM`. **Why it matters here.** Compare it with the five steps of the Lesson. **Look for** the case in which the server refuses to stop, and ask what the grace period then does.
- **[Proper handling of SIGINT/SIGQUIT](https://www.cons.org/cracauer/sigint.html)** — Martin Cracauer. **What happened.** People pressed Ctrl+C in a script with 300 files, and had to press it 300 times. The author looked for the guilty one. **Why it matters here.** It explains why "end by the same signal" is more than good manners. **Look for** the three behaviours of a shell and the one that the author recommends.

## After the Tasks

- **[timeout.c](https://github.com/openbsd/src/blob/master/usr.bin/timeout/timeout.c)** — OpenBSD. **What happened.** The same tool as yours, in about 300 lines. **Why it matters here.** It decided for another waiting call than you, perhaps. **Look for** how it learns that the child has ended.
- **[Launching Jobs](https://sourceware.org/glibc/manual/latest/html_node/Launching-Jobs.html)** — the GNU C Library manual. **What happened.** The manual builds a whole shell with job control, step by step. **Why it matters here.** You can compare your `sh.c` line by line. **Look for** the reason why `setpgid` is called twice.
