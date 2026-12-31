---
sidebar_label: "05 · One legal order"
mdx:
  format: md
---

# Lesson 05 — Can the calls fit one legal order?

> **Chapter 14** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

Start with a pickup that went well. PulseShop’s code is 51. A dispatcher replaces it with 52, then a driver asks for the code. The dispatcher gets confirmation before the driver starts. The driver receives 52.

```text
 0 ms   Dispatcher starts replacing 51 with 52.
 3 ms   Dispatcher receives success.
 5 ms   Driver starts a read.
 7 ms   Driver receives 52.
```

This synthetic two-call history makes sense. You can put the write first and the read second. Now change only the final answer to 51. No other edit occurred. The same two calls can no longer explain the reply. How can you apply that test when the calls overlap?

The test you will learn is a game with one rule: put each call somewhere between its start and end, then read the sequence from top to bottom and see whether every answer is what a single slip of paper would have shown.

## 2. Why record both start and finish?

A **history** records which operations were called, when each began and ended, and what each returned. Imagine a single desk with one slip of paper. Replacing the code changes the slip in one step. Reading it gives the code currently on the slip. A **legal order** is a sequence of those steps that explains the recorded answers.

A **call** is one request together with its reply. Two calls **overlap** when the second starts before the first has finished.

The actual service uses several machines. We are testing whether a caller could explain the answers using that single slip. Start and finish times constrain where each step can go. If the dispatcher finished before the driver started, you cannot move the driver’s read ahead of the write just to rescue the old answer.

## 3. Place one point inside each call

**Linearizability** means each operation appears to take effect at one instant between its start and finish, with all the results fitting one legal order. People often mean this when they say strong consistency. Ask which guarantee they mean.

Put simply: the service may take some time, but each call must behave as if it happened all at once, somewhere between asking and getting the answer, and in an order that agrees with what callers saw.

Suppose instead that the dispatcher starts at 0 ms and finishes at 10 ms. A driver starts a read at 3 ms and gets 51 at 6 ms. The calls overlap. Imagine reading the slip at 4 ms and replacing the code at 8 ms. Both points fall inside their calls and the answer fits.

![A write runs from 0 to 10 milliseconds and a read from 3 to 6. The read's point is at 4 and the write's point at 8, so the read comes first and 51 is correct.](../figures/14-05-points.svg "Each call may choose one instant inside its box. With the read at 4 ms and the write at 8 ms, answer 51 is legal.")

If the driver had received 52, a replacement at 2 ms and a read at 4 ms would also work. The two answers are possible in different histories. You must choose one order for the whole history you actually have. You cannot change the imagined time of the same write for each reader.

These examples use a common observer’s timeline. When machines disagree about the time, look for reliable ordering evidence, such as one phone receiving a response before it sends its next request.

## 4. Find a history that cannot work

**Theoretical estimate.** Return to the original driver’s complaint. The synthetic trace uses three assigned copies and two replies for each operation. All copies start at version 51. The only write is **pending**, meaning it has started and has yet to finish, during both reads. Readers take the highest version reported and never change a copy.

```text
 0 ms   Write 52 begins.
 2 ms   A stores 52. Messages to B and C are delayed.
 4 ms   First read starts.
 6 ms   A reports 52 and B reports 51. Read returns 52.
 8 ms   Second read starts.
 9 ms   B and C both report 51. Read returns 51.
12 ms   B stores 52. The write now succeeds.
```

**Following the two reads.** The first read hears from A and B and takes the higher version, 52. The second hears from B and C, neither of which has 52 yet, and returns 51. Each read followed its rule correctly.

For the first answer to make sense, the slip must already show 52 when the first read takes effect. The second read starts after the first finishes. Nothing changes the slip back to 51. There is no place to put that second read.

![A write is pending from 0 to 12 milliseconds. A first read from 4 to 6 returns 52. A second read from 8 to 9 returns 51.](../figures/14-05-reversal.svg "Blue proves that the code was already 52 by 6 ms. Orange starts later and says 51. No choice of instants explains both.")

Both reads share B. Yet neither read had a completed write set for version 52 to rely on. Counting overlapping replies and choosing the highest version did not rule out this reversal.

## 5. Trade-offs and misconceptions

Our hypothetical service exposed a pending version. A different protocol could restrict which versions readers can use. **Read repair** uses evidence collected during a read to update lagging copies. Suppose the first read had waited until B also stored 52 before returning. The second read of B and C would then have found 52 on B, assuming no further changes or failures. That wait costs time. Preventing this one reversal leaves other histories to check.

Ask how the service orders competing writes, identifies completed versions and handles a lost acknowledgement. A leader’s ordered log can help. A clock that runs fast can make an old edit appear newer under a timestamp comparison.

Chapter 16 covers **strict serializability**, which requires a legal order respecting real time for entire transactions, such as changing the driver and the code together.

**Why care?** Without this guarantee a user can see a change, reload and see it vanish. That is confusing for a pickup code and dangerous for a lock or a balance. Ask for it where a decision follows from the value, and accept weaker promises where an old value only looks slightly odd.

## 6. Knowledge Check

1. In the opening two-call history, move the start of the read to 1 ms. Which final answers could fit now? Give a point for each call.
2. In the three-call trace, if the second read began at 5 ms and returned at 9 ms, could both replies now fit a legal order? Draw that order or explain the conflict.
3. If all writes complete before any reads, what additional assumptions would you still need about version choice?

## 7. Micro-exercise

Start with code 60. A write of 61 runs from 2 to 12 ms. One read runs from 3 to 5 ms and another from 7 to 9 ms. Give two different pairs of answers, one legal and one impossible. Mark the points for the legal pair and circle the contradiction in the other.

## 8. Feedback and correction

Submit the timelines and answers with `READY`. The instructor checks the placement of each operation and whether one order explains every response. If your explanation moves the same write twice, redraw it with just one point.
