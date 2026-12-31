---
sidebar_label: "05 · Snapshots and lost updates"
mdx:
  format: md
---

# Lesson 05 — Snapshots and the lost update

> **Chapter 12** · **Phase 1** · **Estimated time**: 40 min

## 1. PulseShop incident

Ann has $50 of store credit. She spends $30 in one browser tab and $20 in another, at almost the same moment. Both purchases succeed, which is right. Afterwards her balance shows $30. It should be $0. PulseShop has given away $30.

Each purchase ran in its own transaction. Neither failed. The logs are clean.

The two tabs are **concurrent**: their work overlaps in time.

## 2. Why overlapping transactions need rules

Running one transaction at a time would prevent this and make everyone wait. Databases let transactions overlap, then promise that certain kinds of interference cannot happen. The **isolation level** is the setting that says which kinds.

To use that setting well you need to know what a transaction sees while others are working.

Two words from the logs explain the incident's silence. "Committed" means each transaction finished successfully. "No error" means the database was never asked to do anything it regards as wrong. It was told to write 30, and it did.

## 3. Versions and snapshots

PostgreSQL does not overwrite a row when you update it. It writes a new **row version** and keeps the old one for a while. This is called **multiversion concurrency control**, or MVCC.

```text
row "ann":   version 1  balance 50   (replaced by transaction 71)
             version 2  balance 20   (written by transaction 71)
```

Nothing is erased when transaction 71 writes. There are now two versions, and each reader is shown the one its rules allow. Old versions are cleared away later, once no transaction can still need them.

A **snapshot** is a rule for choosing versions: "show me what was committed at this moment, plus my own changes." If transaction 71 has not committed, everyone else still sees version 1. This is why, in PostgreSQL, plain reads do not wait for writes and writes do not wait for plain reads. Two writes to the same row do wait: the second one pauses until the first transaction ends.

A **lock** is the database's note that a row is taken for now. Others who want to change it must wait until the transaction that holds the lock ends.

The two most used levels differ in **when** the snapshot is taken.

A **statement** is one SQL command, such as a single `SELECT` or `UPDATE`. A transaction can contain many statements. That difference shapes the two levels below. They also differ in what happens when two transactions change the same row.

- **Read Committed**, the PostgreSQL default, takes a new snapshot for **every statement**. Two reads in one transaction can give different answers. An `UPDATE` that had to wait continues with the newest committed version of the row and checks its `WHERE` condition again on that version.
- **Repeatable Read** takes one snapshot at the first statement after `BEGIN` and keeps it for the **whole transaction**. If you try to update, delete or lock a row that another transaction changed and committed after your snapshot, PostgreSQL stops you with error `40001`. The number is a **SQLSTATE**, a standard error code that programs can compare. Two inserts with the same unique key are a different clash, with code `23505`.

## 4. The two tabs, step by step

Each purchase reads the balance, subtracts in application code, and writes the result. The level is Read Committed.

| Time | Tab A, spends $30 | Tab B, spends $20 | Committed balance |
| --- | --- | --- | --- |
| 1 | reads 50 | | 50 |
| 2 | | reads 50 | 50 |
| 3 | writes 20 | | 50 |
| 4 | | writes 30, **waits** for A | 50 |
| 5 | commits | | 20 |
| 6 | | continues, commits | 30 |

**Follow the arithmetic.** A computes `50 - 30 = 20`. B computes `50 - 20 = 30`. Both sums are correct for the number each tab read. Buying both things should leave `50 - 30 - 20 = 0`.

At time 6, B writes the number 30, which it computed from a balance that no longer exists. A's change is gone. This is a **lost update**. The wait at time 4 did not help, because B had already done its arithmetic.

**Where the fault lies.** The shape is read, decide in the program, write. Between the read and the write, the decision can become out of date. Whenever you see that shape on data that others change, ask which of the three ways out below applies.

![Tab A and Tab B both read a balance of 50. A writes 20 and commits. B then writes 30, which it computed from the old 50. The balance is 30 and should be 0.](../figures/12-05-lost-update.svg "B's sum was finished before A's write arrived. Writing the result pushes the old 50 back in.")

There are three common ways out:

1. **Send the calculation, not the result.** `UPDATE credit SET balance = balance - 20 WHERE owner = 'ann' AND balance >= 20`. After waiting, the database does the arithmetic on the newest version. The balance ends at 0. If the condition no longer holds, zero rows change, and your code must look at that count.
2. **Lock while reading.** `SELECT … FOR UPDATE` reads the row and makes other writers wait from that point. B would read 20 only after A had finished.
3. **Use a level that refuses.** At Repeatable Read, B gets error `40001` instead of overwriting A. Its transaction has failed, and it must run again from the start.

## 5. Trade-offs and misconceptions

"It is in a transaction, so it is safe" is the belief behind this incident. A transaction groups changes. The level decides what overlap can do.

"Repeatable Read means the same everywhere" is false. In tests published by Martin Kleppmann in 2014, MySQL's Repeatable Read allowed the lost update that PostgreSQL's level of the same name stopped. Read the page for your database and version, or test it.

Each way out has a cost. A single statement is simple but works only when the rule fits in that statement. Locks make others wait, and two transactions that lock the same rows in opposite order can block each other until the database cancels one, a **deadlock**. Refusal needs retry code and wastes the work already done.

**Which to pick.** If the change touches one row and can be written as one statement with its condition, do that: at Read Committed it is short and needs no retry loop. At a stricter level it can still fail with `40001`, and a rule across several rows needs more (Lesson 06). If you must read, think and then write, lock the rows you read, at Read Committed. At a stricter level, keep the retry code as well. If the rule spans many rows or is hard to see, use Serializable (Lesson 06) and retry the whole transaction. In every case, test with two real overlapping transactions, because one-at-a-time tests cannot show this bug.

## 6. Knowledge Check

1. Change the trace so that B reads at time 6, after A's commit, instead of time 2. Which balance does B write, and why does the same code now work?
2. Ann has $50 and the tabs spend $30 and $40. Both use the single statement from way out 1, each with its own amount. Describe what the second tab sees and what its code must do.
3. A Read Committed report first adds up all balances and then counts the accounts, in two statements. An account is added in between. What is wrong with the report, and which level fixes it?
4. A colleague opens a Repeatable Read transaction, reads Ann's balance of 50 and goes to lunch. Meanwhile Ann spends 20 and that purchase commits. What does the colleague see when they read the balance again in the same transaction, and what would they see at Read Committed?

## 7. Micro-exercise

Copy the trace table and replay it at Repeatable Read. Mark which snapshot each read uses. Mark the exact time B learns about the problem. Then write the shortest sentence you could show Ann while the application tries again.

## 8. Feedback and correction

Send your answers and the replayed table with READY; the instructor checks that you explain each value by naming the version a statement could see, and corrects any step that relies on the word transaction alone.
