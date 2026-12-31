---
sidebar_label: "06 · A second table for reading"
mdx:
  format: md
---

# Lesson 06 — The refund that the page did not show

> **Chapter 18** · **Phase 1** · **Estimated time**: 35 min

## 1. Ines pressed Refund twice

Ines sells lamps on PulseShop. She refunds order 88, the page reloads, and the order still says "paid". She presses Refund again. Last week the team gave the seller page its own table, because the old query over five tables took 2.4 s. The page is fast now, and sometimes wrong. What is that new table, and was it the right repair?

A **query** is a question put to the database. This one had to **join** five tables, which means matching their rows to each other, every time the page opened.

## 2. Why would you store the same orders twice?

The order tables are shaped for **changing** data safely: one place for each fact, and rules such as "never refund more than was paid". The seller page wants another shape: one row per order with buyer, items, payment, parcel and refund together. Building that row for every visit is slow.

A second copy in the right shape solves it, and a second copy can disagree. Try cheaper repairs first.

A library does the same. The books stand on the shelves in one order, and a separate catalogue lists them by author. The catalogue makes searching fast, and it is wrong whenever nobody has updated it.

| Repair | Fits when | What you pay |
| --- | --- | --- |
| A better query or index (Chapter 13) | the answer needs few rows | slower writes |
| Reading from a follower (Chapter 14) | the query is fine, but there are too many of them | slightly old answers, same tables, same query time |
| A stored value, changed in the same transaction (Chapter 13) | one small number is missing | writers wait for one row |
| A separate table or store for reading | shape or load is really different, and the cheaper repairs cannot reach the measured goal | lag, an extra program and a rebuild plan |

## 3. A view that you can throw away

A **model** here means a chosen shape of the data together with the code that works on it.

The team took the last row without measuring the others, so nobody knows if it was needed. The order tables are now the **write model**: they accept changes and check the rules. The seller table is a **read model**: it only answers questions. A small program reads the order events and updates it.

![Ines sends a refund to the write model, which checks the rules. It publishes an event. A handler updates the read model. The seller page reads only from the read model.](../figures/18-06-models.svg "One direction only. The read model holds nothing that exists only there, so you can delete it and build it again.")

Using one model for changes and another for questions is **CQRS**, short for Command Query Responsibility Segregation. A command is a request to act, as in Lesson 01. CQRS does not demand two databases or a broker.

Three rules keep a read model harmless:

1. It is **late** when a separate program updates it, as here. Show or handle that. Tables in one database can also change in one transaction: no lag, but slower writes.
2. It **decides nothing**. The write model checks every refund.
3. It can be **rebuilt** from a source that still has everything, here the order tables.

Apply the rules to Ines. Her page may be a few seconds late (3 s in the trace below), and it says so or handles it. When she presses Refund a second time, the write model sees that order 88 is already refunded and refuses, whatever her page showed. If the seller table is damaged, the team rebuilds it from the order tables and loses nothing.

**Event sourcing** is a different decision. It changes what the write model stores. A normal table keeps the present state: "order 90, 15 of 40 euros refunded". An event-sourced one treats the events as the truth, keeps them for ever, and calculates the state from them:

A bank statement is the everyday picture. The bank does not only store your balance. It stores every deposit and withdrawal, and the balance follows from the list. If someone disputes the balance, the list explains it.

```text
order 90:  v1 created 40   v2 paid 40   v3 refunded 10   v4 refunded 5
state:     replay all four -> paid 40, refunded 15, still refundable 25
```

Here `v1` to `v4` are the versions of order 90. To **replay** them is to start from nothing and apply each in turn: 40 euros created and paid, then 10 and 5 refunded. So 15 is refunded and `40 − 15 = 25` can still be refunded. Nothing stores the number 25. It is worked out when needed.

You can have CQRS without event sourcing, which is what the seller page has. Event sourcing nearly always brings read models with it, because "all orders refunded today" is a painful question for a list of events.

