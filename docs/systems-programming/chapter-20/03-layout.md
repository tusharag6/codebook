---
sidebar_label: "03 · Layout"
mdx:
  format: md
---

# Lesson 03 — One number out of 128 bytes

> **Chapter 20** · **Phase 1** · **Estimated time**: 20 min

## 1. How many cards have level 3?

A large customer has 1,000,000 cards. The question of the day is simple: how many of them have level 3? Tomas goes through the array in order, exactly as Lesson 02 recommends:

```c
typedef struct {
    int number;
    int level;
    char name[56];
    char note[64];
} card;                      // 128 bytes

for (int i = 0; i < 1000000; i++)
    count += cards[i].level == 3;
```

It takes 4.9 ms. Ines has the levels alone in a second array, `int levels[1000000]`, and counts there. Hers takes 0.4 ms. Both go straight ahead, from the first to the last.

## 2. In order, and still wasteful

Count lines. A card has 128 bytes, which is two lines. The loop needs 4 bytes from the first one. The next level lies 128 bytes further on, always in a new line.

| | One array of cards | Levels alone |
| --- | ---: | ---: |
| Bytes per card that the loop needs | 4 | 4 |
| Bytes from one level to the next | 128 | 4 |
| Levels in one line | 1 | 16 |
| Lines fetched | 1,000,000 | 62,500 |
| Time, measured result, best run | 4.9 ms | 0.4 ms |

1,000,000 / 16 = 62,500. The loop never reads the name. But most of the name travels along, because it shares a line with the level.

So a good order is only half of it. The other half is the question: **what lies next to the data that I need?** If it is other data that I need as well, I have already paid for it.

## 3. Hot and cold fields

A field that a frequent loop reads is called **hot**. A field that is needed only now and then is **cold**. The usual repair puts them apart: the hot fields go into a small struct or into arrays of their own, and the cold ones into a second array under the same index.

```c
int level[1000000];                                   // hot
struct { int number; char name[56]; char note[64]; } rest[1000000];   // cold
```

Card `i` is now `level[i]` and `rest[i]`. An array of whole structs is called an **array of structs**. One array for each field is a **struct of arrays**.

**What about a linked list?** In Chapter 05 you saw that a scattered list is hundreds of times slower than an array. Now you can explain it. For 1,000,000 nodes with 16 bytes each, 16 MB together, best run:

| | Time | Per node |
| --- | ---: | ---: |
| Nodes in the order of memory | 0.95 ms | 1 ns |
| Nodes in random order | 90.7 ms | 91 ns |

Look at the last number and at the table of Lesson 02. It lies between L3 and memory: nearly every step is a miss with full waiting time. Two things are missing in the random case:

- **Neighbours.** Four nodes share a line, but the other three are needed much later. By then the line is gone.
- **A glance ahead.** The processor watches the addresses. If they go straight on, it fetches the next lines **before** you ask. This is **prefetching**. In a scattered list, the next address stands inside the node that is still on its way. Nobody can fetch ahead what nobody knows yet.

This also explains why the 1,000,000 lines of section 2 cost only 4.9 ns each and not 120. They came in order, so most were on their way in time.

## 4. Four cards in memory

Here is the beginning of both layouts, with the array starting at address 0. Line 0 has the bytes 0 to 63:

```text
array of cards    level of card 0 at    4   line 0
                  level of card 1 at  132   line 2
                  level of card 2 at  260   line 4
                  level of card 3 at  388   line 6
levels alone      level of card 0 at    0   line 0
                  level of card 1 at    4   line 0
                  …
                  level of card 16 at  64   line 1
```

![Above, four cards of two lines each. The loop fetches the first line of each card and uses one small orange piece of it. Below, one line that holds the levels of 16 cards, all of them orange.](../figures/20-03-layout.svg "Above, 4 of 64 fetched bytes are used. Below, all 64.")

## 5. Trade-offs and misconceptions

- **Splitting has a price.** Whoever needs number, level, name and note of one card now touches two places instead of one. If you sort the cards, you must move both arrays in the same way. Forget one, and level and name no longer belong together.
- **Do not split before you have measured.** With 200 cards, everything fits into L1 or L2, and the split saves nothing that anybody will notice. The simple struct is easier to read.
- **Smaller is faster, too.** A `level` between 0 and 9 fits into one byte. Then a line has room for 64 of them. The gaps from Chapter 05 cost not only memory but also lines.
- **"Lists are slow" is too short.** A list whose nodes were made one after the other is often in order at first. It becomes scattered during months of adding and removing. Your test with fresh data will not show that.

**Limit.** Counting lines assumes that waiting for memory is the largest part. It also ignores the translation from virtual to physical addresses, from Chapter 15, which costs extra if you jump between many pages. The numbers above contain both, and you cannot separate them without counters of the processor.

## 6. Knowledge Check

1. A struct for a visit has 48 bytes: `long time`, `int door`, `int card` and a text of 32 bytes. A loop adds up something for all 3,000,000 visits and needs only `door`. About how many lines does it fetch as an array of structs, and how many if `door` has an array of its own?
2. The same data, but now each request asks for **all** fields of **one** visit, chosen at random. Which layout do you take, and how many lines does one request touch in each at most?
3. A colleague replaces the array in a program by a linked list, "because we often insert at the front". The nodes are 1,000,000 and the program walks through all of them once per second. Which measurement do you ask for before you agree?

## 7. Micro-exercise

A door keeps this table for 50,000 visitors: `name` (40 bytes), `photo` (8,000 bytes), `card` (4 bytes), `last_seen` (8 bytes), `allowed` (1 byte). Three things happen: at each beep of a card, all entries are searched for the `card`, and then `allowed` is read. Once per visit, `last_seen` is written. Once per day, the names are printed. Decide which fields lie together, and draw the arrays with their sizes in bytes. A good answer gives the number of lines for one search before and after, says into which level of the table in Lesson 02 the searched part now fits, and names one thing that has become harder.

## 8. Feedback and correction

Send your drawing and answers with `READY`. The instructor will add a new, frequent question to the table and ask whether your layout still holds. If you gave each field its own array without a reason, find two fields that are always used together, and count the lines for them once more.
