---
sidebar_label: "06 · IDs without asking"
mdx:
  format: md
---

# Lesson 06 — Who hands out the next return number?

> **Chapter 15** · **Phase 1** · **Estimated time**: 30 min

## 1. Two returns, one number

Seller 407 moves from shard A to shard B on a Tuesday night. The copy stops at return 5510. Shard B already has a return 5510. It belongs to another seller, and it is about a broken lamp instead of a pair of boots.

Nobody made a mistake. Each shard numbered its own returns, 1, 2, 3 and so on. Each number was unique on its shard. Now support must tell two buyers which parcel "5510" is.

A number is only unique within the group that hands it out. Once records from two groups meet, as they do in a move, the groups' numbers collide.

## 2. Why not ask one machine?

One database can number the returns for everybody. PostgreSQL has a tool for this, a **sequence**, which hands out the next number to whoever asks. The numbers are unique.

The price is a question for every new record. If the sequence lives 12 ms away, each return waits 12 ms longer. If its database stops, no shard can create a return, even though every shard is healthy. You split the data, and all of it still depends on one place.

How can two machines pick numbers at the same moment, without talking, and never pick the same one?

## 3. Give each machine its own numbers

They can, if the numbers were divided before anyone picked. Then no two machines can ever choose from the same set.

The idea is the same as two shop tills with separate receipt books: one uses numbers 1,000 to 1,999 and the other 2,000 to 2,999, and neither has to phone the other.

**Divide by blocks.** A central counter hands out 1,000 numbers at a time. Machine A gets 4,000 to 4,999 and uses them from memory.

**Divide by machine and time.** Build each number out of three parts. Twitter published this layout in 2010 under the name **Snowflake**. A bit is a 0 or a 1, and *n* bits can hold 2ⁿ different values.

The three parts are written next to each other to make one long number, like a date written as year, month, day. A **64-bit** number uses 64 bits of space, and here they are `1 unused + 41 time + 10 machine + 12 counter = 64`.

![A 64-bit number. One bit is unused, 41 bits hold the time in milliseconds, 10 bits hold the machine number and 12 bits hold a counter within the millisecond.](../figures/15-06-layout.svg "The time comes first, so numbers sort by time. The machine number is what keeps two machines apart.")

- **Time**, in milliseconds since a start date you choose. 2⁴¹ ms is about 69 years.
- **Machine number.** 2¹⁰ = 1,024 machines, each with a different one.
- **Counter.** It starts at 0 in each new millisecond. 2¹² = 4,096 values, so one machine can create at most 4,096 × 1,000 = 4,096,000 numbers per second. When a millisecond is used up, the machine waits for the next one.

Two machines differ in the middle part. Two numbers from one machine differ in the time or the counter.

**Reading one ID.** Machine 7, in millisecond 98, creating its first number, produces a value made of 98, then 7, then 0. No other machine can produce it, because none has machine number 7. Machine 7 cannot produce it again while its clock moves forward.

**Divide by luck.** A **UUID** is a 128-bit identifier with a standard format. Version 4 fills 122 of the bits at random. Two equal ones are so unlikely that most systems accept the risk. Version 7 puts the time in milliseconds into the first 48 bits and, in its simplest form, random bits into the 74 that are free.

## 4. The clock steps back

**Theoretical estimate.** To make the parts readable, write them in decimal: milliseconds, then two digits for the machine, then two for the counter. Machine 03 has a correct clock at first. The clock of machine 07 is 5 ms slow.

| Real time | Machine | Its clock | Number |
| --- | --- | --- | --- |
| 98 ms | 03 | 98 | 98 03 00 |
| 100 ms | 03 | 100 | 100 03 00 |
| 100 ms | 03 | 100 | 100 03 01 |
| 103 ms | 07 | 98 | 98 07 00 |
| 104 ms | 03 | set back by 6 ms, shows 98 | ? |

Row four was created last and sorts before both numbers from 100 ms. It is unique all the same. So these numbers are only **roughly sorted**. Two numbers from different machines tell you the order only when their times are further apart than the clocks can disagree.

Row five is worse. Chapter 03 mentioned that the clock on the wall can be moved backwards. If machine 03 trusts it, the counter starts again at 0 and the result is 98 03 00. That number exists already.

Twitter's program remembered the last time it had used. While the clock showed something earlier, it refused to create numbers. That protects a running process. After a restart the memory is gone, so you need a second rule, such as storing the last time or waiting before the first number.

## 5. Trade-offs and misconceptions

| Way | Asks another machine | Size | Order |
| --- | --- | --- | --- |
| One sequence | Every time | 8 bytes | Rising in the order of asking, with gaps |
| Blocks | Once per block | 8 bytes | Rising only inside a block |
| Time, machine, counter | Only for the machine number | 8 bytes | Roughly by time |
| UUID version 7 | Never | 16 bytes | Roughly by time |
| UUID version 4 | Never | 16 bytes | None |

- **"No coordination" has one exception.** Someone must make sure that no two machines have the same machine number. That is hard when containers come and go every minute. Then the number is a claim with a time limit, with the problems of Chapter 14, Lesson 07.
- **The order decides where new rows land.** In Chapter 13, Lesson 02, random IDs went to any page of the index, and rising IDs to the last one. The same happens between shards. With range placement on a number that starts with the time, all new rows go to one owner.
- **A gap is not a lost record.** Failed transactions and crashed machines leave gaps. Do not count records by subtracting numbers.
- **JavaScript can damage a large number.** A `number` is exact for whole numbers only up to 2⁵³ − 1. Send a 64-bit ID as text.
- **An ID is not a secret.** It can show when a record was created. Check the reader's permission every time.

**What to use by default.** With one database, its sequence is simple and fine. When several machines must create IDs without asking each other, UUID version 7 needs no setup at the cost of 16 bytes. Choose the 8-byte layouts when size matters and you can manage machine numbers.

## 6. Knowledge Check

1. A team keeps 41 bits for the time and changes the rest to 8 bits for the machine and 14 for the counter. How many machines and how many numbers per millisecond does that allow? Would you choose it for 600 small containers?
2. Machine A takes the block 7,000 to 7,999 and crashes after using 7,137. Machine B is working through 8,000 to 8,999. Which numbers never appear? Does 8,002 prove that its return was created after 7,130?
3. All clocks agree within 10 ms. Two returns from different machines carry times that are 4 ms apart, and another two are 30 ms apart. What may you say about the order in each pair?
4. Someone copies a server with its settings, and both copies now run as machine 03. When exactly do they create the same number? Why might a short test miss it?

## 7. Micro-exercise

Start Node.js by typing `node`, then predict and run `const id = (100000000000n << 22n) | (7n << 12n) | 3n` followed by `[id >> 22n, (id >> 12n) & 1023n, id & 4095n, String(id), Number(id)]`, where the `n` marks a whole number of any size, `<<` and `>>` move the bits left and right, `|` joins the parts and `& 1023n` keeps only the last 10 bits. Say which part each of the first three results is, find the result that is no longer the same ID, and explain in one sentence what a web page would do wrong with it.

## 8. Feedback and correction

Send your four answers, the output and your sentence with `READY`. The instructor will take away one of the three parts and ask what goes wrong, then restart a machine whose clock is slow. Correct any answer that treats a larger number as proof of a later event.