The Kafka topic of Lesson 05 is not automatically such a record. It may delete old events. It also has no simple way to fetch the events of one order, or to refuse a new event because another one arrived first.

## 4. How late, and how long to rebuild?

This is a **theoretical trace**. The version is the one from Lesson 03.

| Time | Write model | Read model | Ines sees |
| --- | --- | --- | --- |
| 0 ms | refund saved, v5 | v4, paid | the reply "refund accepted, v5" |
| 200 ms | v5 | v4, paid | the reloaded page: "paid" |
| 3,000 ms | v5 | v5, refunded | "refunded", if she reloads again |

![Two time lines from 0 to 4 seconds. The write model has version 5 from the start. The read model shows version 4 until 3 seconds, then version 5. The page reload at 0.2 seconds falls into the old period.](../figures/18-06-late.svg "Theoretical example. The orange period is the lag. The reload happens inside it.")

She could not read her own write, a promise from Chapters 14 and 16. The reply already contains v5. If the browser session keeps that number across the reload, the page can show "refund accepted" until the read model has reached v5, or read this one order from the write model.

A change to the seller table's shape means a rebuild. **Theoretical estimate**, with synthetic numbers: 60 million order changes at 5,000 per second take 12,000 s, or 3 hours 20 minutes. Build the new table beside the old one, then switch.

An event-sourced write model has a second replay, on every command. Take a seller account with 20,000 events at 0.05 ms each: 1,000 ms before it can answer. The usual help is a **snapshot**, here a saved state at one version. Save one every 500 events, and at most 500 events are left: 25 ms, plus loading the snapshot.

**The two sums.** Without a snapshot, `20,000 × 0.05 ms = 1,000 ms`. With one, at most `500 × 0.05 ms = 25 ms` of events remain to apply. The events are still all kept. The snapshot is only a shortcut that can be thrown away and made again.

## 5. When to say no

- **Most pages need neither.** If the present state answers every question and an index makes it fast, stay with one model. Use these patterns for one part of a system.
- **"We need an audit trail, so we need event sourcing."** Often a history table, written in the same transaction, is enough. Event sourcing earns its cost when the business works with the steps themselves, as in a payment ledger.
- **Old events never leave.** In Lesson 04 you could drop the old reader code after a waiting time. Here the first event ever written must still be readable, so its version stays supported for ever.
- **People may ask you to delete their data.** That collides with a record that never changes. Keep names and addresses in a normal table and put only an identifier in the event. Or encrypt them with one key per person and destroy that key. Let a legal expert confirm the plan.
- **A replay must not act again.** Rebuild tables, not emails.
- **The event itself can go missing.** A crash between saving the refund and publishing it leaves the read model wrong, not late. Chapter 22 closes that gap.

## 6. Knowledge Check

1. The returns desk lists today's returns from one table of 30 million rows. It takes 4 s. Which repair do you try first, and what result would make you move to the next one?
2. At 1,000 ms a support agent on another computer opens order 88. Does keeping v5 in Ines's page help the agent? Name one thing the agent must not decide from this page.
3. A rebuild has 90 million changes to read at 4,000 per second, while 400 new ones arrive each second. How long until the new table has caught up? What do sellers see during that time?
4. A buyer asks to be deleted. Events contain the name and address. A teammate appends the event "customer deleted". What is still wrong?

## 7. Micro-exercise

Decide and defend for three parts of PulseShop, namely product descriptions, gift card balances and a yearly tax report for sellers: choose plain tables, a read model, event sourcing or both, and for each write the need that forces it, the cost you accept and the cheaper repair you rejected.

## 8. Feedback and correction

Send your three decisions and answers with `READY`. The instructor will delete one of your read models and ask how you get it back, look for a rule that is checked against a late copy, and ask for the number that would change your choice. Rework any decision whose only reason is that events are flexible.
