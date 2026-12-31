---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 10 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — processes

- **[What happens when you start a process on Linux?](https://jvns.ca/blog/2016/10/04/exec-will-eat-your-brain/)** — Julia Evans, 2016. **What happened.** The author learned how programs are started and drew the family tree of a process at each step. **Why it matters here.** It is the story of the next three Lessons on one page. **Look for** her list of what belongs to a process, and compare it with the one in the Lesson.
- **[environ(7)](https://man7.org/linux/man-pages/man7/environ.7.html)** — Linux manual pages. **What happened.** A page of section 7 explains an idea instead of a call. **Why it matters here.** Each process carries this list with it, and Lesson 05 needs it. **Look for** the variables that you have met without knowing it.

## Lesson 02 — fork

- **[fork(2)](https://man7.org/linux/man-pages/man2/fork.2.html)** — Linux manual pages. **What happened.** The page lists every point in which a child differs from its parent. **Why it matters here.** The list is short, and that is the message. **Look for** the four limits that can make `fork` fail.
- **[A fork() in the road](https://lwn.net/Articles/785430/)** — LWN, 2019. **What happened.** Researchers called `fork` a design mistake that should be taught as history. LWN quotes them. The readers disagree with each other below. **Why it matters here.** You see which problems of the call the experts argue about. **Look for** one comment that defends `fork`, and decide whether it convinces you.

## Lesson 03 — exec

- **[execve(2)](https://man7.org/linux/man-pages/man2/execve.2.html)** — Linux manual pages. **What happened.** This page says exactly what stays and what is lost. **Why it matters here.** It is the table of the Lesson in full. **Look for** the section "Interpreter scripts", and say which words a script gets.
- **[The Evolution of the Unix Time-sharing System](https://www.nokia.com/bell-labs/about/dennis-m-ritchie/hist.html)** — Dennis M. Ritchie, Bell Labs, 1979. **What happened.** One of the inventors tells how process control was built within a couple of days. **Why it matters here.** The two halves were not planned. They were the smallest change to what was there. **Look for** the number of lines that the first `fork` needed.

## Lesson 04 — wait

- **[What is advantage of Tini?](https://github.com/krallin/tini/issues/8)** — Tini, 2015. **What happened.** A user asked why containers with Jenkins start a tiny extra program first. The author answered with the story of the zombies. **Why it matters here.** The tiny program does the duty of the process 1 and little else. **Look for** the reason why Jenkins cannot simply repair its own code.
- **[wait(2)](https://man7.org/linux/man-pages/man2/wait.2.html)** — Linux manual pages. **What happened.** The notes describe what the kernel keeps of a dead child. **Why it matters here.** It is the official definition of the zombie. **Look for** a way for a parent to say in advance that it does not want to know.

## Lesson 05 — the shell

- **[Command PATH security in Go](https://go.dev/blog/path-security)** — The Go Blog, 2021. **What happened.** On Windows, a tool looked for its compiler in the current folder first. Downloaded code could bring its own "compiler", and it was run. **Why it matters here.** It is one line of your `find_program`. **Look for** the reason why the current folder stood in the list at all in 1979.
- **[Quick notes about the bash bug](https://lcamtuf.blogspot.com/2014/09/quick-notes-about-bash-bug-its-impact.html)** — Michał Zalewski, 2014. **What happened.** `bash` treated some environment variables as code. Web servers put texts from strangers into the environment, and then started `bash`. **Why it matters here.** A child gets the environment without asking for it. **Look for** the way from a web request to the variable.
- **[How to add a directory to your PATH](https://jvns.ca/blog/2025/02/13/how-to-add-a-directory-to-your-path/)** — Julia Evans, 2025. **What happened.** The author looked for complete instructions, found none, and wrote them. **Why it matters here.** You will need it for your own tools. **Look for** "it ran the wrong program", and the two ways out.

## After the Tasks

- **[Tutorial: Write a Shell in C](https://brennan.io/2015/01/16/write-a-shell-in-c/)** — Stephen Brennan, 2015. **What happened.** The author explains step by step how to build a small shell with the same three calls. **Why it matters here.** You can compare every step with yours. **Look for** what his version does with quotes.
- **[sh.c of xv6](https://github.com/mit-pdos/xv6-riscv/blob/riscv/user/sh.c)** — MIT, a teaching system. **What happened.** A complete shell with pipes fits into one file of about 500 lines. **Why it matters here.** It shows where Chapter 11 goes. **Look for** the place where `cd` is handled, and the comment above it.
