---
mdx:
  format: md
---

# Lesson 05 — When the buyer stops waiting

> **Chapter 03** · **Phase 1** · **Estimated time**: 15 min

## 1. PulseShop incident

The browser gives checkout 300 ms. The app waits up to 300 ms for a database connection, then allows another 300 ms for a query. During a burst, customers leave while the database is still processing their requests. Every local timer seemed reasonable in isolation.

## 2. Why use one deadline?

A **timeout** limits how long a particular operation may wait. A **deadline** is the instant after which the caller has no time left for the requested outcome. A **hop** is one leg of the path, such as browser to app or app to database. Fresh timeouts at each hop can add up to more than the caller's entire budget. Extra work on abandoned requests can lengthen the queue for the next buyer.

![The browser waits 300 milliseconds. The app may wait 300 for a connection and then another 300 for the query, so the query can still run until 600, long after the browser has gone.](../figures/03-05-fresh-timers.svg "Each timer looks sensible alone. Added up, they let work run long after the buyer has left.")

A deadline also needs a response policy. A timer firing is an observation. **Cancellation** asks running work to stop. **Cleanup** returns or discards resources once their state is known. These can be three separate events.

## 3. Read a timeout by asking what it covers

| Timer | What it can limit | What to check separately |
| --- | --- | --- |
| Connection setup | Establishing a new connection | Whether the client includes DNS, TLS and time spent in its own queue |
| Pool acquisition | Time until the borrower receives a usable client | Whether a timed-out waiter is removed, including when opening a new connection |
| Query execution | Time a database operation may run | Whether expiry stops the database operation or only stops waiting locally |
| Socket inactivity | A gap without relevant socket activity | A slow stream can keep making tiny amounts of progress past the overall deadline |
| End-to-end deadline | All work inside one defined boundary | Who propagates it, how cancellation reaches dependencies and who owns cleanup |

In Node's core HTTP client, registering a socket timeout alone can emit a `timeout` event while the request remains alive. Check the client's abort behaviour explicitly. Destroying a request locally cannot reverse a commit that already happened elsewhere.

## 4. Spend the remaining time once

**Theoretical estimate.** Use one teaching clock. The app learns the remaining budget through a trusted mechanism and applies its own maximum. Reserve 30 ms for producing and delivering the reply. This is a planning allowance, never a guarantee of delivery.

| Time from click | Event | Remaining before the 300 ms deadline |
| --- | --- | --- |
| 0 ms | Click | 300 ms |
| 70 ms | App receives request | 230 ms |
| 90 ms | Validation finishes | 210 ms |
| 150 ms | Database client granted | 150 ms |

At grant, at most **120 ms** remain for database work and cleanup if the reserve is to survive. If that work normally needs 180 ms, starting it anyway deserves scrutiny. A timeout during a write could leave its outcome uncertain. For work that has yet to start, declining early can be cheaper.

![One 300 millisecond budget. The network takes 0 to 70, validation 70 to 90, waiting for a client 90 to 150. Database work has at most 150 to 270. The last 30 milliseconds are reserved for the reply.](../figures/03-05-budget.svg "The narrow grey box is validation. The orange box is the 30 ms kept for the reply.")

Within a process, a **monotonic clock** measures elapsed time without changes to the wall clock moving it backwards. Its origin may differ on another machine. Across hops, use a supported deadline mechanism that accounts for elapsed time and possible clock differences. Simply forwarding the original duration renews the budget.

## 5. Trade-offs and misconceptions

- **Short waits and long waits both cost.** A very short limit keeps the queue small and turns away work that could have finished. No limit at all lets a small slowdown grow into a long queue.
- **Someone who has left must leave the list.** If timed-out borrowers stay in the queue, the next free database client is given to somebody who is gone.
- **Giving up and being served can happen at the same moment.** The system has to pick one result. If the borrower has given up, somebody must still return the client that was just handed out.

For the simulator in this Chapter, there is one fixed rule. A grant exactly at the deadline is on time. The timer covers only the wait for a connection. In real systems, small delays and the rules of each library can decide such a tie differently.

## 6. Knowledge Check

1. If grant happens at 240 ms on this timeline, how much time remains for database work and cleanup? Show where each term comes from.
2. A request receives a byte every 40 ms with a 50 ms inactivity limit. Could it still exceed a 300 ms total budget? Explain.
3. The buyer leaves during an order write. Why might immediately lending that connection to another buyer be unsafe, and what evidence would you seek first?

## 7. Micro-exercise

Draw two timelines with a wait deadline at 25 ms. In the first, a lease becomes available at exactly 25 ms. In the second, it arrives at 26 ms. Annotate the borrower's observable outcome under the lab convention and who owns the resource afterward. Assume a single eligible waiter.

## 8. Feedback and correction

Submit both timelines and your answers with `READY`. The instructor checks the deadline arithmetic and whether abandoning a wait, cancelling work and returning a resource are kept separate. You may open the Tasks at any time. They count as completed only after the five Lessons are assessed.
