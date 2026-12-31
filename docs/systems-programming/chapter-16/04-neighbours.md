---
sidebar_label: "04 · Neighbours"
mdx:
  format: md
---

# Lesson 04 — Sixty holes that are one

> **Chapter 16** · **Phase 1** · **Estimated time**: 20 min

## 1. Closing time

Tomas's first allocator works for a whole day. It serves the texts of a door computer, 60 blocks of 1,000 bytes in one piece. In the evening all 60 are freed. Nothing is in use any more. Then the nightly report asks for 1,500 bytes, and the allocator says: no room.

Tomas prints the free list. It has 60 entries of 1,000 bytes, one behind the other, without a single byte in between.

## 2. The cut stays

Lesson 03 explained holes **between** used blocks. Here nothing lies between them. The memory is in one piece, and only the notes say otherwise. Splitting cuts a large free block into small ones. If nobody ever undoes the cuts, the largest free block becomes smaller and smaller, and in the end every heap consists of crumbs.

The opposite of splitting is **merging**: when a block becomes free and its neighbour is free too, make one block of both. English texts also say *coalescing*.

## 3. Four cases and one question

When a block is freed, there are four cases:

| In front of it | Behind it | Result |
| --- | --- | --- |
| in use | in use | a new hole |
| in use | free | the hole behind now begins earlier |
| free | in use | the hole in front now ends later |
| free | free | **two** holes and the block become **one** |

The last case is the important one. If you forget it, the heap still recovers a little, but never completely.

The hard part is a question: *how do I find my neighbours?*

**The one behind** is easy. You know your own address and your own size from the header. `address + size` is where the next header begins, unless your block is the last one of its piece.

**The one in front** is harder. You cannot calculate backwards, because you do not know how long the block before you is. Allocators have found several answers:

- Keep the free list **sorted by address**. Then the neighbours in memory are neighbours in the list. Each `free` has to look for the right place first.
- Keep **all** blocks in a chain with links in both directions, the used ones too. Every header becomes larger.
- Write the size of a free block **at its end** as well, as a second note. Whoever stands behind it reads it directly in front of the own header. This trick is called a *boundary tag*. glibc uses it for its larger blocks, and that is what the 1 in Lesson 02 was for: it says whether such a note is there.

Each answer pays with something else: time, memory, or more complicated code.

## 4. Watch three frees

Five blocks A to E, each 1,000 bytes, begin at place 0, 1,000, 2,000, 3,000 and 4,000 of a piece. B is freed, then D, then C:

```text
step        holes, as place and size
free B      (1000, 1000)
free D      (1000, 1000)  (3000, 1000)
free C      (1000, 3000)
```

At the third step, C looks behind: `2,000 + 1,000 = 3,000`, and there begins the free D. It looks in front: B begins at 1,000 with a size of 1,000, so it ends exactly at 2,000. Both conditions hold, and three free blocks become one. The list has become shorter by a `free`.

![Five blocks A to E in a row, in four rows. First all are in use. Then B is free, then B and D, and after the third step one hole reaches from the start of B to the end of D.](../figures/16-04-merge.svg "Freeing C removes two borders at once.")

**`realloc` profits too.** You know from Chapter 04 that a block may move when it grows. It does not have to. If the memory behind it is free, the allocator can simply move the end of the block. A test program let a block grow from 1,000 to 100,000 bytes in 99 steps, with nothing else in the heap. **Measured result**: 99 calls, and the block moved 0 times. If another block stands behind it, `realloc` has to find a new place, copy, and free the old one.

## 5. Trade-offs and misconceptions

**Merge at once, or later?** Many programs free a block and ask for the same size again a moment later. Then merging and splitting again is wasted work. So glibc first puts small blocks aside without merging them. This is fast, and it is one more reason why a heap can hold many small free blocks for a while.

- **"Merging moves data."** No byte of any block moves. Only the notes change.
- **"Merging repairs fragmentation."** It repairs only the kind in which free blocks touch each other. The 20,000 holes of Lesson 03 each had a used neighbour on both sides, and merging would not have changed one of them.
- **"The next piece from the kernel continues the last one."** Sometimes it does, by chance. Between two pieces there can be something that is not yours. The allocator must know where a piece ends.

**Limit.** The example has blocks without headers, so that places and sizes are round numbers. In a real heap the header belongs to the block, and when two blocks are merged, the header of the second one becomes free memory too.

## 6. Knowledge Check

1. Six blocks A to F of 500 bytes lie side by side, beginning at place 0, and fill a piece. They are freed in this order: A, C, E, D, F. Write the list of holes with place and size after each step.
2. An allocator only looks at the neighbour **behind** and forgets the one in front. Three blocks lie in a row and fill a piece. In which order must they be freed so that one single hole remains? What remains for the opposite order?
3. The last block of one piece and the first block of the next piece are both free. The allocator enters them as one block, without comparing addresses. Describe what goes wrong when somebody uses this block.

## 7. Micro-exercise

The same idea exists in a calendar. A meeting room has free times, sorted by their start, as pairs of minutes since midnight: `540–600, 600–660, 720–750, 750–780, 780–840, 900–930`. Write a function in C that receives such an array of `struct slot { int from, to; }` and its length, joins all times that touch each other, and returns the new length. Test it with this list, with an empty list, and with one that has nothing to join. A good answer also says why three times in a row must become one, and which mistake in the loop would leave two.

## 8. Feedback and correction

Send your function, its three results and your answers with `READY`. The instructor will add a time that must go into the middle and touches both sides. If your answer to question 1 has a single hole at the end, count the frees and find the block that is still in use.
