---
sidebar_label: "01 · The trap"
mdx:
  format: md
---

# Lesson 01 — One byte is different

> **Chapter 19** · **Phase 1** · **Estimated time**: 20 min

## 1. Three witnesses, two stories

At 07:58 door 7 locked itself, with twelve people outside. The program `locker` did it. Harborline wrote this program, and one function in it locks a door: `lock_door`. Tomas wants to stop the program there and look around, so he takes `gdb`, as in Chapter 03.

`locker` has a small self-check from the time of the bad memory cards. At its start it prints the first four bytes of its own function `lock_door`:

```text
$ ./locker
lock_door begins with 55 48 89 e5
```

In `gdb`, he sets a breakpoint on the first byte of the function, with `break *lock_door`. Now the same program prints:

```text
lock_door begins with cc 48 89 e5
```

Tomas asks `gdb` for the four bytes at this place. It answers `0x55 0x48 0x89 0xe5`. The file on the disk has not changed either. Who is lying?

## 2. How do you stop a program at one place?

Chapter 18 gave you stops at system calls. `lock_door` makes no system call. It only writes a number into memory.

`ptrace` has a job for this case: **`PTRACE_SINGLESTEP`** lets the tracee do one single instruction, and then it stops with `SIGTRAP`. A tracer could go through the whole program like this and compare the place after each step. A measured result for `locker`:

```text
109181 steps until the first lock_door, 8.9 s
```

Most of these instructions load the C library. Without a tracer, the whole program needs about a millisecond. A service that has run for a week cannot be examined in this way.

So the program has to run at full speed, and it has to report **by itself** when it reaches the place. But nobody wants to change its source. What is left is the program in memory.

## 3. A trap in the code

A processor has an instruction for exactly this. Its only work is to stop the program and to wake up the kernel. On x86-64 it is called `int3`, and it is one single byte: **`cc`**. Such an instruction is a **trap instruction**. The kernel turns it into the signal `SIGTRAP`. For a tracee this means a stop, as you know from Chapter 18.

A debugger does this at the wanted place:

1. Read the byte that is there, and remember it.
2. Write `cc` in its place.
3. Let the program run.

This is a **breakpoint**: a place in the program where the debugger has exchanged one byte. That solves the puzzle. The program sees what is really in its memory, the `cc`. `gdb` knows about its own byte and shows you the old one.

**Reading and writing.** `ptrace` moves 8 bytes at a time. `PTRACE_PEEKDATA` returns them as one number, and `PTRACE_POKEDATA` writes such a number. The first byte in memory is the lowest one in the number, as in Chapter 02:

```text
bytes in memory         55 48 89 e5 89 7d fc 8b
as a number             0x8bfc7d89e5894855
one byte exchanged      0x8bfc7d89e58948cc
```

`PEEKDATA` has the result as its answer, so -1 can be an error or eight bytes `ff`. Set `errno` to 0 before the call, and look at it afterwards.

**No permission, and still possible.** The code of a program lies in pages with `r-x`. The program itself cannot write there. The kernel lets a tracer do it, and gives the tracee its own copy of the page first, as in Chapter 15. The file on the disk and other running copies of `locker` keep their 55.

## 4. The program has arrived

This is a small tracer with a breakpoint on `lock_door`. `locker` was built with `-no-pie`, so the function always lies at 0x401146. Lesson 03 removes this condition. The measured result:

```text
401146: 55          push rbp
401147: 48 89 e5    mov  rbp, rsp

stop 1: signal 5, rip 0x401147, edi 7
```

`edi` holds the first argument, and 7 is the door. The program has arrived.

**`rip`** is the register with the address of the next instruction, the **instruction pointer**. It says 0x401147, and the breakpoint is at 0x401146. This is no mistake. The processor has carried out the trap, one byte long, and points behind it. Of `push rbp` it has done nothing.

So the debugger corrects the pointer. It subtracts 1 and writes the registers back with `PTRACE_SETREGS`, the counterpart of `PTRACE_GETREGS`. Then everything is as if the program had stopped just before the first instruction.

![The bytes of lock_door in memory before and after. Only the first byte changes from 55 to cc. After the trap, rip points to the second byte. The debugger sets it back to the first.](../figures/19-01-one-byte.svg "One byte is exchanged. After the trap, rip is one too far.")

## 5. Trade-offs and misconceptions

- **Why one byte?** The shortest instructions have only one, such as `push rbp`. A longer trap would also destroy the next instruction, and another part of the program may jump exactly there.
- **"The trap can go anywhere" is wrong.** It has to be on the **first** byte of an instruction. In the middle, the processor reads it as a part of something else.
- **Not each `SIGTRAP` is yours.** A program can contain an `int3` of its own, and somebody can send the signal. Your breakpoint is the reason only if `rip - 1` is its address.
- **"A breakpoint costs time all the time" is wrong.** The program runs at full speed until it reaches the trap. Then you pay for a stop.
- **A program can notice it.** `locker` does so by accident. Programs that check their own code do so on purpose.

**Limit.** x86-64 processors also have a few registers for hardware breakpoints. They change no byte, and they can even watch a variable. There are only four of them. An ARM processor has another trap instruction, 4 bytes long, like each of its instructions.

## 6. Knowledge Check

1. At a function lie the bytes `f3 0f 1e fa 55 48 89 e5`, in this order. Which number does `PTRACE_PEEKDATA` return, and which number do you write for a breakpoint?
2. Breakpoints are at 0x40119f and at 0x4011a0. The program stops with `SIGTRAP`, and `rip` is 0x4011a0. Which breakpoint is it, and which instruction comes next?
3. `b8 09 00 00 00` means `mov eax, 9`. Tomas writes his trap on the second byte. What does the program do when it comes here? Does it stop?

## 7. Micro-exercise

Write a program with a function `beep` that prints a word, and a `main` that prints the first five bytes of `beep` in base 16 and then calls it. `(const unsigned char *)beep` gives you the address of the bytes. Start it alone, and then in `gdb`: once with `break *beep`, which means exactly the first byte, and once with `break beep`. Each time ask `gdb` for the bytes with `x/12xb beep`, and look at the file with `objdump -d`. Predict before each run what the program will print. A good answer has a table with the three witnesses for each run, and one sentence that explains the run in which the program prints no `cc`. The output of `info breakpoints` helps with it.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will give you eight bytes and an address, and you say what a debugger writes, and where `rip` is after the stop. If you wrote that `gdb` stops the program because it watches it all the time, say who does what in the moment when the processor reaches the `cc`.
