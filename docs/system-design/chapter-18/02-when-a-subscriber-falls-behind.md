---
sidebar_label: "02 · When a subscriber falls behind"
mdx:
  format: md
---

# Lesson 02 — One slow screen froze every order

> **Chapter 18** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

A live sales screen in the office subscribes to `orders.paid`. Its laptop goes to sleep at lunch, but the connection stays open. The broker keeps saving events for it. After two hours the broker runs out of memory and stops. Labels, receipts and stock all stop with it, because of one screen that nobody was watching.

A **connection** is the open network link between two programs. An open link does not prove that the program at the other end is still reading from it.

## 2. Why is one slow subscriber everybody's problem?

Ask first what a broker does for a subscriber that is not reading. The answer depends on the product and its settings.

- **Live only.** The broker gives an event to whoever is connected at that moment. Redis Pub/Sub, a feature of the Redis data store, works this way. A stock counter that is off for a minute at 30 events/s misses 1,800 events and never sees them.
- **Stored.** The broker keeps the subscriber's copy until it has been read, or keeps one shared log of events for a set time (Lesson 05). The counter returns and catches up, as long as its events are still there.

Neither is wrong. A live price display needs only the next price. A stock count needs every event, or a way to repair itself. The rest of this Lesson is about the cost of storing.

A **slow consumer** is a subscriber that receives events more slowly than they are published. The difference has to sit somewhere. With a copy for each subscriber, it sits separately for each one.

Think of a tap filling a bucket faster than a hole empties it. The water level is the memory in use, and it rises for as long as the difference lasts.

**Theoretical estimate**, with synthetic numbers. Events arrive at 30 per second and each takes 2 KB. A sleeping subscriber falls behind by 30 × 2 KB = 60 KB every second. After two hours that is 60 KB × 7,200 s = 432 MB, for one screen. Ten such screens need 4.3 GB.

A **KB** is about a thousand bytes and a **MB** about a thousand KB. In the same way a **GB** is about a thousand MB.

The publisher cannot see this. Its own calls keep succeeding until the shared broker fails for everyone.

![Line chart of memory for one sleeping subscriber. Without a limit it reaches 432 megabytes after two hours. With a buffer of 1,800 events it stays at 3.6 megabytes.](../figures/18-02-memory.svg "Theoretical estimate, 30 events/s of 2 KB. The flat line is cheap because it loses events. What it loses is the policy you choose below.")

## 3. Four honest answers to a full buffer

A **buffer** is the memory that holds events between arrival and reading. Give each subscriber its own buffer with a fixed size. Then decide, in advance and by name, what happens when it is full. That decision is the **slow-consumer policy**.

| Policy | What happens to the new event | Who pays |
| --- | --- | --- |
| Drop the oldest | It is stored. The oldest unread event is lost. | the slow subscriber loses history |
| Drop the newest | It is not stored for this subscriber | the slow subscriber loses what is recent |
| Disconnect | The subscriber is removed and must start again | the slow subscriber, but it knows |
| Refuse the publication | Nobody gets it. The publisher is told. | the publisher, and every other subscriber |

There is no fifth policy that costs nothing. "Keep everything in memory" only means that the machine chooses the moment.

The choice is a business decision more than a technical one. Ask what the subscriber is for, and what happens to a person if one event never reaches it. Then ask whether that person would rather have old data, partial data or an error message.

Two rules make any policy usable.

- **Loss must be visible.** Count lost events and tell the subscriber, or number the events so that it can see a gap: 41, 42, 45. A subscriber that does not know it missed something will show a wrong total with confidence.
- **There must be a way to recover.** After a gap, a stock counter can ask the order service for the current count and continue from there.

## 4. Six events, three screens

Each subscriber has a buffer for 2 events. The fast one reads after every event. The other two never read. This is a **theoretical example**.

| Event | Fast | Asleep, drop the oldest | Asleep, disconnect |
| --- | --- | --- | --- |
| 1 | reads 1 | [1] | [1] |
| 2 | reads 2 | [1, 2] | [1, 2] |
| 3 | reads 3 | [2, 3], drops event 1 | full, disconnected, event 3 not stored |
| 4 | reads 4 | [3, 4], drops event 2 | not a subscriber |
| 5 | reads 5 | [4, 5], drops event 3 | not a subscriber |
| 6 | reads 6 | [5, 6], drops event 4 | not a subscriber |

The fast subscriber was never delayed. Both sleepers have a fixed cost of two events. When the first one wakes it has the two most recent events and a count of four lost ones. The second must subscribe again and load a fresh state.

In the table, `[2, 3]` is the content of a buffer: the unread events it holds, oldest on the left. "Drops event 1" means that event 1 will never reach this subscriber.

With "refuse the publication", event 3 would not have been accepted at all. The fast screen would have missed it too, because of someone else's sleep. That is right only when losing an event is worse than stopping sales.

The fixed cost is what protects the broker. Whatever the sleepers do, each can hold two events and no more, so the memory needed is known before the day starts: at most the buffer size times the number of subscribers times the largest event size, plus the broker's own bookkeeping, provided that the number of subscribers and the size of an event are limited too.

Real products differ even inside one family. In NATS, a messaging system, some client libraries drop events when their limit is reached, one makes the reader wait, and one has no limit unless you set it. Check the exact library before you rely on it.

## 5. Trade-offs and misconceptions

- **"A bigger buffer solves it."** It buys time for a short burst. At 30 events/s a buffer of 1,800 covers one minute. A subscriber that is always slower fills any size.
- **"Drop the oldest is careless."** For a temperature, a price or a position, only the latest value matters. Dropping the newest there would show an old value for longer.
- **Storing on disk moves the limit.** Systems such as Apache Kafka, a stored event log, keep events for a set time and let each reader keep its own place. A slow reader costs almost nothing until its place is older than the oldest kept event. Then it loses events too.
- **Disconnecting can start a stampede.** If 500 screens are cut off at once and all reconnect at once, each asking for a full state, the recovery is a new overload.
- Measure how far each subscriber is behind, its **lag**, in events and in seconds. For example, if the newest event is number 500 and the subscriber has read up to 470, it is 30 events behind, which at 30 events/s is 1 second. One average over all subscribers hides the single one that is stuck.

## 6. Knowledge Check

1. An event is 5 KB, events arrive at 200 per second, and a subscriber may use 20 MB. How many events fit, and how long can it sleep before the policy acts?
2. Choose a policy for each: a live "orders today" number, a service that must record every refund for the tax office, and a warehouse screen that can reload its full list. Which one needs more than a memory buffer?
3. A subscriber uses "drop the newest" and nobody counts lost events. Describe what its operator sees on the day it falls behind for ten minutes, and why it takes a week to notice.

## 7. Micro-exercise

Add a fourth subscriber to the table. It has a buffer for 2 events and drops the newest. Right after event 4 it reads everything it has. For each step, write its buffer, its lost count and the gap it can see.

## 8. Feedback and correction

Send the extended table and your answers with `READY`. The instructor will recount kept plus lost plus read events for each subscriber, check that every policy names who pays, and ask how the subscriber learns about its loss. Fix any row in which an event disappears without being counted.
