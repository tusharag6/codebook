---
sidebar_label: "02 · Cache lines"
mdx:
  format: md
---

# Lesson 02 — The same sum, nine times slower

> **Chapter 20** · **Phase 1** · **Estimated time**: 20 min

## 1. Two loops change places

The camera at the loading bay takes pictures of 4,000 × 3,000 points. A program adds up the brightness of all points, to find out whether the lamp is broken. Tomas and Ines each write this function:

```c
int (*picture)[4000];              // 3,000 rows with 4,000 numbers each

for (int y = 0; y < 3000; y++)     // Ines: row by row
    for (int x = 0; x < 4000; x++)
        sum += picture[y][x];

for (int x = 0; x < 4000; x++)     // Tomas: column by column
    for (int y = 0; y < 3000; y++)
        sum += picture[y][x];
```

Both give the same sum. Ines's loop needs 2.9 ms, Tomas's 25.6 ms.

## 2. Is it more work?

A tool that counts instructions, `cachegrind`, says no:

| | Row by row | Column by column |
| --- | ---: | ---: |
| Instructions, simulated result | 60,015,007 | 60,024,007 |
| Reads of the picture | 12,000,000 | 12,000,000 |
| Time, measured result, best of 75 | 2.9 ms | 25.6 ms |

The same additions, the same numbers, nine times the time. So the time does not lie in the additions. The processor is **waiting**, and what it waits for is memory.

## 3. A small store next to the processor

Memory is far slower than the processor. While one number comes from there, this processor could do hundreds of additions. So it keeps copies of what it used last in a small, fast store of its own. This store is a **cache**. If a number is in it, the processor hardly has to wait. That is a **hit**. If not, it is a **miss**, and the block has to be fetched. When the cache is full, an old copy has to go.

And here is the fact that explains the picture. A cache never fetches one number. It fetches a block of 64 bytes, a **cache line**, that begins at an address divisible by 64. Ask for one `int`, and you get the 16 that share its line. The bet is: whoever reads one byte soon wants its neighbours.

There is not one cache but several, one behind the other, each larger and slower than the one before. For this computer:

| Store | Size | Time for one read, measured |
| --- | ---: | ---: |
| L1, one for each core | 32 KB | 1.1 ns |
| L2, one for each core | 1 MB | 3.3 ns |
| L3, shared by all cores | 16 MB | about 20 ns |
| Memory | several GB | about 120 ns |

These times come from a program that jumps around in a block of the matching size, so that each read has to wait for the one before. Yours will differ. Ask with `lscpu`.

Your program contains nothing about all this. It says `picture[y][x]`, and the hardware decides where the copy comes from.

## 4. Count the lines

C puts the rows one after the other. One number has 4 bytes, so one row has 4,000 × 4 = 16,000 bytes, which is 250 lines.

**Row by row.** The first number brings 15 neighbours with it, and they are the next ones Ines needs. One miss, then 15 hits:

```text
12,000,000 numbers / 16 per line = 750,000 lines
```

**Column by column.** The number below is 16,000 bytes away, so it is in another line. One column touches 3,000 lines and uses 4 bytes of each. L1 has room for 32,768 / 64 = 512 lines. When Tomas comes back for the second column, the lines of the first are no longer in L1. Each number needs a fetch of its own:

```text
12,000,000 numbers, 1 per fetch = 12,000,000 lines
```

![A picture as rows of cache lines with 16 numbers each. Row by row, one line is fetched and all 16 numbers are used. Column by column, a new line is fetched for each number and 15 numbers go unused.](../figures/20-02-lines.svg "Both loops pay for whole lines. Only one of them uses what it paid for.")

`cachegrind` contains a model of a cache and counts there: 750,003 lines against 12,000,002. The three and the two come from other data nearby. The arithmetic fits.

## 5. Trade-offs and misconceptions

- **"Memory is one large array with equal prices" is wrong.** C lets you write as if it were so. The price of `a[i]` depends on what you touched before.
- **"Twice as many instructions, twice as slow" is wrong for data that does not fit into a cache.** Count lines first, then instructions.
- **The language does not matter, the layout does.** A two-dimensional list in JavaScript or Python has the same problem, and it often adds an address for each row or each number.
- **You cannot see misses in the source.** The Chapter's tools `prof` and `bench` show **where** and **how much**, not **why**. If a simple loop over much data is far too slow, think of lines.
- **A cache is not something you fill or empty yourself** in normal programs. You choose the order and the layout. The rest is not yours.

**Limit.** The model here has 512 places, and any line can lie in any of them. A real L1 lets each line lie in only 8 of them, chosen by its address. If the distance from row to row is a large power of 2, many lines compete for the same few places. A picture of 4,096 × 4,096 numbers showed that here: with another setting of the compiler, column by column was 17 times slower, and at 4,000 × 4,000 only 7 times. So the simple count tells you the direction, and a measurement tells you the size.

## 6. Knowledge Check

1. The camera gets a new format with **one byte** per point, still 4,000 × 3,000. How many lines are fetched row by row, and how many column by column?
2. A program reads one `int` out of every 4,096 bytes of a file that lies in memory, 40,960,000 bytes in total. How many lines does it fetch, how many bytes is that, and how many of these does it use?
3. Column by column needs 16 times as many fetches into L1, but only about 9 times the time. Look at the table of stores. How much room do the 3,000 lines of one column need, and what does that explain?

## 7. Micro-exercise

Write the program from section 1 with both loops, fill the picture with small numbers, and take the time inside of the program with `clock_gettime`. Build it with `gcc -O1`. At the end, print both sums, or the compiler may leave the loops out. Run it five times and take the best. Then make the picture 80 × 80 and repeat each sum 2,000 times. **Before** you run it, calculate how many lines this picture has and predict the relation of the two times. A good answer has the prediction with its calculation, four times, and an explanation of the difference between the large and the small picture.

## 8. Feedback and correction

Send your times and answers with `READY`. The instructor will change the size of a number or of a row and ask for the new count of lines. If you wrote that Tomas's loop "calculates more", go back to the first table and name the row that says otherwise.
