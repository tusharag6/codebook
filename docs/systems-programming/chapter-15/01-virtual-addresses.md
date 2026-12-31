---
sidebar_label: "01 · Virtual addresses"
mdx:
  format: md
---

# Lesson 01 — One address, two answers

> **Chapter 15** · **Phase 1** · **Estimated time**: 20 min

## 1. Twenty-one people and four people

A small program on `web-03` keeps the number of people in a building. Tomas starts it twice at the same moment, for two buildings, with 21 and with 4. Both print the address of their variable, and what stands there:

```text
0x40402c holds 21
0x40402c holds 4
```

"They use the same memory," he says. "In a moment one of them will destroy the number of the other." He waits. Nothing is destroyed. Both numbers stay right for days, at one and the same address.

## 2. What would go wrong with real addresses?

Suppose an address were simply the number of a byte in the memory chips. Then three things would be hard:

- **Two copies of one program.** The compiler has written `0x40402c` into the executable. Both copies would meet there.
- **Protection.** Any wrong pointer could reach into any other program. Your bug in Chapter 03 would have damaged the door program of somebody else.
- **Room in one piece.** A program that needs 100 MB would have to find 100 MB of free neighbours, and never move again.

So the number in your pointer is not the number of a chip cell.

## 3. A translation on every access

What your program uses is a **virtual address**. The number that really goes to the memory chips is the **physical address**. Between the two, the processor translates, at every single access.

A list with one line per byte would be larger than the memory itself. So the translation works in blocks of 4,096 bytes. Such a block of virtual addresses is called a **page**. The place in the chips that holds one page is a **page frame**. It has nothing to do with the frames on the stack from Chapter 03.

4,096 is 16 × 16 × 16. In hexadecimal, the split is therefore easy to read: the last three digits say where inside the page, and everything before them is the number of the page.

```text
address 0x40402c   =   page 0x404,  place 0x02c in it
```

The list of translations is called the **page table**. **Each process has its own.** The kernel writes it, and the processor reads it. When the kernel lets another process run on this processor, it also tells the processor to use the other table.

This is what makes the same address harmless:

| | Page | Its own table says | Physical address |
| --- | --- | --- | --- |
| First copy, 21 people | `0x404` | frame `0x1a7` | `0x1a702c` |
| Second copy, 4 people | `0x404` | frame `0x2c3` | `0x2c302c` |

The frame numbers here are invented. Your program cannot see the real ones, and it never needs them. Note that the place inside the page, `02c`, is the same on both sides. Only the page number is translated.

![Two processes use address 0x40402c. The page table of the first leads page 0x404 to frame 0x1a7, which holds 21. The page table of the second leads the same page to frame 0x2c3, which holds 4.](../figures/15-01-page-table.svg "One virtual address, two tables, two places in memory.")

## 4. See the split yourself

`>> 12` removes the last 12 bits, which are the last three hexadecimal digits. `& 0xfff` keeps only them:

```c
unsigned long n = (unsigned long)&counter;
printf("page %lx, place %03lx\n", n >> 12, n & 0xfff);
```

For a function, a global variable, a block from the heap and a local variable, one run printed:

```text
page 5feb74faa  place 189     main
page 5feb74fad  place 014     counter
page 5feba01e6  place 010     block from malloc
page 7ffc32773  place e18     local variable
```

The numbers of the pages are enormous. Page `7ffc32773` would mean 128 **terabytes** of memory in front of it. This laptop has 8 GB. That is possible because the table has lines only for the pages that are in use. All other page numbers simply have no line.

**What if there is no line?** Then the processor cannot translate. It stops the instruction and calls the kernel. In most cases your program ends there, and Lesson 02 shows how to read that end. In others the kernel helps, and Lesson 03 uses this.

## 5. Trade-offs and misconceptions

Every access needs a translation, and the table itself lies in memory. If each access really had to look there, all programs would be several times slower. So the processor remembers the translations it used last. Work that stays inside a few pages profits from this. Work that jumps through many gigabytes pays for it. Chapter 20 measures such effects.

- **"Virtual means that it is not real."** The bytes are in real chips. Only their number is translated.
- **"Two processes can never share memory."** Two tables can lead to the same frame. The kernel does that on purpose, and Lesson 05 counts it.
- **"I can send a pointer to another process."** You can send the number. The other process translates it with its own table and finds something else, or nothing.
- **"Neighbours in my array are neighbours in the chips."** Inside one page they are. The next page can lie anywhere.

**Limit.** 4,096 bytes is the usual size on x86-64. `getconf PAGESIZE` prints it. Some ARM computers use 16 or 64 KB, and Linux can also use pages of 2 MB for large blocks. The split into page and place stays, but at another digit.

## 6. Knowledge Check

1. The table of a process leads page `0x7f3` to frame `0x0b2`, and page `0x7f4` to frame `0x9d0`. Which physical addresses do `0x7f3ffe` and `0x7f4001` have? What does this say about a variable of 8 bytes that begins at `0x7f3ffe`?
2. An array of 10,000 bytes begins at address `0x404f00`. On how many pages does it lie? Show the calculation.
3. Tomas writes the address of a variable into a file. Another program reads the file and follows the address. Describe two different things that can happen.

## 7. Micro-exercise

Write the program from section 4 with the four addresses. Run it three times, and predict before the second run which of the eight numbers will change. A good answer is a table with three runs, marks the numbers that stayed the same, and gives a guess why it is simple to move whole pages and not single bytes. One of the four places behaves differently from the others. Name it: there, the kernel also chooses a start inside the page. Then look up `getconf PAGESIZE` on your computer.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will give you an address and a table with four lines, and ask for the physical address. If you translated the last three digits too, look at the row of the table in section 3 again: which part appears unchanged on both sides?
