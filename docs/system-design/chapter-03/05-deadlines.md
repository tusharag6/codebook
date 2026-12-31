---
sidebar_label: "05 · Deadlines"
mdx:
  format: md
---

# Lesson 05 — When the buyer stops waiting

> **Chapter 03** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

The browser gives checkout 300 ms. The app waits up to 300 ms for a database connection, then allows another 300 ms for a query. During a burst, customers leave while the database is still processing their requests. Every local timer seemed reasonable in isolation.

## 2. Why use one deadline?

### Two words

- A **timeout** is a limit on how long **one step** may wait. "Wait up to 300 ms for a connection."
- A **deadline** is a **moment** after which the caller no longer cares. "This must be done by 300 ms after the click."

A timeout is a stopwatch you restart for every step. A deadline is a train's departure time: whatever you did earlier, the train leaves then.

A **hop** is one leg of the path, such as browser to app, or app to database.

### What goes wrong

If each hop starts its own fresh 300 ms, the waits add up. The buyer's patience does not.

```text
browser stops caring at                   300 ms
app may wait for a connection       0  →  300 ms
then may wait for the query       300  →  600 ms
```

After 300 ms the browser has stopped waiting. A read that continues helps nobody. A purchase already under way may still have to finish safely, or be checked. Both still hold a database connection, so the next buyer waits longer.

![The browser waits 300 milliseconds. The app may wait 300 for a connection and then another 300 for the query, so the query can still run until 600, long after the browser has gone.](../figures/03-05-fresh-timers.svg "Each timer looks sensible alone. Added up, they let work run long after the buyer has left.")

### Three separate events

Time running out does not by itself stop anything.

| Event | Meaning |
| --- | --- |
| Timer fires | "I noticed the time is up." |
| **Cancellation** | "I ask the running work to stop." |
| **Cleanup** | Return or discard what was borrowed, once you know its state. |

## 3. Read a timeout by asking what it covers

The same word "timeout" covers very different things. Always ask: **from when to when, and what happens then?**

| Timer | What it can limit | What to check separately |
| --- | --- | --- |
| Connection setup | Making a new connection | Does it include DNS, TLS and time in the client's own queue? |
| Pool acquisition | Time until you receive a usable client | Is a timed-out waiter removed from the line, including while a new connection is being opened? |
| Query execution | Time a database operation may run | Does expiry stop the database's work, or only stop **your** waiting? |
| Socket inactivity | A silent gap with no data moving | A slow stream that keeps trickling resets it again and again |
| End-to-end deadline | Everything inside one defined boundary | Who passes it on, how cancellation reaches the things you call, and who cleans up |

In Node's core HTTP client, setting a socket timeout alone only emits a `timeout` event: the request stays alive until your code aborts it. Check what your client really does. And destroying a request on your side cannot undo a commit that already happened on the other side.

## 4. Spend the remaining time once

**Theoretical estimate.** Use one teaching clock. The app learns the remaining time in a way it trusts and applies its own maximum. It keeps 30 ms in reserve for making and delivering the reply. That reserve is a plan, not a guarantee.

| Time from click | Event | Remaining before the 300 ms deadline |
| --- | --- | --- |
| 0 ms | Click | 300 ms |
| 70 ms | App receives request | 230 ms |
| 90 ms | Validation finishes | 210 ms |
| 150 ms | Database client granted | 150 ms |

Each value is `300 − time from click`. At grant there are 150 ms left. Take away the 30 ms reserve:

```text
150 − 30 = 120 ms for database work and cleanup
```

If that work normally needs 180 ms, starting it deserves a second thought. A timeout during a write can leave you not knowing whether it happened (Lesson 01). For work that has not started, saying no early can be cheaper.

![One 300 millisecond budget. The network takes 0 to 70, validation 70 to 90, waiting for a client 90 to 150. Database work has at most 150 to 270. The last 30 milliseconds are reserved for the reply.](../figures/03-05-budget.svg "The narrow grey box is validation. The orange box is the 30 ms kept for the reply.")

### Which clock?

The ordinary **wall clock** shows the time of day, and can be corrected forwards or backwards. To measure how long something took, use a **monotonic clock**: it only moves forward, like a stopwatch.

Each machine's monotonic clock starts at its own point, so its numbers mean nothing elsewhere. Across hops, use a mechanism that passes on the time **remaining** and accounts for clock differences. Forwarding the original "300 ms" starts the budget over again.

## 5. Trade-offs and misconceptions

- **Short waits and long waits both cost.** A very short limit keeps the queue small and turns away work that could have finished. No limit at all lets a small slowdown grow into a long queue.
- **Someone who has left must leave the list.** If timed-out borrowers stay in the queue, the next free database client is given to somebody who is gone.
- **Giving up and being served can happen at the same moment.** The system has to pick one result. If the borrower has given up, somebody must still return the client that was just handed out.

For the simulator in this Chapter there is one fixed rule. A grant exactly at the deadline is on time. The timer covers only the wait for a connection. In real systems, small delays and each library's rules can decide such a tie differently.

## 6. Knowledge Check

1. If grant happens at 240 ms on this timeline, how much time remains for database work and cleanup? Show where each term comes from.
2. A request receives a byte every 40 ms with a 50 ms inactivity limit. Could it still exceed a 300 ms total budget? Explain.
3. The buyer leaves during an order write. Why might immediately lending that connection to another buyer be unsafe, and what evidence would you seek first?

## 7. Micro-exercise

Draw two timelines with a wait deadline at 25 ms (in the first a lease becomes available at exactly 25 ms, in the second at 26 ms), and annotate the borrower's observable outcome under the lab convention and who owns the resource afterward, assuming a single eligible waiter.

## 8. Feedback and correction

Submit both timelines and your answers with `READY`; the instructor checks the deadline arithmetic and whether abandoning a wait, cancelling work and returning a resource are kept separate, and you may open the Tasks at any time, though they count as completed only after the five Lessons are assessed.
