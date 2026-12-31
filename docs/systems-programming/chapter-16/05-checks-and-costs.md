---
sidebar_label: "05 · Checks and costs"
mdx:
  format: md
---

# Lesson 05 — Nobody freed it twice

> **Chapter 16** · **Phase 1** · **Estimated time**: 25 min

## 1. Two hours for a wrong word

The program that prints visitor badges has worked for a year. Today, with one certain visitor, it ends like this:

```text
welcome Anneliese Brandt-Richter
name is free
double free or corruption (!prev)
Aborted
```

Tomas reads "double free" and looks for the second `free`. He looks for two hours. There are two blocks, `name` and `badges`, and each is freed once. The program even stopped in the line `free(badges)`, and `badges` is used correctly everywhere.

## 2. The mistake was somewhere else

The other half of the message is the important one: "or corruption". The library did not see two frees. It read its own note in front of `badges`, and the note made no sense. Somebody had written over it.

The block `name` was made for 24 bytes. "Anneliese Brandt-Richter" has 24 letters. With the zero at the end, that makes 25. You know this mistake from Chapter 04: one place was forgotten.

## 3. One zero, read slowly

Tomas prints the number in front of `badges`, once before and once after the name is copied:

```text
number in front of badges: 0x7e1
number in front of badges: 0x700
```

`badges` was made for 2,000 bytes. With the rule from Lesson 02 the block takes 2,016 bytes, and `2,016 + 1 = 2,017 = 0x7e1`. In memory the smallest byte comes first, as in Chapter 02: `e1 07 00 00 …`. The first byte behind `name` is the byte `e1`. The zero of the text replaced it, and `0x7e1` became `0x700`.

This note is wrong in two ways. The size is now 1,792 instead of 2,016. And the 1 at the end is gone, the one that said "the block in front of me is in use". The wrong size was enough. `free(badges)` looked for the block behind it at `address + size`, as in Lesson 04. With 1,792 it landed inside `badges` itself, on bytes that were 0, and read them as a header. There the 1 is missing too: "the block in front of me is not in use". That block would be `badges`. So the library believed that `badges` was free already. This is what `!prev` means, and why the message begins with "double free".

![The header of badges lies directly behind the 24 bytes of name. In the upper row its first byte is e1. In the lower row the text fills all 24 bytes and its zero stands where e1 was.](../figures/16-05-overflow.svg "The mistake is in name. The program stops at badges.")

Between the mistake and the message, the program printed two lines and freed a block without a problem. In a large program there can be hours between them.

## 4. What an allocator can see

`free` can compare its notes with each other. Some checks cost nearly nothing:

- Is the address a multiple of 16? Every real block address is one.
- Does the size in the header make sense? Does the header carry a mark that only a real block has?
- Is the block already in the free list?

If something is wrong, the best reaction is to **stop at once** with `abort()`. It is tempting to ignore the error and go on. But then the allocator works with broken notes, and could hand out one block twice. Attackers know such situations well. A stopped program is a nuisance. A program with two owners for one block is a danger.

But an allocator sees only two moments: `malloc` and `free`. It is not there when you **write** or **read**. It cannot say which line did the damage, and it never notices a wrong read. The tools from Chapter 04 watch every access, and for this program they name the line of the `strcpy` at once:

```text
ERROR: AddressSanitizer: heap-buffer-overflow
WRITE of size 25
```

So the rule for the night is: if `malloc` or `free` complains, do not search in the line that it names. Run the program with the sanitizer.

**What does it all cost?** Times per call, **measured results** from our computer:

| What | Time |
| --- | ---: |
| `malloc` and `free` of 100 bytes, again and again | 5 ns |
| `malloc` for a million blocks that all stay | 80 ns each |
| One page from the kernel and back | about 9,000 ns |

The first row is fast because the block that came back last is handed out at once. Finished allocators do much to stay in this row:

- **Size classes**: one list for each size, for example one for 16, one for 32 and one for 48 bytes. No searching, because every block in the list fits. The price is internal fragmentation.
- **A store for each thread.** A thread is a second line of work inside one process, and Chapter 21 explains it. If all of them share one heap, they have to wait for each other. With their own stores they do not, but free memory in one store does not help the others.

## 5. Trade-offs and misconceptions

- **"It worked in the test, so the copy is right."** With 23 letters nothing happens. With 24 the program stops, and only because `badges` is freed later. Without this `free`, the damage would have stayed unnoticed.
- **"The library found the bug."** It found a consequence. If the damaged bytes had made sense by chance, it would have said nothing.
- **"More checks are always better."** The sanitizer makes a program about twice as slow and needs much more memory. In tests this is cheap. On a server you usually keep only the quick checks.

**Limit.** The messages, and the cases in which they appear, belong to this version of glibc. The same mistake can look different on another system, or not appear at all.

## 6. Knowledge Check

1. A block for 20 bytes gets a text with 22 letters and its zero. Use the table and the rule from Lesson 02: is a header damaged? Will glibc notice, and will the sanitizer? Which of the two would you want to use before the next release?
2. A service ends with `free(): invalid size`. The report names a function that only closes a list. Write the first three things that you do, in order, and give the reason for the first one.
3. A server with 64 threads makes and frees millions of small blocks, and most of the threads wait for the heap. Which idea from section 4 helps, and what can happen to the memory use of the server afterwards?

## 7. Micro-exercise

Write the badge program: `name` with 24 bytes, `badges` with 2,000 bytes that you leave empty, a `strcpy`, and both frees with a `printf` after each. Predict for names with 23, 24, 25 and 40 letters what happens without the sanitizer: does it end normally, and if not, in which line? Run all four. Then run the four with `-fsanitize=address`. A good answer is a table with eight results. Mark the row in which the program is wrong and glibc says nothing, if there is one, and say why that is the worst row.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will show you a message of the allocator and ask for your next command. If you began to read the function that the message names, go back to section 3 and count the lines between the mistake and the end.
