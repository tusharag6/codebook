---
sidebar_label: "01 · Four steps"
mdx:
  format: md
---

# Lesson 01 — Where did the 20 go?

> **Chapter 17** · **Phase 1** · **Estimated time**: 20 min

## 1. A number that is not there

The canteen program `price` adds 20 per cent tax. From Monday on it is 10. The supplier's source code is lost, only the finished program is left. Tomas has a plan: the number 20 must stand somewhere in the file, and with `xxd` he can find the byte and change it. He even knows the name from an old printout, `PERCENT`.

```text
$ grep -c PERCENT price
0
```

No name. And the bytes of the calculation contain no 20 either. The program still adds exactly 20 per cent.

## 2. One command, four steps

You type `gcc price.c tax.c -o price`, and a program appears. Chapter 05 split this into two parts: the **compiler** looks at one file at a time, and the **linker** joins the results. Now look closer. `gcc` itself does very little. It starts other programs, and the work goes through four steps. Each step throws something away that the next one does not need.

If you do not know what is thrown away where, two things stay a mystery: why the finished program has no names and no 20, and which step is speaking when the build fails.

## 3. The four steps

| Step | Reads | Writes | Stop after it with |
| --- | --- | --- | --- |
| **Preprocessor** | `tax.c` and its headers | C without any `#` lines of yours | `gcc -E tax.c` |
| **Compiler** | that C text | **assembly**, the processor's instructions as words | `gcc -S tax.c` |
| **Assembler** | the assembly text | an **object file** `tax.o`, the same instructions as bytes | `gcc -c tax.c` |
| **Linker** | all object files and libraries | the executable | the whole command |

**The preprocessor works on text.** It knows no types and no functions. `#include` means "put this file here", and `#define PERCENT 20` means "write 20 wherever PERCENT stands". After this step nobody has ever heard of `PERCENT`.

**The compiler does the real translation.** It checks types, prints your warnings, and may choose any instructions that give the right result.

**The assembler translates word by word.** One line becomes one instruction of 1 to 15 bytes. Lines that begin with a dot are only notes for the assembler and the linker.

**The linker** has only the object files. It does not know that they were once C. Lesson 03 is about it.

Today one program, `cc1`, does the first two steps together. The steps are still separate, and `-E` stops between them.

In the assembly you will meet **registers**. A register is a place for one number inside the processor itself. There are 16 for general use, with names such as `rax`, `rdi` and `rsp`, each 8 bytes wide. `edi` means the lower half of `rdi`. Nearly all calculations happen in registers, because memory is slower. Chapter 18 needs them one by one.

## 4. Follow the 20

Here is `tax.c`, and what is left of it after the preprocessor:

```c
#include "tax.h"
#define PERCENT 20                          int with_tax(int cents);
int with_tax(int cents)                     int with_tax(int cents)
{                                           {
    return cents + cents * PERCENT / 100;       return cents + cents * 20 / 100;
}                                           }
```

The 20 is still there. Then the compiler, with `-O1`. These are the first three of its instructions for the calculation:

```text
movsxd  rax, edi                 rax = cents
imul    rax, rax, 1717986919     rax = rax * 1717986919
sar     rax, 33                  rax = rax / 8589934592
```

Neither a 20 nor a 100. Calculate it yourself: 1,717,986,919 / 8,589,934,592 = 0.2000000000. So `cents * 20 / 100` is one fifth of `cents`. A division takes the processor longer than a multiplication, so the compiler multiplies by a huge number and shifts the result 33 bits to the right. That divides by 2 to the power of 33. The instructions after these three correct the rounding below 0 and add `cents`. The result is right for every `int` that does not overflow on the way.

![Four boxes in a row. The preprocessor turns PERCENT into 20. The compiler turns 20 per cent into a multiplication with 1717986919. The assembler turns this into bytes. The linker puts tax.o and price.o into one file.](../figures/17-01-four-steps.svg "Follow the orange text. After the second step, no 20 is left.")

The calling side is easier to read. This is `main` from `price.c`, which returns `with_tax(100)`. Two things are left out here: the lines with a dot, and `endbr64` at the start of each function, a mark that makes some attacks harder.

```text
main:
    sub   rsp, 8          the stack grows by 8 bytes
    mov   edi, 100        the first argument goes into edi
    call  with_tax@PLT    jump there, and remember the way back
    add   rsp, 8
    ret                   go back, the result is still in eax
```

You know these things from Chapter 03: a call, a return address, a stack that grows towards smaller addresses.

## 5. Trade-offs and misconceptions

With `-O0`, the compiler translates each line for itself and keeps every variable in memory. This is slow and easy to follow in a debugger. With `-O2`, it rebuilds your code: functions disappear into others, variables live only in registers, and lines change their order. What stays the same is the **result** of a program without undefined behaviour. That is why a program with a hidden bug can work with `-O0` and fail with `-O2`.

- **"undefined reference" does not come from the compiler.** It is the linker speaking, after every file was translated without a complaint.
- **`#define` is not a variable.** There is no address and no type. `gdb` cannot print it, unless you ask the compiler with `-g3` to write it down.
- **An executable is not encrypted C.** Nobody hid the source. It is gone, like the recipe in a finished soup. Tools can guess C code that does the same, but not yours.

**Limit.** The instructions here are those of `gcc` 15 for x86-64. A computer with an ARM processor has other instructions and other registers. Even another version of `gcc` may choose differently.

## 6. Knowledge Check

1. Which of the four steps complains in each case: a missing semicolon; `#include "taxx.h"`; a function that is declared and called but written nowhere; a text assigned to an `int`?
2. Two files contain `#define PERCENT 20` and `#define PERCENT 10`, each for itself. Both are linked into one program. Is there a conflict? Say what the linker sees.
3. Tomas changes a comment in `tax.h`. Which steps have to run again for `price.c`, and could the resulting `price.o` be different?

## 7. Micro-exercise

Write `tax.c` and `price.c` as in section 4 and stop after each step: `gcc -E`, `gcc -O1 -S -masm=intel`, `gcc -O1 -c`. Then change the percentage to 25, and to 50, and look at the assembly again. Predict first whether you will find a multiplication with a huge number, a division, or something simpler. A good answer shows the lines for 20, 25 and 50 and explains with `100 / 25` and `100 / 50` why they differ.

## 8. Feedback and correction

Send the three versions and your answers with `READY`. The instructor will show an error message and ask which of the four steps wrote it. If you said "the compiler could not find the function", say what the compiler had promised instead, and who checked the promise.
