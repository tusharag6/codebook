---
sidebar_label: "04 · Bounded pools"
mdx:
  format: md
---

# Lesson 04 — How many database connections can checkout borrow?

> **Chapter 03** · **Phase 1** · **Estimated time**: 40 min

## 1. PulseShop incident

At the start of a sale, orders wait 300 ms for a database connection. Once they get one, their queries finish in 8 ms. A teammate suggests raising the pool limit to 100 on every process. You have to check what that number would mean for the database.

## 2. Why use a pool?

### The library analogy

Opening a database connection takes time (it connects and logs in), and the database can only hold so many. So the app does not open one per order. It keeps a few and **lends** them.

It works like a library with three copies of a popular book. You borrow one, use it and give it back. If all three are out, you wait.

- A **pool** is the thing that keeps and lends the reusable connections.
- A borrowed connection is called a **client**. In this Lesson a client is one database connection, not a shopper or a browser.
- A **lease** is the time one borrower has a client, from being given it (**grant**) until giving it back (**return**).

The cap on how many can be out at once controls how much work the app can put on the database at one time.

### Why the cap alone is not enough

The cap protects the database. But the people waiting are still somewhere: each waiting request takes memory in the app and may hold a socket open. With enough waiters, the app runs out of room even while the database sees a steady number of clients.

So the line itself also needs a rule.

## 3. Who owns a client now?

A client is always in one of these states.

1. **Idle.** Connected and free to borrow. Some real pools start empty and open clients as they are needed, up to the maximum.
2. **Leased.** One borrower owns it. A transaction with several statements must stay on **one** connection, because the database ties the transaction to that connection. Sending each statement to whichever client is free would split it apart.
3. **Returned or discarded.** A healthy client goes back to idle. If an error left a transaction open or failed, clean it up first. Throw away a broken connection, or one you cannot safely restore.

Every way out of your code, including the error paths, must end with someone returning the client.

When none is free, a new borrower may wait. **FIFO** means first in, first out: the one waiting longest is served first, among those still eligible.

### What a real library does

**PostgreSQL** is a popular database server that stores data in tables. **node-postgres** is the Node.js library that talks to it.

- If a client is idle, it lends it. If all are borrowed and the pool is below its maximum, it opens another. At the maximum with every client borrowed, new borrowers wait in a FIFO queue.
- `waitingCount` tells you how many are waiting.
- By default they wait **forever**, because the setting `connectionTimeoutMillis` is 0.

PulseShop wants two more rules: a **waiting-room limit** (how many may wait) and a time limit on each wait. We choose both for the lab. The library will not choose them for you.

## 4. A trace and a sizing estimate

### Follow the leases

**Theoretical example.** Two clients are ready. At most one more borrower may wait. Assume nobody's wait expires here.

| Time | Event | In use just after event | Waiting |
| --- | --- | --- | --- |
| 0 ms | A borrows for 20 ms | A | — |
| 1 ms | B borrows for 5 ms | A, B | — |
| 2 ms | C asks for 8 ms of use | A, B | C |
| 3 ms | D asks. Waiting room full. | A, B | C |
| 6 ms | B returns. C takes the lease. | A, C | — |
| 14 ms | C returns. | A | — |
| 20 ms | A returns. | — | — |

Check the times:

- B got its client at 1 and holds it 5 ms: returns at `1 + 5 = 6`.
- C arrived at 2 and was served at 6: it **waited** `6 − 2 = 4 ms`.
- C then **held** the client for 8 ms: returns at `6 + 8 = 14`.
- D never had a lease.

Notice that A borrowed first and returned last. FIFO decides who gets in from the waiting room, never who finishes first.

The table has a row only when something changes. To write one, ask after each row which event can happen next: a return, an arrival or, when waits are limited, an expired wait. Between rows nothing changes, whether the gap is one millisecond or one hour.

![Two database clients over 20 milliseconds. A holds client 1 for the whole time. B holds client 2 from 1 to 6, then C from 6 to 14. C waits in the waiting room from 2 to 6. D arrives at 3, finds the waiting room full and is refused.](../figures/03-04-leases.svg "Read it row by row. D arrives at 3 ms while both clients and the only waiting place are taken.")

### How many are busy on average?

**Theoretical estimate.** In a steady minute there are 3,600 completed leases, each held 50 ms on average.

```text
total busy time   = 3,600 leases × 0.050 s = 180 client-seconds
spread over       = 60 seconds
busy on average   = 180 / 60 = 3 clients
```

The same thing as a rule: **average number busy = leases completed per second × average seconds each is held**. Here `60 × 0.050 = 3`. This is called **Little's law**. It needs a steady flow over a representative period. In a short window, leases that started before it or end after it distort the count. Count leases, not orders, because one checkout may borrow several times.

### The database's own budget

This is a separate limit. Suppose PostgreSQL accepts 100 connections. Keep 20 for its reserved slots, operations work and other users. That leaves 80. If a deployment can briefly run eight app processes, each with its own pool, a limit of 10 each can use all 80:

```text
8 processes × 10 = 80
```

That is a ceiling, not a promise of speed. It says nothing about how many queries the database can run efficiently.

![A bar of 100 PostgreSQL connections. 20 are reserved for operations and other users. Eight app processes with ten connections each fill the remaining 80.](../figures/03-04-budget.svg "100 connections, shared out. Each blue block is one process with a pool of 10, and nothing is left over.")

## 5. Trade-offs and misconceptions

- **“The average is 3, so 3 is enough.”** An average of three can hide a burst of 30. Measure waiting time, the number waiting and the number refused together. Measuring only the successful requests can make a worse policy look faster.
- **“Busy means the database is slow.”** A **leak** is a lease that is never returned. Clients staying busy after traffic stops can also mean genuinely slow work. Compare how old each lease is with the queries actually running, and check the error paths.
- **“A bigger pool is faster.”** More clients can increase **contention**: several operations competing for the same CPU, disk or locked rows. Compare work completed per second and hold times under the same load. A quiet line in front of the app can hide a growing line inside the database.

## 6. Knowledge Check

1. A handler holds a client for 100 ms but runs database queries for only 8 ms. Which duration belongs in the average-busy (occupancy) estimate, and what could explain the gap?
2. Twelve processes share a budget of 84 database connections. Each has two equally sized pools to this same database. What is the largest equal whole-number limit per pool, and what would this leave unused?
3. Pool waits rise while completed lease rate stays flat. Give two competing explanations and one observation that could separate them.

## 7. Micro-exercise

Replay the table with B holding its lease for 22 ms instead of 5 ms, drawing a line for each client, and mark C's grant and return, the longest wait and the first point when the pool is completely idle, leaving the other rules unchanged.

## 8. Feedback and correction

Send your trace, units and answers with `READY`; the instructor will check lease ownership, the scope of each limit and the difference between an average and a ceiling, so rework any timeline that assigns two borrowers to the same client at once.
