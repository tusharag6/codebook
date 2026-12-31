---
sidebar_label: "02 · Going on"
mdx:
  format: md
---

# Lesson 02 — Four doors, one stop

> **Chapter 19** · **Phase 1** · **Estimated time**: 20 min

## 1. The debugger that forgets

In its short test run, `locker` calls `lock_door` four times: once for door 7, and then for the doors 1, 2 and 3. Tomas has written his first debugger. It stops at the breakpoint, corrects `rip`, puts the old byte back and lets the program go on. The line of the self-check is left out in this Lesson:

```text
stop 1: signal 5, rip 0x401147, edi 7
done
exited 0
```

One stop instead of four. "Then I do not put the byte back," he says, and lets the program go on behind the trap:

```text
stop 1: signal 5, rip 0x401147, edi 7
stop 2: signal 11, rip 0x0, edi 7
killed 11
```

Signal 11 is `SIGSEGV`. The program tried to run code at address 0.

## 2. Two wishes in one byte

At 0x401146 there is room for one byte, and two parties want it.

- The **program** needs the `55`. Without `push rbp`, one value is missing on the stack. At the end of the function, `pop rbp` takes the return address instead, and `ret` jumps to the wrong place. That was the second run.
- The **debugger** needs the `cc`. Without it, nobody stops the next time. That was the first run.

Both cannot be there at the same time. But they do not need it at the same time either. The program needs its byte for exactly one instruction.

## 3. Step over it

`PTRACE_SINGLESTEP` from Lesson 01 is too slow for a whole program. For one instruction it is perfect:

1. Put the old byte back.
2. `PTRACE_SINGLESTEP`, and wait. The program does one instruction, and stops.
3. Write the trap again.
4. `PTRACE_CONT`.

This happens at each breakpoint when you type `continue` in `gdb`. You see one command. The program stops twice.

**The step can end differently.** You ordered one instruction. `waitpid` can tell you three things:

- Stopped with `SIGTRAP`: the step is done.
- Stopped with another signal: something came **before** the step. The instruction is not done, and `rip` has not moved. Or the instruction itself has made a mistake.
- Not stopped: the program has ended. This happens if the instruction was a system call such as `exit`, or if a signal killed it.

In the second case the program is alive, and the trap is missing at the moment. A debugger that only thinks of the first case loses its breakpoint here.

## 4. The same number, twice

The third version does all four steps. This is a measured result:

```text
stop 1: signal 5, rip 0x401147, edi 7
   after one step: rip 0x401147
stop 2: signal 5, rip 0x401147, edi 1
   after one step: rip 0x401147
stop 3: signal 5, rip 0x401147, edi 2
   after one step: rip 0x401147
stop 4: signal 5, rip 0x401147, edi 3
   after one step: rip 0x401147
done
exited 0
```

Four stops. Now look at the numbers of `rip`: each line says 0x401147, and they do not mean the same.

| Stop | Byte at 0x401146 when the program ran | What was done | `rip` |
| --- | --- | --- | --- |
| at the trap | `cc` | the trap, 1 byte | 0x401147, has to be corrected |
| after the step | `55` | `push rbp`, 1 byte | 0x401147, is right |

The signal is the same, and the number is the same. A debugger that asks "is there a breakpoint at `rip - 1`?" says yes both times. After the step it would set the program back and do `push rbp` a second time. **The registers cannot tell you which case it is.** You have to remember what you ordered.

![A time line of the byte at 0x401146. It is cc while the program runs, 55 for the short time of one step, and cc again. The two stops are marked, one at the trap and one after the step.](../figures/19-02-step-over.svg "The old byte is there for one instruction only.")

## 5. Trade-offs and misconceptions

- **"It works, so it is right" is dangerous here.** On Ubuntu, `gcc` normally begins each function with `endbr64`, the bytes `f3 0f 1e fa`. Without the first byte, the other three are an instruction that does nothing. A debugger that simply runs on behind the trap then works for functions, by luck. The programs of this Lesson are built with `-fcf-protection=none`, which leaves `endbr64` away.
- **Each arrival costs two stops.** With about 80 µs for each, a function that is called 10,000 times costs 1.6 s. That is a **theoretical estimate** with the price of the steps from Lesson 01.
- **"Break if n is 5000" is not cheaper.** The program stops at each arrival. Then `gdb` looks at `n` and lets it go on.
- **The debugger must not simply disappear.** If a tracer ends, the kernel lets the tracee go, as you know from Chapter 18. The traps are still in the code. At the next one, `SIGTRAP` arrives, nobody catches it, and the program dies. So a debugger removes its traps first. Or it takes the program with it: with the option `PTRACE_O_EXITKILL`, the kernel kills the tracee as soon as the tracer is gone.

**Limit.** For the time of the step the breakpoint does not exist. With one thread nobody can notice that. In a program with several threads, which you meet in Chapter 21, another thread could run past in this moment. Real debuggers stop all threads for the step, or they carry out the instruction at another place.

## 6. Knowledge Check

1. A function lies at 0x401176 and begins with `endbr64`, 4 bytes, and `push rbp`, 1 byte. Which `rip` does the tracer read at the trap, and which one after the step? Can the mistake from section 4 happen here?
2. The program stands at a breakpoint. The user types `step`, `step`, `continue`. Write down in order every time the byte is written, and each `ptrace` job that lets the program go on.
3. During the one step, `waitpid` reports a stop with signal 15. Has the instruction been done? Which byte is at the breakpoint now, and what is the next thing the debugger has to do?

## 7. Micro-exercise

Two breakpoints are next to each other: one at 0x401146 on `push rbp`, and one at 0x401147 on `mov rbp, rsp`, which begins with `48`. The program arrives, and the user types `continue` twice. Continue this table on paper until the program has left both places. One row is one change of a byte, or one stop:

```text
event                       byte at …46   byte at …47   rip
stop with SIGTRAP           cc            cc            0x401147
rip corrected               cc            cc            0x401146
```

A good answer has the bytes in each row, names the reason of each stop, and marks the stop after which a debugger can choose between two explanations. Say which one is right, and how the debugger knows it.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will change the order of two steps, and you say what the program does then. If your debugger asks after each `SIGTRAP` whether a breakpoint was hit, go to the row "after the step" and calculate `rip - 1`.
