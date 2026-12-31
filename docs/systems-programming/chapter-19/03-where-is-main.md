---
sidebar_label: "03 · Where is main"
mdx:
  format: md
---

# Lesson 03 — Nobody lives at 0x1159

> **Chapter 19** · **Phase 1** · **Estimated time**: 20 min

## 1. The right address does not exist

Tomas's debugger works for the test version. Now he takes the real `locker` from door 7. It was built in the normal way, without `-no-pie`. He asks for the address and starts:

```text
$ nm locker | grep lock_door
0000000000001159 T lock_door
```

`PTRACE_PEEKDATA` at 0x1159 answers: `Input/output error`. There is no byte to exchange. `gdb` gets the same address, and seems to manage: `Breakpoint 1 at 0x1159`. After `run`, however, it stops at 0x555555555159.

## 2. Three languages for one place

You say `lock_door`. The file says 0x1159. The running program says something else, and something new at each start. A debugger stands between them and translates all day long, **in both directions**:

- You type a name. It needs the address in memory, to write its trap.
- The program stops somewhere. It has `rip`, and you want to read a name.

You know both dictionaries from Chapter 17. The symbol table connects names and addresses in the file. The load address connects the file and the memory:

> **address in memory = load address + address in the file**

What is new is a question that did not matter there: **when** can you ask?

## 3. The right moment

The load address is decided by the kernel during `exec`. Before that, it does not exist. When the program runs, it is too late: it may already have passed your place. Between them lies one good moment, the first stop after `exec` from Chapter 18. The program is in memory and has not done one instruction.

This is the memory map of `locker` at this moment, shortened:

```text
5b0cb96f5000-5b0cb96f6000 r--p 00000000  locker
5b0cb96f6000-5b0cb96f7000 r-xp 00001000  locker
5b0cb96f7000-5b0cb96f8000 r--p 00002000  locker
5b0cb96f8000-5b0cb96fa000 rw-p 00002000  locker
74b2d9ced000-74b2d9cee000 r--p 00000000  ld-linux-x86-64.so.2
```

The load address is the beginning of the line with offset 0: 0x5b0cb96f5000.

**The library is missing.** There is the program, and there is the dynamic linker, which will load `libc.so.6` soon. At this stop, the code of `printf` is not in memory yet. That is why a breakpoint on a library function is harder. For a name that it does not know yet, `gdb` asks: `Make breakpoint pending on future shared library load?` "Pending" means that it waits until the library is there.

**A program with fixed addresses** needs no addition. `e_type` in the ELF header tells you, as in Chapter 17: `ET_DYN` moves, `ET_EXEC` does not. Your `symbols.h` has this answer in the field `moves`.

## 4. There and back

Tomas wants a breakpoint on `lock_door`. There:

```text
0x5b0cb96f5000 + 0x1159 = 0x5b0cb96f6159       here the trap is written
```

The program stops, and `rip` is corrected, as in Lesson 01. And back:

```text
0x5b0cb96f6159 - 0x5b0cb96f5000 = 0x1159       lock_door + 0
0x5b0cb96f6163 - 0x5b0cb96f5000 = 0x1163       lock_door + 10
```

The second line is a later instruction in the same function. No symbol has the address 0x1163. The symbol table knows the size of each function, here 19 bytes from 0x1159 to 0x116b. So the address belongs to `lock_door`, 10 bytes after its beginning.

![Three columns: the name lock_door, the address 0x1159 in the file, and the address in memory. The symbol table connects the first two, the load address the last two. An upper arrow leads to the right for setting a breakpoint, a lower one to the left for showing a place.](../figures/19-03-translation.svg "The same two dictionaries, used in both directions.")

**The value that is not there yet.** `gdb` can stop at two places of the same function:

```text
(gdb) break *lock_door      Breakpoint 1, lock_door (door=32767) at locker.c:7
(gdb) break lock_door       Breakpoint 1, lock_door (door=7) at locker.c:8
```

The first one is exactly on the first byte. The function has not stored its argument in its frame, so `gdb` reads an old number there. Without the `*`, `gdb` goes some instructions further, to 0x1160, where the frame is ready. Your own debugger will stop on the first byte. There the argument is still in `rdi`.

## 5. Trade-offs and misconceptions

- **"I calculate the address once and write it down" does not work.** It is different at the next start. `gdb` shows the same addresses each time, because it switches the random placing off for the program that it starts.
- **A name can be missing.** `strip` removes the symbol table. With `-O2`, a small function can disappear into its caller, and then there is no place to stop.
- **A name can stand for several places, and a place can have several names.** Two files can each have a `static` function `check`. A library can give one function two names. A debugger that counts names and not places can write two traps on the same byte. The second time it "remembers" a `cc` as the old byte.
- **A line number is translated in the same way, with another table.** With `-g`, the compiler adds the table that says line 8 of `locker.c` begins at 0x1160. The format is called **DWARF**. Without `-g`, a debugger knows functions, and no lines.

**Limit.** This works for the program itself. Each library has its own load address and its own symbol table. A real debugger repeats all of this for each one, each time one is loaded.

## 6. Knowledge Check

1. `nm` says `0000000000001a20 T open_door` with a size of 64 bytes and `0000000000001a60 T beep` with 32 bytes. The map begins with `55e0c4f12000-55e0c4f13000 r--p 00000000 door`. Where do you write the trap for `beep`? The program then stops with `SIGSEGV` at 0x55e0c4f13a5c. In which function is that, and how far from its beginning?
2. The same program was built with `-no-pie`, and `nm` says `0000000000401a60 T beep`. The first line of the map is now `400000-401000 r--p 00000000 door`. A debugger adds the beginning of this line, as before. What happens?
3. Tomas sets his breakpoints before `exec`, in the child, directly after `fork`. Why can that not work, even if he guesses the load address correctly?

## 7. Micro-exercise

Build a small program with two functions in the normal way. Start it in `gdb` with these commands: `set disable-randomization off`, `starti`, `info proc mappings`. `starti` stops before the first instruction. Take the load address from the map and the address of your function from `nm`, and calculate where it is. Check it with `x/i` and your number: `gdb` prints the name of the function if you are right. Then do all of it again from `starti` on. A good answer shows two additions with two different load addresses, both checks, and the lines of the map in which you looked for `libc.so.6` at this moment.

## 8. Feedback and correction

Send your calculations and answers with `READY`. The instructor will give you a map, three symbols and a `rip`, and you say where the program stands. If you added the load address in question 2, look at the field `moves`, and say what the numbers of `nm` mean in such a file.
