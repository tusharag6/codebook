---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 11 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — redirection

- **[dup(2)](https://man7.org/linux/man-pages/man2/dup.2.html)** — Linux manual pages. **What happened.** One page describes three calls that all copy a place in the table. **Why it matters here.** It says exactly what both numbers share afterwards. **Look for** the reason why `dup2` is better than `close` followed by `dup`.
- **[BashPitfalls](https://mywiki.wooledge.org/BashPitfalls)** — Greg's Wiki. **What happened.** Users of `bash` collected more than 60 lines that look right and are not. **Why it matters here.** Entry 13 reads and writes one file in one line, and several others are about the order of redirections. **Look for** one line that you would have written yourself.

## Lesson 02 — pipes

- **[Prophetic Petroglyphs](https://www.nokia.com/bell-labs/about/dennis-m-ritchie/mdmpipe.html)** — Dennis Ritchie, Bell Labs. **What happened.** On a wall hung a page from 1964, in which Doug McIlroy wished for programs that can be connected like a garden hose. Pipes came to Unix eight years later. **Why it matters here.** The idea was older than the system that made it famous. **Look for** the first of the four points.
- **[subprocess](https://docs.python.org/3/library/subprocess.html)** — Python documentation. **What happened.** The manual warns that `wait` can block for ever together with pipes. **Why it matters here.** It is the deadlock of `ask`, in a language that many people use. **Look for** the note under `Popen.wait`, and explain it with the number 65,536.
- **[Why pipes sometimes get "stuck": buffering](https://jvns.ca/blog/2024/11/29/why-pipes-get-stuck-buffering/)** — Julia Evans, 2024. **What happened.** `tail -f log | grep a | grep b` showed nothing, although the lines were there. **Why it matters here.** The pipe was innocent. The text had not reached it. **Look for** the option that makes `grep` hand over its lines sooner.

## Lesson 03 — the end of file

- **[PEP 446 – Make newly created file descriptors non-inheritable](https://peps.python.org/pep-0446/)** — Victor Stinner, 2013. **What happened.** Descriptors that children got by accident caused hanging programs, blocked ports and security holes. Python changed its default. **Why it matters here.** It lists real projects with the mistake of `count`. **Look for** two examples in which the effect was not a hanging program.
- **[os/exec: consider changing Wait](https://github.com/golang/go/issues/23019)** — Go project, 2017. **What happened.** A program in Go waited for a child that had already ended. A grandchild still held the pipe. **Why it matters here.** It is `sleep 3 &` from section 5 in another language. **Look for** an argument **against** changing the library.

## Lesson 04 — all at once

- **[A Very Subtle Bug](https://blog.nelhage.com/2010/02/a-very-subtle-bug/)** — Nelson Elhage, 2010. **What happened.** A Python program that started `tar` failed now and then with `Broken pipe`. The same command in a shell never did. **Why it matters here.** The whole chain consists of things that you know now, plus one from Chapter 12. **Look for** the thing that `gzip` had inherited.
- **[Don't fear SIGPIPE!](https://www.pixelbeat.org/programming/sigpipe_handling.html)** — Pádraig Brady, 2015. **What happened.** The author collected programs that treat the signal wrongly, and explains what it is good for. **Why it matters here.** It defends the 141 of Lesson 04. **Look for** the paragraph about `pipefail`, and compare it with your answer about `grep soup`.
- **[I set variables in a loop that's in a pipeline](https://mywiki.wooledge.org/BashFAQ/024)** — Greg's Wiki. **What happened.** People count lines in a pipeline, and the counter is 0 afterwards. **Why it matters here.** It is the guest counter of Chapter 10 again. **Look for** a way without a pipe.

## After the Tasks

- **[How fast are Linux pipes anyway?](https://mazzo.li/posts/fast-pipes.html)** — Francesco Mazzoli, 2022. **What happened.** The author made a test program for pipes twenty times faster, step by step. **Why it matters here.** The first part shows how the kernel stores the bytes. **Look for** his first number, and compare it with your Experiment.
- **[The Dirty Pipe Vulnerability](https://dirtypipe.cm4all.com/)** — Max Kellermann, 2022. **What happened.** A customer complained about a log file that could not be unpacked. Months later it turned out that any user could write into files that were only readable for them. **Why it matters here.** The fault was one forgotten value in the code for pipes. **Look for** the moment when he stopped blaming his own program.
- **[More shell, less egg](https://leancrew.com/all-this/2011/12/more-shell-less-egg/)** — Dr. Drang, 2011. **What happened.** A famous computer scientist needed ten pages for a program. The inventor of pipes answered with six commands. **Why it matters here.** You can type the six commands into your own shell. **Look for** what the short version needs that others had built before.
- **[sh.c of xv6](https://github.com/mit-pdos/xv6-riscv/blob/riscv/user/sh.c)** — MIT, a teaching system. **What happened.** A complete shell with pipes fits into about 500 lines. **Why it matters here.** It builds a long pipeline in another way than most: a command that starts a pipe can contain another one. **Look for** the six calls that close `p[0]` or `p[1]`. For each, say what would hang without it, if anything.
