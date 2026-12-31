---
sidebar_label: "05 · Transactional outbox"
mdx:
  format: md
---

# Lesson 05 — An order committed. Who will tell the warehouse?

> **Chapter 22** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

A PulseShop order is ready for packing. The order database shows the new state. The warehouse never receives the notification because the broker was unreachable during the sale. The application restarted and forgot which orders still needed an announcement. Scanning every ready order would also include parcels the warehouse already packed.

An **announcement** is a message that says something happened. The **broker**, from Chapter 17, carries it to the services that care, here the warehouse.

## 2. Why store an obligation to publish?

The order change and its announcement form the dual write from Lesson 01. Sending the message inside the application’s database transaction does not make the broker a participant. The broker could accept the message while the database later rolls back. Moving the send after commit leaves a crash gap. That is the gap Chapter 17 named and left open.

Both wrong orders fail. Commit then send: a crash between them leaves an order that nobody hears about. Send then commit: the warehouse can pack an order that the database never saved.

Ask what the database can guarantee by itself. It can commit the order change and a durable description of the message that should follow. The **transactional outbox** pattern puts those two facts inside one local transaction. Under the model, a rollback leaves neither new fact. After commit another process can discover the obligation even if the original caller disappears.

It is like putting the letter in your out tray in the same movement as writing the entry in your ledger. Posting it can happen later, and the tray shows what is still to be posted.

## 3. Draw the boundary of the local commit

An **outbox entry** identifies an event and the information needed to publish it. An event records something that happened, such as “order 42 became ready at version 7”. The event identity distinguishes a repeat publication from a new change. The order identity groups related changes. A **version** is a position in the history of that order under an agreed ordering rule.

For example, the transaction might save these two rows together. The data is invented.

```text
orders:  order 42 | ready   | version 7
outbox:  E7       | order 42 | became ready, version 7 | not yet published
```

A **relay** is a worker that makes committed events available to a broker. It might periodically read committed entries, called polling. Another option is **change data capture**, reading a stream of committed changes from a database. Both approaches need a way to recover progress after interruption. They differ in load, operating complexity and how long old changes remain available. Polling is simple and adds queries even when nothing is new. Change data capture follows the database's own record of changes and needs more setup.

The word comes from a relay race: the database hands the message over, and the relay carries it the rest of the way. **Recover progress** means knowing, after a restart, which entries are still to be sent.

![The orders database commits order 42 and event E7 in one transaction. The relay reads the event, publishes it to the broker, receives a confirmation and records its progress. The broker delivers the event to the warehouse.](../figures/22-05-outbox.svg "Only the dashed box is one decision. Every arrow outside it can be cut and tried again, because E7 stays in the database.")

The bottom row is deliberately loose about timing. A warehouse could receive the message before the relay records progress. The broker’s **publisher confirmation** tells the sender what the broker accepted under its configured rules. A **consumer acknowledgement** is a separate signal from a receiver to the broker. Check routing and durability too. In RabbitMQ, a message broker, even an unroutable publication can receive a publisher confirmation.

**Routing** means deciding which queue a message goes to, as in Chapter 17. A message is **unroutable** when no queue matches it, so nobody will ever receive it unless the sender is told.

## 4. Crash between two durable facts

**Theoretical estimate from synthetic timestamps.** Assume a durable, correctly routed broker that can accept two copies with the same identity. One relay eventually restarts. It cannot ask the broker whether a previous publication succeeded.

| Time | Durable evidence |
| --- | --- |
| 0 ms | Order 42 and event E7 commit together. |
| 8 ms | Broker accepts E7. |
| 9 ms | Relay crashes before recording completion. |
| 5,000 ms | Relay restarts. Its last saved position still precedes E7. |

Compare this with a second history where the relay crashed at 7 ms before the broker accepted anything. The recovered local evidence is identical. Skipping E7 risks permanent loss in one history. Sending it again risks a repeat in the other. Even a fast confirmation cannot remove every possible crash between independent systems.

The relay cannot tell the two histories apart, so it must pick one rule for both. Sending again is the safer rule here, because a repeat can be detected by its identity and a missing event cannot be detected by the receiver.

**At-least-once publication** means every committed obligation eventually reaches the broker one or more times under stated progress assumptions. It requires retained work, eventual recovery, successful attempts and a way past permanent failures. A finite trace ending during a crash may still have pending entries. An outbox cannot make a permanently unavailable broker accept work.

## 5. Trade-offs and misconceptions

- **Published is not processed.** If the warehouse packs one parcel for each copy it receives, two copies mean two parcels. It has to recognise event E7 and record its own change in one atomic step, and remember E7 long enough. A printed label or a call to another company needs its own protection.
- **Order is a separate question.** If “cancelled, version 8” arrives before “ready, version 7”, applying both as they come reverses the buyer’s decision. Decide where order matters and what to do about a gap. One strict order for all purchases would let one slow item hold up the rest.
- **Checkout can look healthy while the warehouse falls behind.** Watch how many events are waiting, how old the oldest one is and how fast you can work them off.
- **The table grows.** Published entries have to be removed or archived after a time, or the table and its indexes keep growing.
- **An outbox is not a saga.** A saga coordinates decisions between several participants. An outbox makes one participant’s announcement reliable. Neither proves that the right parcel reached the buyer.

## 6. Knowledge Check

1. A warehouse receives E7 for a rolled-back order. Which local guarantee should you investigate, and what evidence would you compare?
2. If the relay records completion before contacting the broker, draw a failure that breaks the publication promise.
3. Which signal tells you that the warehouse actually completed packing, and who must produce it?

## 7. Micro-exercise

Draw a timeline for a library notifying a borrower of a returned book. Include one lost confirmation and one conflicting later event. Mark the event identity, the book identity and the evidence needed before sending a second notification.

## 8. Feedback and correction

Send your timeline and answers with READY. The instructor will check each durability boundary and distinguish repeated publication from repeated processing.
