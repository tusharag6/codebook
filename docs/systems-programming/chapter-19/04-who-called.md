---
sidebar_label: "04 · Who called"
mdx:
  format: md
---

# Lesson 04 — Who locked door 7?

> **Chapter 19** · **Phase 1** · **Estimated time**: 25 min

## 1. Caught, and still no answer

The program stands at the breakpoint. `rip` is in `lock_door`, and `rdi` is 7. Tomas has caught it in the act, and he still does not know who gave the order. `lock_door` is called from two functions: `close_all` in the evening, and `read_card` for each card. The registers contain no caller.

Ines types one command in the real `gdb`, and it knows:

```text
#0  lock_door (door=7) at locker.c:8
#1  0x00005555555551ca in read_card (card=0x555555556008 "guest") at locker.c:18
#2  0x0000555555555248 in main () at locker.c:25
```

A visitor with a guest card locked the door. Where did `gdb` read that?

## 2. The program needs it itself

Nobody wrote this list for the debugger. But the program must find its way back. When `lock_door` is finished, the processor has to continue in the function that called it. So `call` puts an address on the stack before it jumps: the return address from Chapter 03. `ret` takes it from there.

So the answer is on the stack. Only: at which place? Between the return addresses there are variables, and each function has a different number of them. You need something that shows you the way from one to the next.

## 3. A chain through the stack

Look at the first two instructions of nearly each function in this Chapter:

```text
push rbp           put the old rbp on the stack
mov  rbp, rsp      rbp now points to exactly this place
```

After them, `rbp` marks a fixed place in the frame on the stack. It is then called the **frame pointer**. Two values are always there:

| Address | Content |
| --- | --- |
| `rbp + 8` | the return address: where the caller goes on |
| `rbp` | the `rbp` of the caller, so its fixed place |

The second value leads to the frame of the caller. There you find the same two values again. This is a linked list, as in Chapter 05, and each function has added one element to it. A **backtrace** is the walk along this list: note the return address, go to the next frame, and so on.

## 4. Walk it by hand

`locker` stands in `lock_door`, behind the first two instructions. The load address is 0x5b2658041000, and `rbp` is 0x7ffdc665db30. Here is the stack, a measured result:

```text
address             content
7ffdc665db30        00007ffdc665db50     <- rbp
7ffdc665db38        00005b26580421ca
7ffdc665db40        0000000000000000
7ffdc665db48        00005b2658043008
7ffdc665db50        00007ffdc665db70
7ffdc665db58        00005b2658042248
7ffdc665db60        0000000000000000
7ffdc665db68        00005b2658042159
7ffdc665db70        00007ffdc665dc20
7ffdc665db78        0000716d96a2a601
```

`nm` says: `lock_door` at 0x1159, `close_all` at 0x116c, `read_card` at 0x119a, `main` at 0x11cd.

1. At `rbp + 8` is 0x5b26580421ca. Minus the load address, that is 0x11ca. It lies in `read_card`, 48 bytes from its beginning.
2. At `rbp` is 0x7ffdc665db50, the next frame. Behind it: 0x5b2658042248, so 0x1248, `main` + 123.
3. The next frame is at 0x7ffdc665db70. Behind it is an address far away from the program, in the C library. It has called `main`. You can stop here.

![The stack as a column. rbp points to the frame of lock_door. Its first value points to the frame of read_card, and that one to the frame of main. Behind each of them is a return address, translated to read_card plus 48 and main plus 123.](../figures/19-04-frames.svg "Blue values lead to the next frame. Orange values say where the caller goes on.")

**One moment is different.** Your debugger stops on the **first byte** of a function. There, `push rbp` is not done. `rbp` still belongs to the caller. If you start the walk as above, the list says `lock_door`, `main`, and `read_card` is missing: exactly the one you were looking for. But at this moment the `call` has just happened. So the return address is still the topmost value on the stack, at `rsp`.

## 5. Trade-offs and misconceptions

- **"Each value that looks like an address of code is a return address" is wrong.** Look at 7ffdc665db68. It contains 0x5b2658042159, and that is `lock_door`. Nobody was called there. It is the variable `code`, with which `main` prints the four bytes. Tools that only search through the stack find such false callers.
- **A return address says where it goes on, not where the call is.** The `call` lies before it. `gdb` therefore looks up the line for the address minus 1.
- **The chain is an agreement, no law.** With `-fomit-frame-pointer`, and in the original `gcc` already with `-O1`, `rbp` is a register like any other. The walk then ends at once or leads to nonsense. `gdb` needs no frame pointer: it reads tables in the file that say for each instruction where the return address is. That costs more time and a lot of code.
- **Distributions have changed their minds.** Ubuntu builds its packages with frame pointers since 24.04, so that tools can walk quickly. The makers estimate the price at 1 to 2 % in most cases.
- **To show `door=7`, `gdb` needs still more.** The names, types and places of variables are in the DWARF data, which only `-g` adds. The stack contains numbers without names.

**Limit.** The stack belongs to the program, and a faulty program can destroy it. Somebody who writes behind the end of an array hits exactly these two values. Then the chain leads anywhere, or in a circle. A tool that walks along it must not trust it: frames of callers lie at **larger** addresses, and at some point the walk has to end.

## 6. Knowledge Check

1. The load address is 0x560000000000. `nm` says `main` 0x1200, `check` 0x1300 and `beep` 0x1400, each 0x80 bytes long. The program stands in the middle of `beep`, and `rbp` is 0x7ffe10. The stack contains, from 0x7ffe10 on, 8 bytes each: `7ffe40`, `560000001344`, `1`, `560000001410`, `0`, `0`, `7ffe60`, `560000001222`. Write the backtrace. Which value could deceive a tool that only searches?
2. The same program stops on the first byte of `beep`. Now `rbp` is 0x7ffe40, and `rsp` is 0x7ffe18. Which two values do you read first, and which function would be missing without this knowledge?
3. A function copies a name of 40 letters `A` into an array of 16 bytes in its frame. `A` is `41`. Shortly before its `ret` it is stopped. What does a backtrace find at `rbp`, and what should the tool do?

## 7. Micro-exercise

Write a program in which `main` calls `one`, `one` calls `two`, and `two` calls `three`. Build it with `-g -O0`, stop in `three` with `gdb`, and walk by hand: `x/2gx $rbp` shows the two values of this frame, and `x/2gx` with the first of them those of the next one. `info symbol` with a number gives you the name. Only then type `bt` and compare. Afterwards build it with `-O2 -fomit-frame-pointer` and do the first step again. A good answer has the chain with addresses and names, the comparison, and a sentence about what you found in `rbp` in the second build.

## 8. Feedback and correction

Send your chain and answers with `READY`. The instructor will give you a piece of a stack with one damaged value, and you say up to where your backtrace can be trusted. If `check` was missing in your answer to question 2, say what `call` has already done at this moment, and what `push rbp` has not.
