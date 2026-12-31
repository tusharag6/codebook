---
sidebar_label: "03 · Order has a scope"
mdx:
  format: md
---

# Lesson 03 — The order was cancelled before it was paid

> **Chapter 18** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

The label service ships order 7, which the buyer cancelled. Its log shows "cancelled" at 10:00:02 and "paid" at 10:00:05. The order service had published them in the opposite sequence. Nothing was lost and nothing was repeated. The label service ran three workers.

The times in the log are when the label service **finished** handling each event, not when the buyer acted.

## 2. Why does the sequence break?

The broker did hand the events over in the right sequence. Then two workers took one each. The first was slow and the second was fast:

![Worker 1 takes paid 7 at 0 and finishes at 5 seconds. Worker 2 takes cancelled 7 at the same time and finishes at 2.](../figures/18-03-overtake.svg "Both start together. The shorter bar ends first, so “cancelled” is recorded before “paid”.")

Handing over in order does not mean finishing in order. As soon as two events are handled at the same time, the faster one can win.

Imagine two clerks who each take the next letter from one tray. The tray is in perfect order, yet the clerk with the short letter finishes first.

Three other things break the sequence as well. A failed event that is retried later comes back behind newer ones. Events in two different topics have no agreed sequence between them. Two servers that publish at almost the same time have no shared clock to settle who was first.

## 3. How much order do you need?

Handling every event one at a time would keep everything in sequence. It would also limit the whole shop to one worker. Look at what really depends on what. "Paid" and "cancelled" for order 7 must stay in sequence. Orders 7 and 8 do not care about each other.

A useful test is to swap two events in your head. If "paid 8" is handled before "paid 7", both orders end in the right state. If "cancelled 7" is handled before "paid 7", order 7 ends in the wrong state. Only the second pair needs a sequence.

So state order with a **scope**: in sequence *per order*, not in sequence everywhere.

**Scope** means the group inside which a rule holds. "Per order" says: compare the events of one order with each other, and nothing else.

The usual way to get this is to split the stream into **partitions**. A partition is a lane whose events are handled one after the other. A **key**, here the order's number, decides the lane, so all events of one order share a lane. Different lanes run side by side.

A simple rule for choosing the lane is the remainder after dividing the order number by the number of lanes. With two lanes, 7 and 9 leave a remainder of 1 and go to lane 1, while 8 leaves 0 and goes to lane 0. The same number always gives the same lane. A text identifier such as `order-7` is first turned into a non-negative number by a hash function (Chapter 11).

![Two lanes. Lane 0 holds paid 8. Lane 1 holds paid 7, then cancelled 7, then paid 9 behind them.](../figures/18-03-lanes.svg "The right end is handled first. Inside a lane nobody overtakes. Order 9 has to wait behind order 7, and order 8 does not.")

You met the same idea with shards in Chapter 15, including its weakness. One very busy key fills one lane.

This is a guarantee with conditions. It holds if the publisher sent the events in the right sequence, if each lane has one worker at a time that finishes an event before starting the next, and if the number of lanes stays the same. Change the number of lanes and a key may move to another lane while old events are still waiting in the first.

## 4. A second line of defence

Suppose the subscriber cannot rely on its lane. Let the order service put a **version** on each event. It counts up by one with every change to that order:

```json
{ "orderId": "order-7", "version": 3, "status": "cancelled" }
```

The label service stores the last version it applied to each order. Here is a **theoretical trace** with events arriving out of sequence and one repeat.

| Arrives | Stored version before | Decision | Stored after |
| --- | --- | --- | --- |
| v1 created | none | apply | v1 |
| v3 cancelled | v1 | newer, apply | v3, cancelled |
| v2 paid | v3 | older, ignore | v3, cancelled |
| v3 cancelled | v3 | same, ignore | v3, cancelled |

The final state is right, in spite of the arrival sequence. The comparison and the update must be one atomic step, as in Chapter 17, or two workers can both read v1.

**Reading the trace.** The service asks one question of every event: is its version higher than the one I stored? It does not matter why a lower or equal one arrived. An **atomic** step is one that other workers cannot get into the middle of.

This works because each event carries the **full new status**. Now suppose the events were steps instead: "add 1 item", "remove 1 item". Ignoring v2 would lose a step for good. With steps you must notice the gap between v1 and v3, wait for v2, and have a plan if it never comes.

## 5. Trade-offs and misconceptions

- **"Sort by timestamp."** Clocks on two servers can differ by more than the time between two events. And when an event stamped 10:00:02 arrives, you still cannot know whether one stamped 10:00:01 is on its way. A version from the single owner of the order avoids both problems.
- **"One topic for each event type keeps things tidy."** It also removes any order between "paid" and "cancelled". Events that must stay in sequence belong in the same topic with the same key.
- **A stuck event blocks its lane.** If paid(7) keeps failing, order 9 waits behind it. Moving paid(7) aside frees the lane but lets cancelled(7) overtake it. You must choose, and the choice depends on whether later events make sense without the earlier one. Block the lane when the later events make no sense alone, such as money movements on one account. Move the event aside when each later event carries the full state, so that applying a newer one makes the stuck one unnecessary.
- **More lanes cost something.** Every lane needs a worker's attention. More workers than lanes leaves some idle.
- Often the best fix is to need less order. An event with the full current state and a version makes most sequence problems harmless.

## 6. Knowledge Check

1. Three workers handle six events, all for different orders, and each event takes 1 s. How long does it take with one lane, and with six lanes that each receive one of the events, shared by the three workers? What changes if all six events belong to one order?
2. In the version table, replace full statuses with steps. v1 adds 2 points, v2 adds 3 and v3 removes 1. They arrive as v1, v3, v2. What total does the "ignore older" rule give, and what is the right total?
3. The team raises the number of lanes from 4 to 8 during a busy hour. Describe how one order's events could be handled out of sequence at that moment.

## 7. Micro-exercise

Write six events for two orders, with keys and versions, and place them in two lanes. Now the second event of the first order fails once and is retried after a pause. Write the finishing sequence for "block the lane". Then write it for "move it aside".

## 8. Feedback and correction

Send your lanes, sequences and answers with `READY`. The instructor will ask for the scope of every "in order" you wrote, check that handing over and finishing are kept apart, and test your version rule with a repeat. Rework any claim that says only "events are ordered".
