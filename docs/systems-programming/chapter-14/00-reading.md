---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 14 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — the terminal is a device

- **[Entering text in the terminal is complicated](https://jvns.ca/blog/2024/07/08/readline/)** — Julia Evans, 2024. **What happened.** The author asked people what confuses them in the terminal, and found that it depends on the program whether the arrow keys work. **Why it matters here.** The simplest group of programs in her list uses only the line mode of the device. **Look for** a program that you know in each group.
- **[The TTY demystified](https://www.linusakesson.net/programming/tty/)** — Linus Åkesson, 2008. **What happened.** The author explains why the kernel still behaves as if a typewriter were connected to it. **Why it matters here.** It connects this Chapter with signals and process groups from Chapter 12. **Look for** the "line discipline", and find it in the figure of the Lesson.

## Lesson 02 — orders between the letters

- **[The sideband payload is passed unfiltered to the terminal](https://github.com/git/git/security/advisories/GHSA-7jjc-gg6m-3329)** — Git project, January 2025. **What happened.** When you clone a repository, the server can send messages. `git` printed them as they came. **Why it matters here.** It is the log of the Lesson in a tool that you use every day. **Look for** what an attacker could reach with it, and what the project suggested until a repair is ready.
- **[ANSI Terminal security in 2023 and finding 10 CVEs](https://dgl.cx/2023/09/ansi-terminal-security)** — David Leadbeater, 2023. **What happened.** A researcher tested terminal programs with strange sequences and reported ten errors. Some allowed foreign commands to run. **Why it matters here.** It shows why "it is only text" is wrong. Read the introduction and one case. **Look for** a sequence to which the terminal **answers**, and explain why this is dangerous.

## Lesson 03 — bytes of keys

- **[What is the escape-time option?](https://github.com/tmux/tmux/wiki/FAQ)** — tmux project, FAQ. **What happened.** `tmux` stands between your keyboard and your programs, and it has to guess what a single ESC means. **Why it matters here.** It is your decision from the Lesson, in two paragraphs. **Look for** the situation in which the makers think that a wait of 0 is fine.
- **[What happens when you press a key in your terminal?](https://jvns.ca/blog/2022/07/20/pseudoterminals/)** — Julia Evans, 2022. **What happened.** The author looked at every byte between a window and a shell. **Why it matters here.** You see both directions at once: keys and drawings. **Look for** what is sent when a command has ended and the prompt comes back.

## Lesson 04 — rows and columns

- **[Grapheme Clusters and Terminal Emulators](https://mitchellh.com/writing/grapheme-clusters-in-terminals)** — Mitchell Hashimoto, 2023. **What happened.** The author wrote a new terminal and showed one farmer emoji correctly. As a result, the cursor was in the wrong place in the shell. **Why it matters here.** It is the Limit of the Lesson: two programs must count in the same way. **Look for** the reason why the correct width was the wrong one.
- **[Terminal latency](https://danluu.com/term-latency/)** — Dan Luu. **What happened.** The author measured how long different terminals need from a key to the picture. **Why it matters here.** Your program is only one part of this time. **Look for** the difference between the median and the slowest keys, and why the average would hide it.

## Lesson 05 — giving it back

- **["Rules" that terminal programs follow](https://jvns.ca/blog/2024/11/26/terminal-rules/)** — Julia Evans, 2024. **What happened.** The author wrote down what programs do although nobody forces them, such as ending at `q` or Ctrl+C. **Why it matters here.** Your `less` follows several of these rules. **Look for** a rule that is really the work of the terminal device, and one that each program must build itself.
- **[Exorcising the Evil Alternate Screen](https://www.shallowsky.com/linux/noaltscreen.html)** — shallowsky.com. **What happened.** Somebody reads a manual page, ends the program, and the text they wanted to use is gone. The author shows how to switch the alternate screen off. **Why it matters here.** You decided that `less` shall leave the screen as it was. **Look for** the argument against your decision, and find a user at Harborline who would share it.

## After the Tasks

- **[Build Your Own Text Editor](https://viewsourcecode.org/snaptoken/kilo/)** — snaptoken. **What happened.** The authors divided a small editor of about 1,000 lines into steps that a beginner can follow. **Why it matters here.** It begins exactly where your `less` is finished. **Look for** how it separates Esc from an arrow, without `poll`.
- **[line.c](https://github.com/openbsd/src/blob/master/usr.bin/less/line.c)** — OpenBSD, `less`. **What happened.** This file builds one row of the screen from the text. **Why it matters here.** It has the same job as your `row_take`. **Look for** a kind of byte that it treats in another way than you do.
