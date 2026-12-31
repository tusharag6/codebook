---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 18 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — tracer and tracee

- **[Debug your programs like they're closed source!](https://jvns.ca/blog/2014/04/20/debug-your-programs-like-theyre-closed-source/)** — Julia Evans, 2014. **What happened.** The author used to search for errors by reading source code and adding prints. Then she began to watch the system calls instead. **Why it matters here.** Tomas is in the same place: he has no source at all. **Look for** the calls she watches first, and which question each of them answers.
- **[Replacing ptrace()](https://lwn.net/Articles/371501/)** — Jonathan Corbet, LWN, 2010. **What happened.** Kernel developers called the interface of `ptrace` unfixable, and discussed a new one. It was not replaced. **Why it matters here.** You are learning a call that hardly anybody likes, and that everybody uses. **Look for** the reason why a better call would mean more work for the makers of `gdb`, not less.

## Lesson 02 — registers

- **[syscall(2)](https://man7.org/linux/man-pages/man2/syscall.2.html)** — Linux manual pages. **What happened.** The page has two tables that show, for every kind of processor, how a program enters the kernel and where the values go. **Why it matters here.** One line of them is Lesson 02. **Look for** the line `arm64`, and compare it with yours.

- **[Searchable Linux Syscall Table](https://filippo.io/linux-syscall-table/)** — filippo.io, since 2013. **What happened.** The author made a page with every call of x86-64: number, name, registers, and a link to the source of the kernel. **Why it matters here.** It is the table that your tracer needs, in full. **Look for** call 231, and for the number of a call that you have never heard of.

## Lesson 03 — foreign memory

- **[How to spy on a Ruby program](https://jvns.ca/blog/2016/06/12/a-weird-system-call-process-vm-readv/)** — Julia Evans, 2016. **What happened.** The author wanted to know which function a running program is in, without stopping it. She built a first version that reads the program's memory from outside. **Why it matters here.** It uses the call from this Lesson for something much larger than a file name. **Look for** what she had to know about the bytes before they meant anything.
- **[process_vm_readv(2)](https://man7.org/linux/man-pages/man2/process_vm_readv.2.html)** — Linux manual pages. **What happened.** The page explains what comes back when only a part can be read. **Why it matters here.** It is the promise behind the 5 of 100 bytes. **Look for** the word "granularity".

## Lesson 04 — stops and signals

- **[ptrace(2)](https://man7.org/linux/man-pages/man2/ptrace.2.html)** — Linux manual pages. **What happened.** Long after the call was made, somebody wrote down all kinds of stops, and the mistakes that tracers make with them. **Why it matters here.** The section "Signal injection and suppression" is this Lesson in precise words. **Look for** what happens to a waiting system call if the tracer throws the signal away.

- **[rr](https://rr-project.org/)** — the rr project. **What happened.** The developers built a debugger that records a run of a program once and can then play it again, always the same, even backwards. **Why it matters here.** To play a run again, all answers of the kernel must come back as they were. **Look for** the list of features, and say which of your 63 stops such a tool would have to write down.

## Lesson 05 — cost and permission

- **[Production postmortem: The heisenbug server](https://ayende.com/Blog/198849-c/production-postmortem-the-heisenbug-server)** — Oren Eini, 2023. **What happened.** Every few days a database server stopped answering. Each time the team started `strace` to find the reason, the server worked again. **Why it matters here.** Looking changed the program. **Look for** the part of the system in which the error really was.
- **[strace Wow Much Syscall](https://www.brendangregg.com/blog/2014-05-11/strace-wow-much-syscall.html)** — Brendan Gregg, 2014. **What happened.** A performance engineer measured the worst case, and collected useful commands. **Why it matters here.** Compare his factor with the 186 of the Lesson. **Look for** the tools that he recommends to try first on a busy server.
- **[Releasing Systrap](https://gvisor.dev/blog/2023/04/28/systrap-release/)** — gVisor, 2023. **What happened.** gVisor puts a wall around programs by catching all their system calls. One version did it with `ptrace`. The team wrote a new one, because the old one was slow. **Why it matters here.** It is the price of the Lesson, paid by a product all day long. **Look for** the way in which the program and its watcher exchange data in the new version.
- **[Yama](https://docs.kernel.org/admin-guide/LSM/Yama.html)** — Linux kernel documentation. **What happened.** One page describes the four values of `ptrace_scope`. **Why it matters here.** It names the attack that the lock is made for. **Look for** the value that cannot be taken back without a restart.

## After the Tasks

- **[Write yourself an strace in 70 lines of code](https://blog.nelhage.com/2010/08/write-yourself-an-strace-in-70-lines-of-code/)** — Nelson Elhage, 2010. **What happened.** The author wanted to know how his favourite tool works, and wrote the smallest version he could. **Why it matters here.** It is your Task 2 with fewer rules. **Look for** the way it tells the borders of a system call from other stops, and find one rule of your Task that it breaks.
- **[How does strace work?](https://blog.packagecloud.io/how-does-strace-work/)** — Joe Damato, 2016. **What happened.** The author followed `ptrace` into the source of the kernel, up to the place where a program is stopped. **Why it matters here.** You have seen the stops from outside. This is the other side. **Look for** the mark that the kernel puts on a tracee, so that it stops at the next system call.
