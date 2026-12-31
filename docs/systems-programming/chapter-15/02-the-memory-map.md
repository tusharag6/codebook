---
sidebar_label: "02 · The memory map"
mdx:
  format: md
---

# Lesson 02 — Three crashes, one mistake

> **Chapter 15** · **Phase 1** · **Estimated time**: 25 min

## 1. The address that is never the same

The program `keeper` on `door-07` has crashed in three nights. Ines had made it print an address just before the dangerous line:

```text
0x573964765004     Segmentation fault
0x5d7530c73004     Segmentation fault
0x5c051e0cc004     Segmentation fault
```

"Three different places," says Tomas. "The memory chips must be broken." Ines points at the last three digits: `004`, `004`, `004`. "One place," she says. "The house has moved, but it is always the same door."

## 2. The kernel knows what lies where

Lesson 01 left a question open: what happens when a page has no line in the table? The kernel must decide whether your access was a mistake. For this it keeps a list per process: from which address to which address there is something, what it is, and what you may do with it. One entry is a **region**, and the whole list is the **memory map** of the process.

You can read it. It is the file `/proc/PID/maps`, one of the files that the kernel makes at the moment of reading (Chapter 13).

## 3. How to read a map

This is the beginning of the map of `keeper`, with the longest gaps shortened:

```text
555555554000-555555555000 r--p 00000000 08:30 224  /home/you/keeper
555555555000-555555556000 r-xp 00001000 08:30 224  /home/you/keeper
555555556000-555555557000 r--p 00002000 08:30 224  /home/you/keeper
555555557000-555555558000 r--p 00002000 08:30 224  /home/you/keeper
555555558000-555555559000 rw-p 00003000 08:30 224  /home/you/keeper
555555559000-55555557b000 rw-p 00000000 00:00 0    [heap]
```

The fields of a line are, from left to right:

1. **Start and end.** The end is the first address that does **not** belong to the region any more.
2. **Permissions.** `r` read, `w` write, `x` execute. A `-` means no. The fourth letter is `p` for private or `s` for shared. Lesson 04 needs it.
3. **Place in the file** where this region begins, in base 16.
4. **Disk and inode** of the file. You know the inode from Chapter 07.
5. **Path** of the file, or a name in brackets such as `[heap]` and `[stack]`, or nothing.

The executable appears several times because its parts need different permissions. The machine code is `r-x`: it may be executed and not changed. Your global variables are `rw-`. Texts such as `"door-07"` in your source are `r--`. The fourth region holds a few addresses that are filled in at the start (Chapter 17) and then locked. Further down, the same pattern appears again for the C library.

**Segmentation fault** now has an exact meaning. A program used an address that is in no region, or in a way that the region does not allow. The processor notices it at the page table and calls the kernel. The kernel looks into the map, finds no permission, and sends the signal `SIGSEGV`. Without a handler, it ends the process (Chapter 12).

## 4. Find the mistake with one address

The kernel tells a debugger which address was used. Ines runs `keeper` in `gdb`:

```text
Program received signal SIGSEGV, Segmentation fault.
8           name[0] = 'D';
(gdb) print $_siginfo._sifields._sigfault.si_addr
$1 = (void *) 0x555555556004
```

Now she goes through the map. `555555556004` is not smaller than `555555556000` and smaller than `555555557000`. So it is in the third region, `r--p`. Reading is allowed, and line 8 writes. The source shows why:

```c
char *name = "door-07";
name[0] = 'D';
```

`name` points at the text inside the executable itself. With `char name[] = "door-07";` it would be a copy on the stack, and the line would be fine.

![Regions of keeper from low to high addresses: file start read-only, code executable, texts read-only, variables writable, heap, and far above the C library and the stack. An orange arrow for a write hits the read-only texts.](../figures/15-02-map.svg "The address exists. The permission for writing does not.")

The place in the file is `0x555555556004 - 0x555555556000 + 0x2000 = 0x2004`. And this is the number that does not change from night to night. **The start moves, the distance stays.**

Why does it move at all? Linux chooses a new start for the program, the heap, the libraries and the stack each time. This is called **address space layout randomization**, or **ASLR**. An attacker who wants to jump to a certain function must first find out where it is today. `gdb` switches this off, so in `gdb` you see `555555554000` again and again. The program in Lesson 01 was built with `-no-pie`, which forbids the compiler to make it movable.

| Address of the crash | Usual cause |
| --- | --- |
| Close to 0, such as `0` or `0x8` | A pointer that is `NULL`, perhaps with the place of a struct field added |
| In a region with the wrong permission | Writing into a text, or using a freed function pointer |
| Just below the stack | Recursion without an end |
| Somewhere without a region | A pointer that was overwritten or never set |

## 5. Trade-offs and misconceptions

- **"No crash means that the access was correct."** The map works in regions and whole pages. If your array ends in the middle of a page, the next bytes are still yours, and nobody complains. That is why you use the sanitizers.
- **"The crash shows where the mistake is."** It shows where the bad address was used. Who made it bad can be far away, as in Chapter 04.
- **"Address 0 is never used because it is forbidden by the hardware."** Linux keeps the first 65,536 bytes free on purpose, so that `NULL` pointers hit nothing.
- **"ASLR prevents attacks."** It makes guessing harder. One address that a program prints by mistake can give the secret away. That is one reason not to print addresses in a finished tool.

A region that is writable **and** executable at once would be dangerous: input could become code. Modern programs avoid it, and you will not find `rwx` in a normal map.

**Limit.** The map is true for the moment of reading. A running program can change it at any time. And if a pointer was overwritten with letters, such as `0x6161616161616161`, that is no possible address on x86-64. The kernel then reports 0, as for `NULL`.

## 6. Knowledge Check

1. Use the map in section 3. For each access, say whether it works, and if not, why: write to `55555555a000`; read from `555555559000 - 1`; call a function at `555555558100`; write to `55555557b000`.
2. A program crashes twice, at `0x5b10c2e41018` and at `0x7ffd0a3b2f30`. Tomas says that it is the same mistake again. Do you agree? What would you ask for?
3. A struct pointer is `NULL`, and the program reads its field at place 24. Which address does the kernel report? Why is this better than reading something?

## 7. Micro-exercise

Run `cat /proc/self/maps` twice. Whose map is it? In both outputs find the heap, the stack and the `r-x` region of the C library. Calculate the distance between the first `libc` line and its `r-x` line in both runs. Then write the small `keeper` from section 4, let it crash in `gdb`, and use `info proc mappings` to find the region yourself. A good answer names four regions, shows the two equal distances, and says in one sentence why the kernel refused.

## 8. Feedback and correction

Send your notes and answers with `READY`. The instructor will give you a map and three addresses and ask for the cause of each crash. If you counted the end address as part of a region, look at two neighbouring lines in section 3: the same number is an end in one and a start in the next.
