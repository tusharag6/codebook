---
sidebar_label: "05 · Read it again"
mdx:
  format: md
---

# Lesson 05 — Can we read last Tuesday again?

> **Chapter 18** · **Phase 1** · **Estimated time**: 35 min

## 1. The fraud score was wrong for three days

On Friday the fraud team finds a bug. Since Tuesday, its service has given every paid order a risk score of zero. Then the team asks for the paid orders of the last three days, to score them again. The broker has nothing to offer. Its queue deleted each event when the fraud service acked it. Receipts had no bug, and nobody wants to send three days of receipts twice.

To **score** an order here means to give it a number for how likely it is to be fraud. The orders still exist in the database. What is gone is the stream of events that the fraud service works from.

## 2. Why does reading destroy the event?

A queue treats an event as a job. Once the job is done, the copy has no purpose. That is right for "make a label".

But "order 101 was paid" is a fact. It stays true after somebody has read it. A second reader, a corrected reader or a reader that is built next month may need it too. So separate two things that the queue ties together: **keeping** the event, and **knowing who has read it**.

## 3. One list, many bookmarks

Keep the events in a **log**. In Chapter 14 a log was an ordered record of a database's changes. Here it holds events, and new ones are only added at the end. Reading changes nothing in it. Each reader remembers its own place. The idea fits in an array and two numbers:

Think of a printed book that several people read, each with their own bookmark. Reading a page does not remove it, and moving one bookmark does not move the others.

```ts
const log = ["paid 7", "paid 8", "cancelled 7", "paid 9"];
const next = { receipts: 0, fraud: 0 };
const read = (group: "receipts" | "fraud") =>
  next[group] < log.length ? log[next[group]++] : undefined;
read("receipts"); read("receipts"); read("fraud");
log.push("paid 10");
console.log(read("receipts"), "|", read("fraud"), "|", log.length);
next.fraud = 0;
console.log(read("fraud"), "|", next);
```

**Reading the code.** `log` holds the events. `next` holds one bookmark per reader, the position of the event it will get next. `next[group]++` gives back the current position and then adds 1 to it. When a bookmark reaches the end of the list, `read` returns `undefined`.

**Apache Kafka** is a widely used broker built this way. Its words:

- A topic is split into **partitions**, the lanes of Lesson 03. Each partition is its own log. Events with the same key go to the same partition, and order holds only inside it.
- An event's position in its partition is its **offset**: 0, 1, 2 and so on. The examples here assume that no number is skipped and that only age deletes events. Real Kafka can skip offsets, and a size limit can delete events sooner.
- A **consumer group** is a set of consumers that share one job, such as all copies of the fraud service. The group saves the next offset to read for each partition. Saving it is called **committing** the offset.
- **Retention** is how long events are kept, read or not. After that, the oldest are deleted.

With a retention of 7 days, an event written on Monday at noon can be read until about the following Monday at noon. Reading it ten times or never makes no difference. Real deletion happens in blocks of the log, so an event can stay somewhat longer than the set time.

Within a group, each partition belongs to one consumer at a time. Another group has its own offsets and reads the same events independently.

Put the two ideas together for order 101. Its events have the key `101`, so they all go to one partition. In the fraud group that partition has one owner, which handles them in offset order. In the receipts group a different consumer handles the same events, at its own speed.

![A topic with four partitions. In the fraud group, consumer 1 reads partitions 0 and 1, consumer 2 reads partition 2 and consumer 3 reads partition 3. In the receipts group, one consumer reads all four.](../figures/18-05-groups.svg "Groups do not share: each one gets all four partitions. Consumers inside a group do share: each partition has one owner.")

So the number of partitions limits how many consumers of one group can work side by side. When a consumer joins, leaves or stops answering, Kafka hands out the partitions again. This is a **rebalance**. The new owner starts at the last committed offset.

For example, if consumer 2 in the figure stops, its partition 2 is given to consumer 1 or 3, which continues from the offset that the group last saved for partition 2.

## 4. Follow one partition

This is a **theoretical example**. "Next" is the offset a group will read next. Lag, from Lesson 02, is the number of kept events from that offset to the end.

