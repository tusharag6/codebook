---
sidebar_label: "05 · Resharding"
mdx:
  format: md
---

# Lesson 05 — What happens while a seller moves?

> **Chapter 15** · **Phase 1** · **Estimated time**: 25 min

## 1. PulseShop incident

At 09:00 PulseShop begins moving a large seller’s records from shard A to shard B. At 09:02 a support report counts some returns twice. At 09:03 the seller adds another return through an old application connection. A dashboard says the copy finished successfully.

You need to decide whether the report can be trusted and where the next write belongs. A successful file copy answers neither question.

A **dashboard** is a screen of measurements about the system. "Copy finished" measures the job, not whether the data on the two machines now matches.

## 2. Why move a seller while the store is open?

A has reached its storage limit. B has room. The seller keeps receiving orders and accepting returns, so the team cannot assume that the records will stay still during the copy. If copying takes an hour, stopping the store for the whole move costs an hour of sales.

Moving a seller means moving all of that seller's rows, and then telling every caller to use B.

Imagine copying one return at 09:01, then receiving a correction to it at 09:02 on A. A copy job can finish every row on its list and still leave B with the wrong amount. You need to account for every change that could affect the new owner, including changes that remove data. You also need a rule for where a caller should go while two copies exist.

## 3. Moving data changes the question of ownership

**Rebalancing** moves work or data between owners. **Resharding** changes the division itself, for example by splitting one range into two. During a move the same row can exist twice. So two questions need an answer at every moment: which copy counts for a reader, and which copy may a writer change?

**Ownership** says which machine's copy is the real one right now. Having a copy of a row does not make a machine its owner.

A move has three parts, and each can go wrong in its own way.

1. **Copy a snapshot.** A **snapshot** is a view of the data at one point in time. It contains nothing that happened later.
2. **Catch up.** Send over every later change, including deletions. Equal row counts do not prove success. One deleted row and one new row cancel out. Compare identities and values at the same point of the history.
3. **Cut over.** The **cutover** is the moment when responsibility changes. Some callers still hold the old address. If the cutover is at 5 ms, a write that reaches the old owner at 6 ms must be refused or passed on. Decide who enforces that. Also decide what a caller should do when the write worked but the reply was lost.

A **rollback** means going back after a failed move. It gets harder with every write that the new owner accepts, because the old one does not have it. If you only restore yesterday’s addresses, today’s sales disappear from view.

How much has to move? That depends on the placement rule. You measured this in Chapter 11. Splitting one range moves part of that range. With a directory, only the entries you change have to move.

## 4. Count a moving record

**Theoretical estimate.** Use a synthetic teaching clock and distinct return identifiers. The report reads A, then B. No new business events occur during its first run.

```text
 0 ms   A owns returns 31 and 32. B owns 90.
 3 ms   Report reads 31 and 32 from A.
 5 ms   Ownership of 32 moves to B.
 8 ms   Report reads 32 and 90 from B.
10 ms   Report combines the answers.
```

**Counting the rows.** At 3 ms the report gets 31 and 32. Return 32 then moves. At 8 ms the report asks B, which now owns it, and gets 32 again along with 90. That is four rows for three returns.

The report received four rows for three returns. Each machine told the truth at the instant it was asked. Reversing the read order, with B read before the move and A afterward, could miss 32 entirely. Removing repeated identifiers from a result cannot recover a missing row.

![Return 32 moves from shard A to shard B at 5 milliseconds. The report reads A at 3, when A still owns 32, and B at 8, when B already owns it.](../figures/15-05-twice.svg "The report meets return 32 on both sides of the move. Each machine told the truth at its own moment.")

For a separate planning calculation, assume 120 GB to move and 40 MB per second of usable copy capacity. Use decimal units. The initial copy alone needs 120,000 divided by 40, or 3,000 seconds. If new changes create 2 MB per second of additional work during that period, another 6,000 MB awaits processing when that copy ends. This assumes no concurrent processing of changes and ignores compression, retries and contention.

Catching up takes longer than dividing that backlog by the replay rate because new changes keep arriving. Work out the net rate first. For example, if the new owner applies 5 MB each second while another 2 MB arrives, the backlog shrinks by 3 MB that second.

## 5. Trade-offs and misconceptions

- **“The copy finished without errors” says little.** The job copied its list. Corrections made meanwhile may be missing. Compare both sides at the same point of the history.
- **The move competes with customers.** A faster copy takes network, disk and processor time away from normal requests. A slower copy lets more changes pile up. Watch the customers’ waiting time and the remaining work together.
- **Each lookup can be right and the report still wrong.** In the trace both machines told the truth, at different moments. If a report must describe one instant, that has to be arranged separately.

**A safe habit.** Decide before you start what will make you stop, such as a mismatch between the two copies or customer response times above a limit, and who has the authority to stop. Deciding during an incident is harder.

## 6. Knowledge Check

1. If ownership changed at 9 ms instead of 5 ms, what would each read order return?
2. What happens to outstanding work if new changes arrive as fast as they can be applied?
3. Which evidence would you need before switching back after B accepted return 33?

## 7. Micro-exercise

Extend the trace with an old caller writing to A at 7 ms and a current caller writing to B at 9 ms. Mark what each caller knows, one unsafe outcome and one condition under which you would pause the move.

## 8. Feedback and correction

Submit your timeline and answers with `READY`. The instructor checks who owns each change and which instant the report represents. Revise a report that relies on two different instants as if they were one.
