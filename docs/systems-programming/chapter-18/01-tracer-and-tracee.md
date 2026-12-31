---
sidebar_label: "01 · Tracer and tracee"
mdx:
  format: md
---

# Lesson 01 — No room for strace

> **Chapter 18** · **Phase 1** · **Estimated time**: 20 min

## 1. The reader stands still

On `door-07`, a program of the supplier reads the cards. Since noon it does nothing. Tomas looks into `/proc`, as he learned in Chapter 13. The state is `S`: it sleeps and waits. For what?

On `web-03` he would type `strace`. Here the answer is `strace: not found`. The file has 2,370,264 bytes, and it needs several libraries besides. `door-07` has 900,000 bytes free.

"You do not need all of it," says Ines. "You need a program that shows you a few calls. Write it."

## 2. Nobody can look over the fence

Tomas starts with a list of what does **not** work. A program that watches cannot read the variables of another one, because each process has its own memory, as you saw in Chapter 15. The program will not tell him either: its source is with the supplier. And a system call goes from the program directly to the kernel. No neighbour hears it.

But one party sees every call of every program: the kernel. So the question becomes: how do you ask the kernel to tell you?

## 3. One watches, one is watched

The call for this is **`ptrace`**, from `<sys/ptrace.h>`. It connects two processes. The one that watches is the **tracer**. The one that is watched is the **tracee**. `strace` is a tracer, and so is `gdb`.

The kernel does not send the tracer a stream of news. It works with stops. At certain moments the kernel holds the tracee. This is a **stop**: the tracee does not run a single instruction, until the tracer lets it go on. Meanwhile the tracer can look at it in peace.

How does the tracer learn about a stop? Through a call you know from Chapter 10. `waitpid` returns when the child has ended, and for a tracer it **also returns at each stop**. The status tells you which of the two it was:

| Question | Answer |
| --- | --- |
| `WIFSTOPPED(status)` | true at a stop. Then `WSTOPSIG(status)` is the number of a signal that names the reason. |
| `WIFEXITED(status)` | true if the program has ended, as before |
| `WIFSIGNALED(status)` | true if a signal has ended it, as before |

`ptrace` is one call with many jobs. The first value chooses the job, the second is the PID. These three are enough for today:

| Job | Who calls it | What happens |
| --- | --- | --- |
| `PTRACE_TRACEME` | the child, before `exec` | "My parent may watch me." |
| `PTRACE_CONT` | the tracer, at a stop | The tracee goes on, until the next signal or its end. |
| `PTRACE_SYSCALL` | the tracer, at a stop | The tracee goes on, until the next border of a system call. |

A system call has two borders. The kernel stops the tracee at the **entry**, before the work is done, and at the **exit**, when the answer is ready.

## 4. Caught before the first instruction

This program starts another one, looks at it once, and lets it go:

```c
pid_t pid = fork();
if (pid == 0) {
    ptrace(PTRACE_TRACEME, 0, NULL, NULL);
    execv(argv[1], argv + 1);
    _exit(127);
}
int status;
waitpid(pid, &status, 0);                 /* the first stop */
printf("stopped: %d, signal %d\n", WIFSTOPPED(status), WSTOPSIG(status));
/* … here it prints lines from /proc/PID/status … */
ptrace(PTRACE_CONT, pid, NULL, NULL);
waitpid(pid, &status, 0);                 /* the end */
```

The watched program is `hi`. It writes `door open`, makes a mistake on purpose with `close(-1)`, and returns 3. The measured result:

```text
stopped: 1, signal 5
State:      t (tracing stop)
Pid:        85661
TracerPid:  85660
door open
exited: 1, code 3
```

After a successful `exec`, the kernel stops a tracee by itself. The reason is signal 5, `SIGTRAP`. The new program is in place and has not run one instruction. The state is a small `t`, and `/proc` even names the tracer.

With `PTRACE_SYSCALL` instead of `PTRACE_CONT`, there is a stop at each border. `hi` makes 32 system calls after the `exec`, most of them to load its library. The tracer counted 63 stops, and then the end.

![Three columns: tracer, kernel and tracee. The tracee asks for write. The kernel stops it and wakes the tracer. The tracer looks and sends PTRACE_SYSCALL. The kernel does the work and stops the tracee again. The tracer looks and lets it go on.](../figures/18-01-two-stops.svg "One call, two stops. At each orange line the tracee waits for the tracer.")

## 5. Trade-offs and misconceptions

- **The tracee cannot continue alone.** After each stop, the tracer has to call `ptrace` again. A tracer that forgets it, or falls asleep over something else, holds the program for ever.
- **"`PTRACE_TRACEME` starts the watching" is only half true.** It gives permission. Nothing stops at this line. The first stop comes with the `exec`.
- **A `t` in the state is not a `T`.** Both stand still. `T` was stopped by a signal, as with Ctrl+Z. `t` waits for its tracer.
- **The program needs no change, and no source.** It can notice the tracer if it looks into its own `/proc/self/status`. Few programs do.
- **If the tracer ends, the kernel lets the tracee go.** The door goes on working, and nobody watches it any more.

**Limit.** You watch one process here. Its children run free, unless you ask for them. The real `strace` does that with `-f`. It can also join a program that is already running, with `-p`. For that it uses other jobs of `ptrace`, and Lesson 05 shows who may do it.

## 6. Knowledge Check

1. `hi` makes 32 calls, and the tracer counts 63 stops, not 64. Which call has only one stop, and why?
2. A tracer calls `waitpid`, prints the reason of the stop, and calls `waitpid` again. What do the two processes do now? Which state do you see for each of them in `/proc`?
3. Somebody forgets the line with `PTRACE_TRACEME`. What does the first `waitpid` report, and when?

## 7. Micro-exercise

Write the program from section 4 completely, and let it print the first three lines of `/proc/PID/maps` at the stop. Run it on `/usr/bin/true`. Then replace the last two lines, `PTRACE_CONT` and the second `waitpid`, with `sleep(20)`, start it again, and look from a second terminal with `ps -o pid,ppid,stat,cmd -C true`. Predict the letter before you look. After the 20 seconds your program ends. Predict what happens to `true` then, and check it. A good answer has both predictions, both outputs, and one sentence that says who released the program in the second case.

## 8. Feedback and correction

Send your outputs and answers with `READY`. The instructor will describe a tracer with one missing line and ask at which point everything stands still. If you wrote that the tracee "sends" its calls to the tracer, name the party that notices the call, and the call with which the tracer hears about it.
