---
sidebar_label: "07 · Split one counter"
mdx:
  format: md
---

# Lesson 07 — Can 1,800 people press Like at once?

> **Chapter 15** · **Phase 1** · **Estimated time**: 30 min

## 1. The button that slowed down the shop

A singer wears a PulseShop jacket on television. Within a minute, 1,800 people per second press Like on its page. The number under the heart climbs slowly, then the button stops answering. Soon other pages are slow as well.

The database is not short of memory or disk. Nearly all of its connections are waiting for the same thing: one row that says `likes = 48210`.

A **connection** is one open line from the application to the database, and there is a limited number of them (Chapter 03). When all are waiting on one row, none is left for anybody else.

## 2. Why can one row not go faster?

To add 1, a transaction changes the row. Until it commits, every other transaction that wants to change this row must wait. The changes happen one after the other, however many machines send them.

The waiting comes from the **row lock** of Chapter 12: the first transaction to change the row holds it until it commits.

**Theoretical estimate.** Suppose each transaction holds the row for 5 ms.

```text
1,000 ms / 5 ms = 200 changes per second, at most
1,800 wanted − 200 finished = 1,600 more waiting every second, if nobody gives up
```

**Reading the sums.** One change at a time, 5 ms each, gives 200 in a second (1,000 ms). The other 1,600 wait, and in the next second another 1,600 join them.

Each waiting request also holds a database connection. That is why pages without a Like button suffer too.

Lesson 02 named a limit: no placement rule splits a single key. The jacket is one key with one row. A bigger fleet leaves that row where it is.

## 3. Turn one number into several

Adding has a useful property. The order does not matter, and you can add parts separately and join them later. So you do not need *the* number while you count. You need it only when somebody looks.

`3 + 4 + 5` gives 12 in any order. "Set the price to 10" and "set the price to 12" do not commute: the order decides the result. Splitting into slots works for the first kind of change and not for the second.

Give the jacket 16 rows instead of one. Each row is a **slot** and holds a part of the count. A like picks one slot at random and adds 1 there. To show the count, add up all 16. This is a **sharded counter**, also called a slotted counter.

For example, with four slots holding 12, 9, 15 and 11, the count shown is `12 + 9 + 15 + 11 = 47`. A new like changes only one of the four numbers.

![Four likes on one row run one after the other and finish at 20 milliseconds. On four slots all four run at the same time and finish at 5.](../figures/15-07-slots.svg "Theoretical estimate, 5 ms for each change, and each like happens to pick a different slot. The work is the same. Only the waiting disappears.")

How many slots? In theory, 1,800 / 200 = 9, so 9 would do if the likes were spread perfectly. Random choice is never perfect. Sometimes three likes pick the same slot and wait for each other. Sixteen slots put the average at 1,800 / 16 = 112.5 per slot each second, well below 200.

First ask *what* is full. If the row is the limit, 16 rows in one database are enough. If the whole machine is the limit, the slots must live on different shards. Then the slot number has to be part of the shard key.

## 4. The reader pays

Before, showing the count read one row. Now it reads 16. With 20,000 page views per second, that is 320,000 row reads.

So most systems add a second step. A job adds up the slots every 5 seconds and stores the total in one ordinary row. Pages read that row.

| | One row | 16 slots, added on every read | 16 slots, total every 5 s |
| --- | --- | --- | --- |
| Changes per second, at most | 200 | 3,200 if spread evenly | 3,200 if spread evenly |
| Rows read for one page | 1 | 16 | 1 |
| How old is the number? | Current | Current, if all slots are read at one moment | Up to 5 s, or more if the job is late |

You moved the cost from the writer to the reader, and then exchanged it for age. For a number under a heart, five seconds are fine.

"At one moment" needs care. In one database, one statement can see all slots as they were at the same instant. Across shards, the reader asks one after another while likes keep coming. If likes are only ever added, the sum still lies between the true count at the start and the true count at the end. If people can also take a like back, even that is no longer certain.

## 5. Trade-offs and misconceptions

- **It does not make "add 1" safe to repeat.** A like is stored, but the reply is lost. The phone sends it again, a different slot adds 1, and the count is wrong for ever. More slots do not help. As in Chapter 08, the service needs to recognise the same action. It can store one record per buyer and product, and change a slot only when that record is new. Both must succeed together. That is easy in one database. If the slots live on several shards, choose the slot from the buyer's number and not at random, so that the record and its slot share a shard.
- **It cannot guard a limit by itself.** "Stop at exactly 500" needs one place that knows the current total. The slots together know it, but no single slot does. A buyer who reads all slots, sees 499 and adds 1 may not be alone. Two buyers can both see 499.
- **Giving each slot its own allowance is a different design.** Ten slots with 50 pieces each can never sell more than 500. But a buyer can be refused by an empty slot while another still has pieces. Then you have to move pieces between slots.
- **More slots are not free.** Every reader or summing job touches all of them, also for the thousands of products that nobody likes today. Start with one row. Split only the counters that need it.
- **It counts events, not people.** "How many *different* visitors?" is another question, because the same person can appear in two slots.

**Signs that you need it, and that you do not.** You need it when transactions queue on one row and its changes are all additions. You do not need it for a product that gets a like a minute, or for a number that must be checked before each change.

## 6. Knowledge Check

1. A faster disk cuts the time a transaction holds the row to 2 ms. How many changes per second can one row take now? What is the smallest number of slots for 1,800 likes per second if they were spread perfectly?
2. A quiet product gets 50 likes and 30,000 page views per second. A colleague gives it 100 slots, added up on every view. Calculate the rows read per second and say what you would do instead.
3. The first 300 donors to an animal shelter get a mug. Donations are counted in 10 slots, and a job writes the total into one row every 5 seconds. The website promises a mug while that row shows less than 300. Donations arrive at 40 per second, and the row was just updated to 299. How many mugs too many can be promised before the next update? Why does updating every second not solve the problem?
4. Your dashboard shows 90,000 likes, but there are only 89,400 records of buyer and product. Name one cause that fits this Lesson and one fact you would check.

## 7. Micro-exercise

People may now take a like back. Two slots on different shards hold 5 each, and a reader asks for slot 1 first and slot 2 second. Write a trace with one like and one taken-back like in which the reader reports a total that was never true at any moment, list the true total after every step, and then name one page where this does not matter and one where it does.

## 8. Feedback and correction

Send your trace and answers with `READY`. The instructor will replace likes by something that must not pass a limit, and ask which of your answers changes. Correct any trace that changes a slot without saying whether the reader had already seen it.
