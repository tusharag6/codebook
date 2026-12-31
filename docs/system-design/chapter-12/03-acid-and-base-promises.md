---
sidebar_label: "03 · ACID and base promises"
mdx:
  format: md
---

# Lesson 03 — What ACID and BASE promise

> **Chapter 12** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

A payment service stops in the middle of a gift card purchase. The buyer's balance went down by $40. The new gift card does not exist. Support asks engineering, "Isn't the database supposed to be ACID?" It is. The application sent the two changes separately, so the database kept its promise about each one alone.

A promise helps only when you know exactly what it covers.

A gift card purchase is two changes: lower one number, and add one new record. Each is small. The trouble is the moment between them.

## 2. Why name the promises

Between two related changes, a process can stop, a disk can fail or another request can read half-finished work. Handling every case in application code is hard to get right. A database **transaction** moves part of that work into the database. You mark a beginning and an end:

```text
BEGIN
  take $40 from Ann's balance
  create gift card g5 worth $40
COMMIT
```

**COMMIT** asks the database to make the whole group permanent. **ROLLBACK** asks it to forget the whole group. ACID is a list of four promises about such groups.

Until COMMIT, the changes are **provisional**. In PostgreSQL, other transactions do not see them. If the program loses its connection first, the database rolls them back on its own.

## 3. Four promises and their edges

**Atomicity**: all changes in the group happen, or none do. If the process stops before COMMIT, the $40 comes back. *Edge:* it covers this database only. An email sent in the middle stays sent.

**Consistency**: a committed transaction leaves every rule declared in the database true. If you declared "a balance is never negative", a transaction that breaks it is refused. *Edge:* rules that you never declared are your job. The database does not know that a gift card should match a payment.

**Isolation**: transactions that overlap in time are kept apart to some degree. *Edge:* the degree is a setting called the **isolation level**. Many databases do not start at the strictest one. PostgreSQL starts at Read Committed and MySQL starts at Repeatable Read, and each allows some interference. Lessons 05 and 06 show what gets through.

**Durability**: after the database reports a commit, the changes survive a crash. PostgreSQL does this by writing a log of changes to disk before it answers. *Edge:* it depends on settings and on the disk keeping its word. It does not protect you from a deleted disk or a mistaken `DELETE`. That needs backups that somebody has restored at least once.

A **log** here is a file that the database only adds to at the end. After a crash it reads the log to restore confirmed changes. Chapter 13, Lesson 06 shows how.

**BASE** stands for Basically Available, Soft state, Eventual consistency. It describes systems that answer from whichever copy they can reach and let the copies agree later. **Eventual consistency** means that if writes stop, all copies end up equal. It says nothing about how long that takes or what a reader sees meanwhile.

Word by word: **basically available** means the system tries to give an answer even when parts of it are failing. **Soft state** means that a copy may change later without a new request from you, because updates are still arriving. A **copy** (also called a replica) is a second stored version of the same data on another machine or in another system.

ACID describes promises about a transaction. BASE describes a tendency in design. They are not two ends of one scale, and BASE is not a precise guarantee you can test. One system can commit locally with ACID transactions and feed copies that lag behind.

**An example of each on one shop.** Taking payment uses an ACID transaction: the balance and the gift card change together. The "number of people viewing this item" leans towards BASE: each server may show a slightly different figure for a few seconds, and nobody is harmed. The choice is made per operation, by asking what a wrong or old answer would cost.

One more trap: the C in ACID is about declared rules. "Consistency" between copies of data is a different subject, and you will meet it in Module 4.

## 4. One purchase, four moments to fail

Balance starts at $100. The purchase costs $40. Assume one database, default PostgreSQL durability settings and an honest disk.

| The process or server stops | Balance after restart | Gift card g5 | Why |
| --- | --- | --- | --- |
| After the balance change, before COMMIT | $100 | absent | Atomicity |
| While COMMIT is running | $100 and absent, or $60 and present | both match | Atomicity, but the caller does not know which |
| After COMMIT was reported | $60 | present | Durability |
| After COMMIT, before the email is sent | $60 | present | The email was never part of the promise |

Read each row as "stop here, restart, look at the data". The two changes always appear together or not at all. No row shows a balance of $60 without a card.

Row 2 is the uncomfortable one. The data is fine. The caller has lost the answer. Chapter 08 gave you the tool for that: an idempotency key, so asking again is safe.

Why can the caller not tell? The commit and the reply are two separate events. If the connection drops between them, the program sees an error whether or not the commit happened. Assuming "error means it did not happen" leads to charging twice on a retry.

![A transaction runs from BEGIN to COMMIT and contains the balance change and the new gift card. The email is sent later and outside. A crash before COMMIT gives 100 dollars and no card. A crash after it gives 60 dollars and the card.](../figures/12-03-boundary.svg "Theoretical example. Left of the blue strip a crash undoes both changes. Right of it both stay. The email is on its own.")

Some databases let you answer before the log reaches the disk. That is faster and can lose the last moments of confirmed work.

## 5. Trade-offs and misconceptions

"We use an ACID database, so we are safe" skips three questions. Are the related changes in one transaction? Are the important rules declared? Which isolation level is running?

"BASE means the data may be wrong forever" is too harsh, and "eventual means a few milliseconds" is too kind. Ask for the measured lag and for what the screen does during it.

"Wrap everything in one big transaction" has a cost. A transaction holds a database connection, and often locks, until it ends. In Chapter 03 you saw what long leases do to a pool. Never wait for a payment provider or a person inside a transaction.

**Before you say a system is safe, ask four questions.** Which changes are in one transaction? Which rules does the database itself check? Which isolation level runs? What happens to work outside the database, such as an email or a call to a payment company, if the process stops halfway?

## 6. Knowledge Check

1. In the incident, what must the payment service change so that a stop between the two steps leaves nothing half done? Which letter does that rely on?
2. A gift card is created with a value of $4,000 instead of $40. The transaction commits. Which promise, if any, was broken, and who could have prevented it?
3. The search page shows an item as available for 5 seconds after it sold out. Checkout refuses the order correctly. Which part of this system leans towards BASE, and which part needs ACID?

## 7. Micro-exercise

List the steps your bank app performs for a transfer to a friend, including any notification. Draw a box around the steps that must share one transaction. Next to each step outside the box, write what the user sees if the system stops just before it.

## 8. Feedback and correction

Send your answers and the boxed list with READY; the instructor checks that every claim names a promise and its edge, and that nothing outside the database was placed inside the box.
