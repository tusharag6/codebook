---
sidebar_label: "05 · Growing tables"
mdx:
  format: md
---

# Lesson 05 — Fast in the morning, slow at night

> **Chapter 05** · **Phase 1** · **Estimated time**: 20 min

## 1. A thousand and twenty-four hooks

The new counter with its hash table is a success. Tomas gave it 1,024 buckets. In the morning, with 10,000 addresses, the answer comes at once. In the evening there is a million, and the tool has not finished after 40 seconds. Nothing in the code has changed. Worse, one version of the program prints 1,024 lines, and all of them show the same address, the last one of the log.

## 2. Why did the table stop being fast?

A lookup is fast because a chain is short. With a million texts and 1,024 buckets, a chain has almost 1,000 nodes on average. You are back at searching, only in 1,024 small piles.

The number of texts divided by the number of buckets is called the **load factor**. It is the average length of a chain. In the morning it was about 10. In the evening it was almost 1,000. So the number of buckets must grow with the texts.

## 3. Grow, and move everybody

You know the trick from Chapter 04: do not grow by a fixed step, but double. When there are as many texts as buckets, so at the load factor 1, take twice as many.

But one thing is different from the buffer. You **cannot copy** the buckets as they are. The place of a text is `hash % buckets`, and the number of buckets has just changed:

```text
door-07   hash 386,076,857    % 8 = 1     % 16 = 9
lab-02    hash 135,667,385    % 8 = 1     % 16 = 9
door-70   hash 302,041,667    % 8 = 3     % 16 = 3
mail-01   hash 3,889,111,662  % 8 = 6     % 16 = 14
```

Each text has to be placed again. This is called **rehashing**. The nodes themselves can stay in their blocks. Only the arrows are put in a new way. If each node remembers its hash, you do not even have to calculate it again.

![Above, eight buckets, where bucket 1 holds the chain door-07 and lab-02, bucket 3 holds door-70 and bucket 6 mail-01. Below, sixteen buckets, where door-07 and lab-02 have moved to bucket 9, mail-01 to 14, and door-70 is still in 3.](../figures/05-05-rehash.svg "The nodes stay in their blocks. Only the arrows are new, and nobody may be forgotten.")

**Measured result**, both built with `-O2`, for lines that are all different:

| Lines | 1,024 buckets | Growing |
| ---: | ---: | ---: |
| 10,000 | 0.005 s | 0.003 s |
| 100,000 | 0.50 s | 0.04 s |
| 1,000,000 | stopped after 40 s | 0.75 s |

Look at the first row. With small numbers both are equally good. This is why the mistake passed every test.

## 4. Who owns the key?

And the 1,024 equal addresses? The tool reads each line into the same array and gives its address to the table:

```c
char line[256];
while (fgets(line, sizeof line, stdin) != NULL)
    table_add(t, line, 1);
```

If the table stores the **address** `line`, all its nodes point to the same array. What do they all contain at the end? The last line. You know the picture, it is the two cold rooms from Chapter 03. The comparison fails too: `strcmp` compares the array with itself and always finds the text "already there". So no bucket gets a second node.

The rule from Chapter 04 decides it. The caller will overwrite the array, so the table cannot borrow it. The table needs **its own copy** of each new key, and it is the owner of that copy. For a key that is already there, no copy is needed.

So a table owns three kinds of blocks: the array of buckets, the nodes, and the copies of the keys. At the end all of them must be freed, in an order in which you do not lose the way.

## 5. Trade-offs and misconceptions

Most additions take the same short time. One in a while takes long, because everybody moves. On average that is cheap, as you saw with the buffer. For a program that must always answer quickly, one long pause can be a problem. Some databases therefore keep two tables for a while and move a few texts with each lookup.

- **"More buckets are always better" is wrong.** Empty buckets cost memory, and walking through all of them takes time.
- **A key must not change while it is in the table.** With other letters it would belong to another bucket, and nobody would find it.
- **"Hash tables take the same time for any size" is a simplification.** It holds for the number of steps, not for the time of each step. A table that is larger than the processor's fast memory waits longer for each node, as in Lesson 02.
- **There are other ways.** Many modern tables have no chains. They put the texts directly into the array and look at the next place if one is taken.

**Limit.** The times contain reading and printing as well. They compare two versions on one computer and say nothing about other programs.

## 6. Knowledge Check

1. A table starts with 16 buckets and doubles when a text is added to a table that has as many texts as buckets. How many buckets does it have after 1,000 different texts? How many times did it grow?
2. In a table with 8 buckets, a text lies in bucket 5. In which buckets can it lie after doubling to 16, and why in no others?
3. A colleague copies the key on **every** call of `table_add`, also if it is already there. The results are right. Which bug does this lead to, and how would you notice it?

## 7. Micro-exercise

On paper, write the steps for growing a table: which blocks are made, which are freed, and in which order the arrows of one node are changed. Then play it with five nodes and the hashes 3, 8, 11, 16 and 19, from 8 buckets to 16. Draw the chains before and after. A good answer shows every chain, marks the moment at which one node is reachable from neither table, and says what happens if there is no memory for the new array.

## 8. Feedback and correction

Send your drawing, the steps and your answers with `READY`. The instructor will ask how your steps behave if they stop in the middle. If a node disappeared in your drawing, look at its `next`: you probably used it after you had changed it.