| Step | Offsets kept | Receipts next | Fraud next | Fraud lag |
| --- | --- | --- | --- | --- |
| Start | 40 to 45 | 46 | 43 | 3 |
| Fraud handles 43 and 44, then commits | 40 to 45 | 46 | 45 | 1 |
| A new event arrives | 40 to 46 | 46 | 45 | 2 |
| Fraud handles 45 and crashes before it commits | 40 to 46 | 46 | 45 | 2 |
| Fraud restarts, handles 45 again, then commits | 40 to 46 | 46 | 46 | 1 |
| The bug is found, and the team sets fraud back to 40 | 40 to 46 | 46 | 40 | 7 |

**Reading the lag column.** Offsets are counted including both ends. From 43 to 45 there are three events, 43, 44 and 45. After the reset, offsets 40 to 46 are seven.

![A partition with offsets 40 to 46. The receipts group will read 46 next. The fraud group was also at 46 and is moved back to 40. The events themselves do not change.](../figures/18-05-replay.svg "Replay moves one bookmark. The other group and the log stay as they are.")

The crash repeats Chapter 17. Handle first and commit after, and a crash causes a repeat: at-least-once. Commit first, and a crash loses the event: at-most-once. The fraud service must therefore make a repeated score harmless.

Replay has a price in time. **Theoretical estimate**, with synthetic numbers: 30 events/s, spread evenly over four partitions. Four fraud consumers handle 100 events/s each.

- Three days hold 30 × 86,400 × 3 = 7,776,000 events.
- The group handles 400 events/s while 30 new ones arrive, so it gains 370 per second.
- 7,776,000 ÷ 370 ≈ 21,000 s, almost 6 hours.

A day has 86,400 seconds. The group does not get all of its 400 events/s for the old backlog, because 30 of them are spent keeping up with new orders.

During those hours a new order waits behind the old ones for its score. If that is too late, leave the live group where it is and let a second group read the old events. An old result must then never overwrite a newer one.

At 2 KB per event, one copy of 7 days takes 30 × 2 KB × 604,800 s ≈ 36 GB. Real clusters keep several copies.

## 5. Trade-offs and misconceptions

- **"A log keeps everything."** It keeps what retention allows. If fraud's place is older than the oldest kept event, the gap is lost, as in Lesson 02.
- **"Kafka gives us exactly-once."** In a limited place. Kafka can put the output events and the consumer's new offset in one transaction, and readers can be set to see only finished transactions. That covers reading from Kafka and writing to Kafka. An email or a courier call is outside. There you still need the idempotent consumer of Chapter 17.
- **Replay repeats side effects**, meaning actions that reach outside the program. A replayed fraud score overwrites a number. A replayed receipt goes to a real inbox.
- **One stuck event holds up its partition.** The group saves one place, not a tick for every event. Decide whether to skip it, park it or wait.
- **A queue is often the better fit.** Choose RabbitMQ or a similar queue for independent jobs that need their own ack, retry or delay, and for more workers than you want partitions. Choose a log when several groups need the same facts, when order per key matters, or when you must read again.
- The line is getting thinner. RabbitMQ offers streams, which are logs. Kafka offers share groups, ready for production since version 4.2, in which consumers ack single events and may outnumber the partitions.

## 6. Knowledge Check

1. A topic has 6 partitions. The search group runs 4 consumers and the statistics group runs 8. How many consumers in each group have work? Does a slow statistics group change the place of the search group in the log?
2. A consumer fetches offsets 500 to 519 and commits 520 at once. It crashes after it has handled 507. Which events does the next owner handle, and which guarantee is this?
3. Retention is 3 days. On Friday at noon you find a bug that began on Monday at noon. What can the log give you, and where could the rest come from?

## 7. Micro-exercise

Write down what the two `console.log` lines in section 3 will print, then save the code as `log.ts` anywhere outside the repository and run it with `node log.ts`; after that, add a third group to `next` and to the type of `read`, start it at `log.length` below the last line, push one more event and read it, and explain in two sentences what this group can never report on.

## 8. Feedback and correction

Send your prediction, the real output and your answers with `READY`. The instructor will move one group's offset and ask who notices, check that you keep the committed offset apart from the work that was really done, and ask for the retention that your replay needs. Correct any sentence in which reading an event removes it.
