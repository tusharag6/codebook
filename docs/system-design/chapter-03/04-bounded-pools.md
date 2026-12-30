---
mdx:
  format: md
---

# Lesson 04 — How many database connections can checkout borrow?

> **Chapter 03** · **Phase 1** · **Estimated time**: 20 min

## 1. PulseShop incident

At the start of a sale, orders wait 300 ms for a database connection. Once they get one, their queries finish in 8 ms. A teammate suggests raising the pool limit to 100 on every process. You have to check what that number would mean for the database.

## 2. Why use a pool?

A **pool** manages reusable resources. Database libraries call a borrowed connection a **client**. In this Lesson a client is one database connection. It is not a shopper or a browser. A **lease** is the interval of exclusive use, from grant until return. A limit on leases controls how much work the app can put on the database at once. Reuse also avoids opening and authenticating a new connection for every operation.

A limit on leases alone leaves a second problem. Each request waiting for a lease holds memory and may keep another socket open. Enough waiting requests can exhaust the application even while the database sees a constant number of clients.

## 3. Who owns a client now?

1. **Idle.** A connected client is available. Some real pools start empty and open clients as needed up to their maximum.
2. **Leased.** One borrower owns the client. A multi-step transaction must stay on a single database session. Sending each statement to whichever client happens to be free risks splitting it across sessions.
3. **Returned or discarded.** A usable client becomes available again. If an error leaves a transaction open or aborted, clean it up before reuse. Discard a broken connection or one whose state cannot safely be restored. Every exit path needs an owner for that cleanup.

At capacity, a new borrower may wait. **FIFO** means first in, first out among those still eligible.

**PostgreSQL** is a relational database server, a program that stores data in tables. **node-postgres** is the Node.js library that connects to it. When all its clients are in use, node-postgres puts new borrowers in a FIFO queue. Its `waitingCount` tells you how many are waiting. By default they wait with no time limit, because `connectionTimeoutMillis` is 0.

PulseShop wants two more rules, a **waiting-room limit** on how many may wait and a time limit on each wait. We choose both for the lab. The library will not choose them for you.

## 4. A trace and a sizing estimate

**Theoretical example.** Two clients are ready. At most one additional borrower may wait. Assume nobody's wait expires in this example.

| Time | Event | In use just after event | Waiting |
| --- | --- | --- | --- |
| 0 ms | A borrows for 20 ms | A | — |
| 1 ms | B borrows for 5 ms | A, B | — |
| 2 ms | C asks for 8 ms of use | A, B | C |
| 3 ms | D asks. Waiting room full. | A, B | C |
| 6 ms | B returns. C takes the lease. | A, C | — |
| 14 ms | C returns. | A | — |
| 20 ms | A returns. | — | — |

C waited 4 ms and held a client for 8 ms. D never had a lease. The oldest active borrower did not release first. FIFO governs admission from the waiting room, never completion order. The table has a row only when something changes. To write such a table, ask after each row which event can happen next: a return, an arrival or, when waits are limited, an expired wait. Between rows the state is constant, whether the gap is one millisecond or one hour.

![Two database clients over 20 milliseconds. A holds client 1 for the whole time. B holds client 2 from 1 to 6, then C from 6 to 14. C waits in the waiting room from 2 to 6. D arrives at 3, finds the waiting room full and is refused.](../figures/03-04-leases.svg "Read it row by row. D arrives at 3 ms while both clients and the only waiting place are taken.")

**Theoretical estimate.** Imagine a stable minute with 3,600 completed leases and a mean hold time of 50 ms. That is 180 client-seconds of work spread over 60 seconds, or **3 clients busy on average**. This is the occupancy form of Little's law. With a stable flow over a representative period, mean busy clients equal the rate of completed leases times mean seconds held. Account for leases crossing the observation boundaries in short windows. Count leases, since one checkout may borrow several times.

A separate constraint is the server budget. Suppose PostgreSQL accepts 100 connections. Allow 20 in total for reserved slots, operations and other users. If a deployment can briefly run eight app processes, each with one direct pool, equal limits of 10 would consume all 80 available slots if filled. That is a ceiling under these assumptions. It says nothing about how many queries the database can execute efficiently.

![A bar of 100 PostgreSQL connections. 20 are reserved for operations and other users. Eight app processes with ten connections each fill the remaining 80.](../figures/03-04-budget.svg "100 connections, shared out. Each blue block is one process with a pool of 10, and nothing is left over.")

## 5. Trade-offs and misconceptions

- An average of three busy clients can hide a burst of 30. Measure waiting time, the number waiting and rejected requests together. Measuring only successes can make a worse policy look faster.
- A **leak** means a lease never returns. Busy slots staying occupied after traffic stops can also indicate genuinely slow work. Compare lease ages with running database operations and check error paths before deciding.
- A larger limit may increase contention, meaning several operations compete for the same CPU, disk or locked records. Compare completed work per second and hold times under the same offered load. A quiet queue in front of the app can conceal a growing queue inside the database.

## 6. Knowledge Check

1. A handler holds a client for 100 ms but runs database queries for only 8 ms. Which duration belongs in the occupancy estimate, and what could explain the gap?
2. Twelve processes share a budget of 84 database connections. Each has two equally sized pools to this same database. What is the largest equal whole-number limit per pool, and what would this leave unused?
3. Pool waits rise while completed lease rate stays flat. Give two competing explanations and one observation that could separate them.

## 7. Micro-exercise

Replay the table with B holding its lease for 22 ms instead of 5 ms. Draw a line for each client. Mark C's grant and return, the longest wait, and the first point when the pool is completely idle. Leave the other rules unchanged.

## 8. Feedback and correction

Send your trace, units and answers with `READY`. The instructor will check lease ownership, the scope of each limit and the difference between an average and a ceiling. Rework any timeline that assigns two borrowers to the same client at once.
