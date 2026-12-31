---
sidebar_label: "02 · Elf"
mdx:
  format: md
---

# Lesson 02 — It stopped at 1144

> **Chapter 17** · **Phase 1** · **Estimated time**: 25 min

## 1. A crash without a name

The night log of `web-03` has one line about the canteen program: `price stopped at 1144`. That is an address, in base 16, counted from the beginning of the program. Tomas looks at two files of C code and does not know where 1144 is. "The file knows it," says Ines. "It has a list. Read it like an archive."

## 2. A file made of tables

After Lesson 01 the names of your variables are gone. The names of your **functions** are still there, because the linker needed them. They stand in a table in the file: this name, this address, this many bytes. With it you can translate in both directions. `nm` reads this table, and so does every debugger and every tool that shows you a function name.

To read it, you need the format. On Linux, object files, executables and shared libraries all have the same one: **ELF**, Executable and Linkable Format.

## 3. Four places to visit

Chapter 09 walked through a `tar` file from the front to the back. An ELF file is different. It is a net of tables with offsets, and you jump.

**1. The ELF header** is at offset 0 and has 64 bytes. It starts with the magic bytes `7f 45 4c 46`, which is `.ELF`. Then come two bytes for 64-bit and little-endian. Later fields say for which processor the file is, and where the next table stands.

**2. The section headers.** The rest of the file is divided into **sections**, each with one kind of content. A section header has 64 bytes and says: type, permissions, offset in the file, size.

| Section | Content |
| --- | --- |
| `.text` | The instructions |
| `.rodata` | Constants, such as the texts in your `printf` |
| `.data` | Global variables with a starting value |
| `.bss` | Global variables that start as 0. Only the size is noted, no bytes stand in the file. |
| `.symtab` | The **symbol table** |
| `.strtab` | Its names: a **string table** |

**3. The symbol table** is an array. A **symbol** is a name with a place. Each entry has 24 bytes: where the name starts, what kind it is, in which section it lies, its address, its size.

**4. The string table** holds all names, one behind the other, each with a `\0` at its end. That way an entry has a fixed size although names are long and short. The field `sh_link` in the section header of `.symtab` holds the number of the section with its names.

`<elf.h>` has a struct for each of them: `Elf64_Ehdr`, `Elf64_Shdr` and `Elf64_Sym`. `man 5 elf` explains every field.

## 4. By hand, once

This is `price`, built with `gcc -O1 price.c tax.c -o price`. At offset 0x28, the header holds the offset of the section headers:

```text
00000020: 4000 0000 0000 0000 9836 0000 0000 0000
```

Little-endian: 0x3698 = 13,976. There are 29 section headers. `readelf -SW price` prints them all. Two of them interest us:

```text
[Nr] Name      Type     Off    Size   ES  Lk
[26] .symtab   SYMTAB   003038 000378 18  27
[27] .strtab   STRTAB   0033b0 0001d9 00   0
```

The table has 0x378 / 0x18 = 888 / 24 = 37 entries. Take number 34. It stands at 0x3038 + 34 × 24 = 12,344 + 816 = 13,160 = 0x3368:

```text
00003368: af01 0000 1200 0c00   name at 0x1af, kind 0x12, section 12
00003370: 4011 0000 0000 0000   address 0x1140
00003378: 1c00 0000 0000 0000   size 0x1c = 28 bytes
```

The name is at 0x33b0 + 0x1af = 0x355f:

```text
0000355f: 7769 7468 5f74 6178 00   with_tax.
```

Section 12 is `.text`, so it is code. In the kind 0x12, the 1 means **global**, visible for other files, and the 2 means function. A `static` function has a 0 in front and is **local**.

Now the question from section 1. `with_tax` starts at 0x1140 and has 0x1c bytes. The next free address is 0x115c. 0x1144 lies inside. The program stopped 4 bytes behind the start of `with_tax`.

![The chain of offsets. The header points to the section headers. Number 26 leads to the symbol table and number 27 to the names. Entry 34 contains a name offset and the address 1140, and the name offset leads to with_tax.](../figures/17-02-tables.svg "Two arrows leave the orange entry: one to its name, one to its code.")

`nm` prints this as one line per symbol, with a letter for the place:

```text
                 U __libc_start_main@GLIBC_2.34
0000000000001129 T main
0000000000001140 T with_tax
```

`T` is code in `.text`, `D` data, `B` the zeros of `.bss`, `R` read-only data. A small letter means local. `U` is undefined: this file wants the name and does not have it.

## 5. Trade-offs and misconceptions

`strip price` removes the symbol table. Here the file shrinks from 15,832 to 14,328 bytes, and it still runs, because the processor needs addresses and no names. The price comes at night: 1144 stays 1144. Many companies ship the stripped file and keep a copy with symbols at home.

- **"The symbol table contains my variables" is true only for global ones.** A local variable has no fixed address, it lives in a stack frame. Where it is stands in the debug information that `-g` adds.
- **An address in the file is not yet an address in memory.** Lesson 05 brings the two together.
- **The names of the sections are only a habit.** Type and flags decide what a section is.

**Limit.** An ELF file can lie like any other file. A name offset may point outside the string table, a size may be 4 billion, and a table may be shorter than the header says. Everything from Chapter 09, Lesson 04, holds here too. `nm` is often the first tool that touches an unknown program.

## 6. Knowledge Check

1. An ELF file has a symbol table at offset 5,000 with entry size 24, and its names start at offset 9,000. Entry 10 begins with the bytes `0c 00 00 00`. At which two offsets do you look?
2. The symbol table has 37 entries, and `nm` prints 30. Entry 0 is always empty, and some entries stand for source files. How many entries must stand for source files if `nm` is right? How do you check it with `readelf -sW`?
3. `int seats[100000];` stands outside of every function. How much longer does this line make the executable, and in which section does the variable lie? What changes with `= {1}`?

## 7. Micro-exercise

Build `price` from Lesson 01 with `-O1`, and find `main` as in section 4, only with `xxd` and `readelf -SW`. Write down each offset with its calculation: the entry, the name, the address, the size. Then check with `readelf -sW price`. Your numbers may differ from the page. A good answer names the byte range of `main` and says which function contains the address `main + 23`.

## 8. Feedback and correction

Send your calculation and answers with `READY`. The instructor will give you three addresses and ask for the function of each, and one of them lies in none. If you searched for the name `with_tax` with `grep` and took the first hit, explain what is missing between a name and its address.
