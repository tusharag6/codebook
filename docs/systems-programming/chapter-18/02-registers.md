---
sidebar_label: "02 · Registers"
mdx:
  format: md
---

# Lesson 02 — Everything answers -38

> **Chapter 18** · **Phase 1** · **Estimated time**: 20 min

## 1. Half of the kernel is missing

Tomas can stop a program at each system call. Now he wants to see the answers. Ines told him that the answer is in the register `rax`, so he prints `rax` at every stop. These are the last five lines for `hi`:

```text
stop 59: rax -38
door open
stop 60: rax 10
stop 61: rax -38
stop 62: rax -9
stop 63: rax -38
```

He looks up error 38. It is `ENOSYS`, "Function not implemented". "Half of all calls do not exist?" he asks. But the door is open, and the text was printed.

## 2. How do you hand something to the kernel?

You call a function with values in brackets. A system call is no normal function: at that moment the program stops, and the kernel takes over. Both sides need a fixed place where the wishes lie.

You met **registers** in Chapter 17. They are the few places for numbers inside the processor. They are the natural place, because they are simply still there when the kernel takes over. What is missing is an agreement about who puts what where. Such an agreement is called a **calling convention**.

## 3. The agreement for system calls

On x86-64, Linux has fixed this:

| Register | Content |
| --- | --- |
| `rax` | At the entry: the **number** of the call. At the exit: the answer. |
| `rdi`, `rsi`, `rdx`, `r10`, `r8`, `r9` | The first to the sixth value, in this order |

Each call has a number for ever: `read` is 0, `write` is 1, `close` is 3, `openat` is 257. You find them in `<sys/syscall.h>` as `SYS_read` and so on. The kernel does not know names.

At a stop, the tracer gets a copy of all registers of the tracee:

```c
struct user_regs_struct regs;                /* from <sys/user.h> */
ptrace(PTRACE_GETREGS, pid, NULL, &regs);
printf("%lld\n", (long long)regs.rdi);
```

There is one catch, and it explains the -38. `rax` has two jobs, the number and the answer. At the entry the kernel moves the number to a safe place, and you find it as **`orig_rax`**. Into `rax` it already writes an answer: -38, "not implemented", in case nobody does the work. When the work is done, the real answer replaces it. **So `rax` means nothing at the entry.** Tomas has read an answer before there was one.

**Entry or exit?** Both stops look the same from outside. They come in turns. The tracer has to remember where it is.

**The answer has two meanings.** A number from -4095 to -1 is an error: -9 means error number 9, which is `EBADF`. Any other number is a result. `errno` does not exist in the kernel. The C library sees the -9, puts 9 into `errno`, and returns the -1 that you know.

## 4. Two calls, four stops

Again the end of `hi`, now with the right registers. This is a measured result:

```text
stop   orig_rax  rax   rdi                    rsi               rdx
59     1         -38   1                      0x62d379522004    10
60     1          10   1                      0x62d379522004    10
61     3         -38   18446744073709551615   0                 0
62     3          -9   18446744073709551615   0                 0
```

Read the first pair: call 1 is `write`. Descriptor 1, an address, 10 bytes. Answer: 10.

The second pair: call 3 is `close`. Its value was -1, and the register shows 18,446,744,073,709,551,615. You know this number from Chapter 02: it is what 64 bits full of ones mean without a sign. A descriptor is an `int`, and an `int` has only 32 bits. **For an `int`, only the lower half of the register counts.** What stands in the upper half depends on the program. So the tracer has to know the type of each value, to print it in a way that makes sense. `(int)regs.rdi` gives -1.

![Registers of the call write at the entry and at the exit. At both stops orig_rax is 1, rdi is 1, rsi is an address and rdx is 10. Only rax changes, from minus 38 to 10.](../figures/18-02-registers.svg "At the exit, only one value is new.")

## 5. Trade-offs and misconceptions

- **"The kernel knows that the second value is a text" is wrong for you.** In the register stands a number. That `rsi` is an address and `rdx` a length is knowledge about `write`. A tracer needs a table with one line for each call. The real `strace` consists mostly of such tables.
- **A normal function call uses nearly the same registers, but not quite.** The fourth value of a function is in `rcx`. The instruction that enters the kernel needs `rcx` for itself, so system calls use `r10`. Whoever prints `rcx` as the fourth value shows an address of the program's code.
- **"Every negative answer is an error" is a trap.** Only -4095 to -1 are errors. Results with 64 bits, such as addresses, can look negative if you read them with a sign.
- **The values may be overwritten in the program right afterwards.** The registers are a copy of one moment. What you want to use at the exit, keep it from the entry. After an `execve` that worked, the old values are gone completely.

**Limit.** All this is for x86-64. An ARM processor has other names: the number is in `x8`, the values start at `x0`, and the answer comes back in `x0` too. The idea of an agreement is the same.

## 6. Knowledge Check

1. At an entry you read: `orig_rax` 257, `rdi` 4294967196, `rsi` 0x7ffd10, `rdx` 0. The matching exit has `rax` -2. The first value of `openat` is an `int`. Which number is it? Which error came back? (The file `/usr/include/asm-generic/errno-base.h` lists the numbers.)
2. `lseek` answers 3,000,000,000. Tomas stores the answer in an `int` and checks `< 0`. What does he see? Which type and which check are right?
3. A tracer starts in the wrong state: it takes each exit for an entry, and each entry for an exit. Which line does it make from the stops 60 and 61 in section 4? How would you notice the mistake in a long output?

## 7. Micro-exercise

`gdb` is a tracer too, so it can show you the same thing. Write `hi` as a file: `write(1, "door open\n", 10); close(-1); return 3;`. Start `gdb ./hi`, type `catch syscall write`, then `run`, and at each stop `info registers orig_rax rax rdi rsi rdx`. Go on with `continue`. Before the second stop, write down which of the five numbers will change. At the first stop, also try `x/s $rsi`. A good answer has both register lists, your prediction, and one sentence about what `x/s` did that `info registers` cannot do.

## 8. Feedback and correction

Send your lists and answers with `READY`. The instructor will give you six registers of an unknown call and a page of the manual, and you say what the program wanted. If you explained the -38 with a missing function, say at which moment it was written, and which moment you have to wait for.
