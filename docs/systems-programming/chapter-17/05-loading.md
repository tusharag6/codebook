---
sidebar_label: "05 · Loading"
mdx:
  format: md
---

# Lesson 05 — One bug, three addresses

> **Chapter 17** · **Phase 1** · **Estimated time**: 20 min

## 1. Three reports

The door program has crashed three times this week. Each time it wrote down the address of the function in which it stopped:

```text
Monday     close_door is at 0x55da06bcf149
Tuesday    close_door is at 0x5e8a3d191149
Thursday   close_door is at 0x58e3a929b149
```

Tomas looks at the ends of the lines, as Ines did with `keeper` in Chapter 15, and files one bug. Then he asks the file, and `nm` shows a fourth number: `0000000000001149 T close_door`. "Four addresses for one function," he says. "Which one is right?"

## 2. The file is not loaded to where it says

Two questions belong together here. How does a file become a program in memory? And why does the address change at each start?

You know half of it from Chapter 15. Memory is given out in pages of 4,096 bytes with permissions, and the kernel places things randomly, so that an attacker cannot know addresses in advance. For this, the program must run at **any** place. The linker has prepared that: calls contain distances and not addresses, as in Lesson 03. Such a program is a **position-independent executable**, PIE. On Ubuntu, `gcc` makes one unless you say `-no-pie`.

## 3. Segments: what the kernel reads

Sections are for the linker and for tools. The kernel does not look at them. It reads a second, shorter table, the **program headers**. Each one describes a **segment**: a piece of the file that is mapped with the same permissions.

```text
$ readelf -lW look
  Type   Offset   VirtAddr           Flg
  LOAD   0x000000 0x0000000000000000 R
  LOAD   0x001000 0x0000000000001000 R E
  LOAD   0x002000 0x0000000000002000 R
  LOAD   0x002d90 0x0000000000003d90 RW
```

`.text` lies in the segment with `R E`: read and execute, no writing. `.data` and `.bss` lie in the last one: read and write, no execution. A segment can contain many sections.

For a position-independent program, these addresses are only positions relative to the beginning. At the start the kernel chooses a **load address**, a multiple of 4,096, and adds it to all of them. So there is one formula, and everything else in this Lesson follows from it:

> **address in memory = load address + address in the file**

## 4. Calculate it back

The program `look` prints the address of `close_door` and then its own memory map, from `/proc/self/maps`:

```text
close_door is at 0x5ebaae4521e9
5ebaae451000-5ebaae452000 r--p 00000000  look
5ebaae452000-5ebaae453000 r-xp 00001000  look
5ebaae453000-5ebaae454000 r--p 00002000  look
```

The load address is the beginning of the line with offset 0: 0x5ebaae451000. Subtract it:

```text
0x5ebaae4521e9 - 0x5ebaae451000 = 0x11e9
$ nm look | grep close_door
00000000000011e9 T close_door
```

It fits. Now you can read any address of a running program: subtract the load address, then search the symbol table as in Lesson 02.

![Left the file with close_door at 1149. Right two runs of the same program. In each, the whole file is moved by a different load address, and close_door ends with 149 in both.](../figures/17-05-loading.svg "The whole program moves together. The distances inside do not change.")

And the three reports? A load address is a multiple of 4,096, which is 0x1000. So its last three digits are 000, and the last three digits of a sum come from the file alone. All three addresses end with 149, and so does 0x1149. That is a strong sign for one place, and no proof: another function may end with the same three digits. With the memory map of the crashed program you would be sure.

Before `main` there is more. When the dynamic linker has finished, your program begins at its **entry point**, which the ELF header names. There lies `_start`, a few lines from the C library. It prepares things, calls `main`, and gives its result to `exit`. That is why your program has a symbol `_start` that you never wrote.

## 5. Trade-offs and misconceptions

Random addresses make attacks harder, and they make reports harder to read. So a good crash report contains three things: the address, the load address, and which build it was. For the last one, `gcc` puts a **build ID** into the file, a number calculated from its content. `file look` shows it. Without it you may look up the right address in the wrong version, and get a wrong name that looks right.

- **"Segment" and "section" are not the same.** Sections are the contents list for tools. Segments are the loading plan for the kernel. A program without section headers still starts.
- **"Segmentation fault" is an old word.** Today it means: the page is missing or the permission is not there, as in Chapter 15.
- **Libraries have load addresses of their own.** For an address inside `libc.so.6` you need the line of `libc.so.6` with offset 0, and its symbol table.
- **`gdb` always shows the same addresses, such as 0x555555555149.** It switches the randomness off for the program that it starts, so that you can compare two runs.

**Limit.** The formula takes for granted that the first segment starts at address 0 in the file. That is so for programs that `gcc` makes here. For a program built with `-no-pie`, the first segment names a real address, such as 0x400000, and nothing is added at all. `nm` then shows the final address. The field `e_type` in the ELF header tells the two apart: `ET_DYN` moves, `ET_EXEC` does not.

## 6. Knowledge Check

1. A map contains `7f31c0a00000-7f31c0a28000 r--p 00000000 libdoor.so` and `7f31c0a28000-7f31c0b10000 r-xp 00028000 libdoor.so`. A crash happened at 0x7f31c0a2a3b0. Which number do you look for in the output of `nm -n libdoor.so`?
2. A report says 0x401136, and `file` calls the program an "executable", not a "pie executable". What do you subtract?
3. Two crashes of the same build end with `7c0` and `7c4`. Two others end with `7c0` and `1c0`. What can you say about each pair, and what not?

## 7. Micro-exercise

Write `look.c`: a function `close_door` that prints its own address with `%p`, and a `main` that calls it and then copies all lines with the program's name from `/proc/self/maps` to the output. Run it twice, and calculate the address in the file both times. Then build it with `-no-pie` and predict what changes in the output, in `nm` and in the map. A good answer has two subtractions with the same result, and explains the third run in one sentence.

## 8. Feedback and correction

Send your calculations and answers with `READY`. The instructor will give you an address and a map with a library in it, and ask for the function. If you subtracted the start of the line with `r-xp`, look at the offset in the same line and say what you forgot.
