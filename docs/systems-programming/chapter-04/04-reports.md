---
sidebar_label: "04 · Reports"
mdx:
  format: md
---

# Lesson 04 — Sixty lines at two in the morning

> **Chapter 04** · **Phase 1** · **Estimated time**: 20 min

## 1. A wall of numbers

Ines gets a message in the night: the test of the greeting display has failed. Attached is a report with sixty lines of addresses, names of files nobody has written, and a table of zeros. Tomas scrolls to the end and reads "ABORTING". "It has aborted," Tomas reports. Ines asks three questions about the report. All three answers stand in it, and they lead straight to the line with the bug.

## 2. Why is the report so long?

A heap bug happens in one place and shows up in another. Tomas would like to know "which line is wrong?", but the tool cannot say that. It can only say what it saw: this line used a block that had been given up over there. So the report tells the whole life of the block. It is long because it contains three stories.

## 3. The three stories

This is the report for the display from Lesson 03. Most lines from inside libraries were left out:

```text
ERROR: AddressSanitizer: heap-use-after-free on address 0x76294b3e0010
READ of size 2 at 0x76294b3e0010 thread T0
    #3 0x61c985dc1320 in main /home/you/play/uaf.c:19

0x76294b3e0010 is located 0 bytes inside of 16-byte region [0x76294b3e0010,0x76294b3e0020)
freed by thread T0 here:
    #0 0x7a094d12a3ff in free ../../../../src/libsanitizer/asan/asan_malloc_linux.cpp:51
    #1 0x61c985dc12b8 in main /home/you/play/uaf.c:13

previously allocated by thread T0 here:
    #0 0x7a094d12b60f in malloc ../../../../src/libsanitizer/asan/asan_malloc_linux.cpp:67
    #1 0x61c985dc125e in main /home/you/play/uaf.c:7
```

Read it with four questions:

1. **What?** `heap-use-after-free`, and `READ`. Somebody read a block that had been freed.
2. **Where was it used?** The first line that shows **your** file: line 19, the `printf`.
3. **Who gave it up?** Below `freed by`: line 13.
4. **Who made it?** Below `previously allocated by`: line 7.

Now you have the question that solves the case: *should line 13 not have freed it, or should line 19 not have used it?* The tool cannot answer that. It depends on who owns the block.

![A time line of one block with three marks. Line 7 malloc, line 13 free, line 19 printf. The part between line 7 and 13 is marked as alive, the part after it as given up. Each mark is connected to the heading in the report under which it appears.](../figures/04-04-report.svg "The report tells the story backwards: last use first, birth at the end.")

Everything below `Shadow bytes` is the tool's own bookkeeping. You can ignore it.

## 4. Other reports, same reading

**Writing past the end.** The place for the zero was forgotten:

```text
ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7128009e0018
WRITE of size 9 at 0x7128009e0018 thread T0
    #1 0x62e2d316a2a1 in main /home/you/play/vg.c:10

0x7128009e0018 is located 0 bytes after 8-byte region [0x7128009e0010,0x7128009e0018)
allocated by thread T0 here:
```

"0 bytes **after** 8-byte region" is the most useful line. The block has 8 bytes, 9 were written, and the first bad byte lies directly behind the end. "0 bytes after" nearly always means "one too many".

**A leak** is reported when the program ends:

```text
ERROR: LeakSanitizer: detected memory leaks

Direct leak of 13 byte(s) in 2 object(s) allocated from:
    #1 0x5797c125b3c6 in copy_text /home/you/play/leak.c:7
    #2 0x5797c125b608 in main /home/you/play/leak.c:18
```

There is no line for the bug, because the bug is a line that does not exist. You learn who **made** the blocks. The second line, the caller, is often more useful than the first: `copy_text` is right, and `main` forgot to free.

**Without a rebuild.** Sometimes you have only the finished program. Then `valgrind` can run it and watch each access:

```text
$ valgrind -q --leak-check=full ./leak
welcome Mia
welcome Leonhard
==478== 13 bytes in 2 blocks are definitely lost in loss record 1 of 1
==478==    at 0x4850858: malloc (vg_replace_malloc.c:447)
==478==    by 0x4001210: copy_text (leak.c:7)
==478==    by 0x400128A: main (leak.c:18)
```

"Definitely lost" means that no address of the block exists any more. The number 478 is the number of the running program. The words differ, but the four questions are the same.

## 5. Trade-offs and misconceptions

| | Sanitizer | `valgrind` |
| --- | --- | --- |
| Needs | A new build with `-fsanitize` | The finished program, better with `-g` |
| Speed | About half | Often 20 times slower or worse |
| Arrays on the stack | Yes | Mostly not |
| Variables without a value | No | Yes |

- **Repair only the first report.** After the first damage, everything else can be a consequence. Repair, build, run again.
- **"The bug is in the line at the top" is wrong.** That is where it was noticed.
- **"No report, so no bug" is wrong.** Both tools see only what runs. If your input never reaches the line, nobody reports anything. That is why you first need an input that triggers the bug.
- **Do not use both at once.** A program with the sanitizer does not run under `valgrind`.

**Limit.** The leak report counts what is lost at the end. A list that grows for three weeks and is freed properly at the end is no leak for the tool. For the server it is just as bad.

## 6. Knowledge Check

1. A report says `heap-buffer-overflow`, `READ of size 1`, `0 bytes after 5-byte region`, and the block was made for the text `Tomas`. What was probably forgotten, and why is it a READ here?
2. In a `heap-use-after-free` report, the freeing line is `free(old)` in `rename_host`, and the using line is a `printf` in `show_last`. Which question do you ask before you change anything?
3. For which of these would you take `valgrind`: a program from a supplier without source code; a test that already takes 30 minutes; an array on the stack; a wrong total that changes from run to run?

## 7. Micro-exercise

Take the three broken versions that you kept from Lesson 01 and Lesson 03, or write them again: a missing `+ 1`, a missing `free`, and a use after `free`. Build each with the sanitizers, and answer the four questions from the report alone. Then build them without and run them with `valgrind`. A good answer is a table with one row per bug and tool: what, used where, freed where, made where. Mark each cell that stays empty and say why.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will send a report without the source code and ask for the story of the block. If you named a line from a library file such as `asan_malloc_linux.cpp`, go down the list to the first file that is yours.
