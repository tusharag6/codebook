---
sidebar_label: "04 · Shared libraries"
mdx:
  format: md
---

# Lesson 04 — It worked on web-03

> **Chapter 17** · **Phase 1** · **Estimated time**: 20 min

## 1. The wrong version of something

`battery` prints the charge of a door's battery. Tomas built it on `web-03`, tested it there, and copied it to `web-04`:

```text
$ ./battery
./battery: libdoor.so: version `SHOP_2' not found (required by ./battery)
```

He copied the program correctly. `cmp` finds no difference. "Then it is not the program," says Ines. "It is what the program expects to find."

## 2. Borrowed code

In Lesson 03, everything a program needs was copied into it. If 200 programs on a server do that with the C library, the same code lies 200 times on the disk and in memory, and a repaired library helps nobody until 200 programs are linked again.

A **shared library** (`.so`, shared object) solves this. The linker does not copy anything. It only checks that the names exist, and writes into the executable: "needs `libdoor.so`, needs `libc.so.6`". The rest is done later, **at each start** of the program. Shared libraries are the normal case. Every program that you have built in this Track, except with `-static`, borrows the C library.

## 3. Who joins them at the start?

Look at a program with `file`: `dynamically linked, interpreter /lib64/ld-linux-x86-64.so.2`. This interpreter is the **dynamic linker**. When you start `battery`, the kernel loads two things: your program and the dynamic linker. The dynamic linker runs first. It

1. reads which libraries are needed, and what those need themselves;
2. looks for each one: in the variable `LD_LIBRARY_PATH`, in folders that the program names itself, then in a list of the system's folders;
3. maps each file into memory, with the `mmap` of Chapter 15;
4. fills the holes: for each wanted name, the address in the library. A shared program keeps these addresses together in one table, so that its code need not be changed;
5. jumps to the start of your program.

![The kernel loads battery and the dynamic linker. The dynamic linker finds libdoor.so and libc.so.6, maps both, writes the addresses of door_battery and printf into a table in battery, and then starts it.](../figures/17-04-dynamic.svg "All this happens at every start, before the first line of main.")

You can watch step 4. `LD_DEBUG=bindings` makes the dynamic linker talk (shortened):

```text
$ LD_DEBUG=bindings ./battery 2>&1 | grep -E "door_battery|printf"
binding file ./battery to libc.so.6: normal symbol `printf' [GLIBC_2.2.5]
binding file ./battery to libdoor.so: normal symbol `door_battery' [SHOP_2]
```

Behind each name stands a **version**. A library can say: "`door_battery` exists since version `SHOP_2`". The program remembers which versions it was linked with. That is what went wrong on `web-04`: the library there is older and knows only `SHOP_1`.

## 4. Three failures, and what they look like

`ldd` lists what a program needs and what was found (shortened):

```text
$ ldd battery
    libdoor.so => /srv/tools/libdoor.so
    libc.so.6 => /usr/lib/x86_64-linux-gnu/libc.so.6
    /lib64/ld-linux-x86-64.so.2
```

| Message | Exit code | Meaning |
| --- | ---: | --- |
| `version 'SHOP_2' not found` | 1 | The library is there, but too old |
| `libdoor.so: cannot open shared object file` | 127 | The library is not there, or not in a folder that is searched |
| `cannot execute: required file not found` | 127 | The **dynamic linker** is not there. The message comes from `bash`. `sh` says only `not found`, although the program is there. |

In practice the first one mostly reads ``version `GLIBC_2.38' not found``. It happens when you build on a new system and run on an old one. The reverse works: the C library keeps its old versions, so an old program runs on a new system. Hence the rule: **build on the oldest system that you want to support**, or link statically.

## 5. Trade-offs and misconceptions

| | Static | Shared |
| --- | --- | --- |
| Size of `price` | 816,816 bytes | 15,832 bytes, plus 2,190,608 for the library, once for all |
| A bug in the library | Link and copy every program again | Replace one file, start the programs again |
| On another computer | Runs | Runs if the libraries fit |

**Somebody else can step in between.** If the variable `LD_PRELOAD` names a library, it is loaded first, and its functions win over those of the C library. Chapter 16 used this to give a real program your `malloc`. It is a good tool for measuring and testing. The same mechanism is a danger if an attacker controls the variables. So the dynamic linker limits it for programs that run with more rights than their user.

- **"`ldd` only looks" is not quite right.** It may start the dynamic linker of the program that it examines. For a file you do not trust, use `readelf -d file` and read the lines with `NEEDED`.
- **A running program keeps its old library.** Replacing the file helps only after a restart. You know why from Chapter 07: the inode stays while somebody uses it.
- **A repaired library can break a program.** The programs were built for its behaviour, sometimes for behaviour that nobody promised. The reading has a famous case with `memcpy`.

**Limit.** Versions protect only libraries whose authors keep them carefully, as the C library does. Many libraries have none. Then a program starts and calls a function that has the right name and the wrong meaning.

## 6. Knowledge Check

1. A security hole is found in the C library at 10:00, and at 10:05 the file is replaced on `web-03`. Which of these are safe at 10:06: `sort`, started at 10:06; a server program running since Monday; the static `price`, started at 10:06?
2. Tomas copies `libc.so.6` from `web-03` into the system folder of `web-04` to repair a "version not found". Why is this much more dangerous than copying `libdoor.so`?
3. You start a program in your own shell from Chapter 10. It ends with 127 and says "No such file or directory", with the name of the program. But `ls` shows the program. Which file is missing? How do you find its name without starting the program?

## 7. Micro-exercise

Take `tax.c` from Lesson 01 and build a library: `gcc -shared -fPIC tax.c -o libtax.so`, then `gcc price.c -L. -ltax -o shop`. Start `shop` and read the message. Repair it with `LD_LIBRARY_PATH`. Now change the tax rate, build only the library again, and start `shop`, without building `shop`. A good answer shows the message, both exit codes of `shop`, and the output of `nm shop | grep tax`, and says in which of the five steps the program got its function.

## 8. Feedback and correction

Send your output and answers with `READY`. The instructor will give you one of the three failures and ask what you check first. If your repair for everything is "link statically", say who has to do what when the next hole in the C library is found.
