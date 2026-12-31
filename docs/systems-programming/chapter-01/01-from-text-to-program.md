---
sidebar_label: "01 · From text to program"
mdx:
  format: md
---

# Lesson 01 — A program is a file you can carry

> **Chapter 01** · **Phase 1** · **Estimated time**: 20 min

## 1. Command not found, for everything

You sign in to `door-07`, a small box that controls a customer's doors. You type `ls`. The answer is `ls: not found`. You try `cat` and `grep`. Not found, not found. Somebody removed every tool to save space and to give intruders nothing to use. The doors do not open, and all you have is a prompt. "Then bring your own tools," says Ines.

## 2. Why can you not just copy your script over?

In Chapter 00 you saved commands in a script. A script is a list of requests to other programs. Without `grep` on the box, a line that starts `grep` is useless. The same holds for a Python file on a machine without Python.

What works on `door-07` is a file that the processor can run without help from another program. That is what a **compiler** makes. It is a program that translates your text into instructions for the processor.

## 3. Two files: the text and the program

Harborline writes its tools in **C**. You know C++ a little, and C is the older, smaller language it grew from. Make a folder `~/play/c`, enter it and write this file with `nano hello.c` (Ctrl+O and Enter save, Ctrl+X leaves) or the editor you like:

```c
#include <stdio.h>

int main(void)
{
    printf("Fieldkit is alive\n");
    return 0;
}
```

- `#include <stdio.h>` tells the compiler which printing functions exist. The name means "standard input/output". It has the job of `<iostream>`.
- `main` is where the program starts. `void` in the brackets says that it takes nothing.
- `printf` prints text. `\n` is the end of the line. Without it, your next prompt sticks to the output.
- `return 0` hands back the exit code from Chapter 00. 0 means success.

Now translate and run it. `gcc` is the compiler, and `-o hello` names the output file:

```text
$ gcc hello.c -o hello
$ ./hello
Fieldkit is alive
$ echo $?
0
```

`gcc` printed nothing, so all went well. You now have two files. `hello.c` is the **source code**, which people read. `hello` is the **executable**, which the processor runs. Changing `hello.c` does not change `hello`. You have to compile again.

## 4. Look at both files

```text
$ ls -l hello.c hello
-rwxr-xr-x 1 you you 15952 Dec 24 13:40 hello
-rw-r--r-- 1 you you    88 Dec 24 13:40 hello.c
$ head -c 4 hello | xxd
00000000: 7f45 4c46                                .ELF
```

88 characters of text became 15,952 bytes. Most of that is not your `printf`. It is start-up code, tables and names for tools that inspect programs. The compiler also set the `x` permission for you.

`xxd` shows a file as raw bytes, and you will build it in Chapter 02. The first four bytes are the signature of a Linux program. The kernel looks at them to decide that this file is not a script.

![Left to right: hello.c, 88 bytes of text, goes into gcc. Out comes hello, 15,952 bytes with the letters ELF at the start. The kernel starts it and it prints Fieldkit is alive. A second path shows a script: the kernel must first find and start sh, and sh must find grep.](../figures/01-01-compile.svg "gcc is needed once, on your computer. The box that runs the program does not need it.")

**When the text is wrong.** Remove the `;` after `printf(…)` and compile again. Here the file with the mistake is called `bad.c`:

```text
bad.c:5:34: error: expected ‘;’ before ‘return’
    5 |     printf("Fieldkit is alive\n")
      |                                  ^
      |                                  ;
```

Read it from the left: file, line 5, character 34, then the complaint. An **error** means that no new executable was written. An old one may still be there, and it still runs your old code.

One mistake can cause ten messages. Repair the **first** one and compile again.

## 5. Trade-offs and misconceptions

A compiled program starts fast and needs no other program to run it. In exchange it fits only one kind of processor and one operating system. Your `hello` does not run on Windows or on a phone, although the same `hello.c` could be compiled for both.

- **"The program contains everything it needs" is not quite true.** Your `hello` still loads the standard C library from the system when it starts. Almost every Linux has it. Chapter 17 shows how to see this and how to put it inside the file.
- **"I changed the code and nothing happened" usually means you did not compile.** Lesson 05 lets a tool take care of that.
- **`return 0` is not decoration.** A tool that returns 0 after a failure lies to every script that uses it.
- **`gcc` alone is not one step.** It runs several programs in a row. For now it is enough to treat it as one.

**Limit.** C gives you speed and small files, and it does not protect you. It lets you read memory that is not yours and goes on as if nothing had happened. Chapters 03 and 04 are about this.

## 6. Knowledge Check

1. You change the text in `hello.c`, save it and type `./hello`. The old text appears. Explain what happened, using the names of both files.
2. You make a typing mistake and compile with `gcc hello.c -o hello`. `gcc` reports an error. Then you run `./hello`, and it works. Is that possible? Say what you would check with `ls -l`.
3. `door-07` has a different kind of processor from your laptop. A colleague copies your `hello` over and it does not start. Would copying `hello.c` have helped? Name what is missing on the box, and suggest a way out.

## 7. Micro-exercise

Write `status.c`. It prints one line of your choice and ends with the exit code 3. Compile it, run it and prove the code with `$?`. Then use it in one line of shell that prints `needs help` only when the program does not return 0. Last, delete `#include <stdio.h>` and compile. A good answer shows your line, the first message from the compiler, and one sentence on what the message asks you to do.

## 8. Feedback and correction

Send your program, the shell line and your answers with `READY`. The instructor will plant one mistake in your file and ask which line you look at first. If you repaired the last message instead of the first, try again and count how many messages disappear with one repair.
