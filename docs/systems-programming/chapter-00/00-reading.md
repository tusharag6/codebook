---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 00 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — the command line

- **[What happens when you press a key in your terminal?](https://jvns.ca/blog/2022/07/20/pseudoterminals/)** — Julia Evans, 2022. **What happened.** The author built a small terminal in a browser and printed every byte that went in and out. **Why it matters here.** It shows that the terminal and the shell are two programs that only exchange text. **Look for** what is sent when you press the Delete key.
- **[Introduction to the Shell](https://missing.csail.mit.edu/2026/course-shell/)** — MIT, 2026. **What happened.** Teachers at MIT noticed that students learn algorithms but nobody shows them their daily tools, so they made a course. **Why it matters here.** It covers this Chapter in one lecture, at a faster pace. **Look for** what the teachers say about quotes.

## Lesson 02 — files and paths

- **[Postmortem of database outage of January 31](https://about.gitlab.com/blog/postmortem-of-database-outage-of-january-31/)** — GitLab, 2017. **What happened.** Late at night an engineer wiped a database folder, believing it was the one on the spare server. It was the live one. The engineer noticed and stopped it, but about 300 GB were already gone. **Why it matters here.** It is section 1 of the Lesson in real life. **Look for** how many ways of restoring the data turned out not to work.
- **[Moved ~/.local/share/steam. Ran steam. It deleted everything](https://github.com/ValveSoftware/steam-for-linux/issues/3671)** — Valve's issue tracker, 2015. **What happened.** A start script deleted `"$STEAMROOT/"*`. When the variable was empty, that meant `/*`. **Why it matters here.** An absolute path with a missing piece is still a valid path. **Look for** the check that people suggest in the comments.

## Lesson 03 — big files

- **[why GNU grep is fast](https://lists.freebsd.org/pipermail/freebsd-current/2010-August/019310.html)** — Mike Haertel, FreeBSD mailing list, 2010. **What happened.** People argued about why one `grep` was much faster than another, and its original author explained. **Why it matters here.** The tool you just used avoids looking at every byte. **Look for** why it does not cut its input into lines first.
- **[Logs](https://12factor.net/logs)** — The Twelve-Factor App, Heroku, 2017. **What happened.** A hosting company saw thousands of applications handle their logs badly and wrote down a simple rule. **Why it matters here.** It treats a log as a stream of lines, just as these tools do. **Look for** what a program should *not* do with its own log.

## Lesson 04 — pipes

- **[Command-line Tools can be 235x Faster than your Hadoop Cluster](https://adamdrake.com/command-line-tools-can-be-235x-faster-than-your-hadoop-cluster.html)** — Adam Drake, 2014. **What happened.** Somebody counted chess results with a cluster of 7 machines in 26 minutes. A pipeline on one laptop needed 12 seconds. **Why it matters here.** The tools in a pipeline run at the same time. **Look for** the first version of the pipeline, which uses only tools from this Lesson, and how it was made faster.
- **[More shell, less egg](https://leancrew.com/all-this/2011/12/more-shell-less-egg/)** — Dr. Drang, 2011. **What happened.** A famous computer scientist wrote ten pages of code to find the most frequent words in a text. The inventor of pipes answered with six commands. **Why it matters here.** You know three of the six already. **Look for** the argument for the long program, because there is one.

## Lesson 05 — manuals and exit codes

- **[Setting exit codes for actions](https://docs.github.com/en/actions/how-tos/create-and-publish-actions/set-exit-codes)** — GitHub documentation, undated. **What happened.** GitHub runs automatic checks on programmers’ code and needs one simple answer from each. **Why it matters here.** The green tick and the red cross are the number from this Lesson. **Look for** what happens to the other running checks after one failure.
- **[Command Line Interface Guidelines](https://clig.dev/)** — four authors, undated. **What happened.** People who build well-known tools collected what makes a tool pleasant to use. **Why it matters here.** You will build tools from the next Chapter on. **Look for** the short list under "The Basics".

## Lesson 06 — permissions

- **[Critical Linux filesystem permissions are being changed by latest version](https://github.com/npm/npm/issues/19883)** — npm's issue tracker, 2018. **What happened.** A new version of a popular tool, started with `sudo`, changed the owner of system folders such as `/etc` and `/usr`. The reporter expected that people would have to reinstall their systems. **Why it matters here.** It shows what root may do, and that the letters are only half of a permission. The owner is the other half. **Look for** the command that was enough to cause it.
- **[File Permissions for WSL](https://learn.microsoft.com/en-us/windows/wsl/file-permissions)** — Microsoft documentation, undated. **What happened.** Windows and Linux describe permissions in different ways, and WSL has to translate. **Why it matters here.** It explains every strange `rwxrwxrwx` in this repository. **Look for** the one thing `chmod` can still do there.

## After the Tasks

- **[Postmortem Culture: Learning from Failure](https://sre.google/sre-book/postmortem-culture/)** — Google, 2016. **What happened.** Google writes down every serious incident without naming a guilty person. **Why it matters here.** Compare your note from the design part with their two example sentences. **Look for** how the second example says the same thing without blame.
- **[An update on rust-coreutils](https://discourse.ubuntu.com/t/an-update-on-rust-coreutils/80773)** — Ubuntu, 2026. **What happened.** Ubuntu replaced decades-old tools such as `sort` and `cut` with new versions written in Rust. An outside audit found 113 problems. **Why it matters here.** These are the versions you just used. **Look for** the three tools that were not replaced, and why.
