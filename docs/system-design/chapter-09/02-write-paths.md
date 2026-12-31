---
sidebar_label: "02 · Write paths"
mdx:
  format: md
---

# Lesson 02 — What does “saved” promise?

> **Chapter 09** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

An editor saves a new banner caption at PulseShop. The preview changes immediately. After the machine restarts, the old caption returns. The editor trusted the green message on the screen and closed the browser tab.

What must survive a successful edit, and when may the editor be told that it did?

## 2. Why does the moment of the reply matter?

PulseShop's editor screen talks to a server. The server changes the database, and perhaps a cache, and then answers. Three words matter here.

- **Memory** (RAM) is fast working space. Its content is gone when the machine loses power or restarts.
- **Storage** (a disk) is slower and keeps its content through a restart.
- To **commit** is the database's way of saying that a change is finished and recorded in storage that is meant to keep it.

A **write** changes a value. An **acknowledgement** is the success reply the caller receives. If the caller closes the editor after that reply, they need to know whether the edit survives a crash. **Durability** describes which failures a completed change can survive. The answer depends on where the change was recorded and what that storage guarantees.

Two services can both show the new caption on screen right after a save. One has already committed the edit to storage that survives a restart. The other has only placed the edit in memory on the machine that handled the request. The screen looks the same until that machine stops.

## 3. Place the acknowledgement on the timeline

**Write-through** puts the **backing store** (here the database, which holds the real value) on the path to a successful write. In our convention a write service completes the database change and updates the cache before acknowledging. Some products put this responsibility inside a cache service, others in application code. Ask which step runs first, what counts as success and what happens when only one step succeeds. Waiting for both adds latency. It does not make separate operations indivisible.

**Write-behind**, also called write-back, allows a success reply before the backing store finishes. A **queue** holds pending work for a **worker**, a background program that takes jobs from the queue and runs them later. In our example both the new copy and that queue live only in the same machine’s memory. The database can lag behind what the editor sees. A crash can destroy accepted changes. A queue that survives a machine failure changes the risk, while introducing its own cost, overload behavior and recovery rules.

A workload can combine strategies. A write-through service still needs cache-aside fills after a restart, because its cache starts empty.

The two orders side by side:

```text
write-through:  receive edit -> change database -> update cache -> reply "saved"
write-behind:   receive edit -> update cache, note the work -> reply "saved"
                                      ... later: a worker changes the database
```

The reply moves. In the first order it comes after the database change. In the second it comes before. Everything else in this Lesson follows from that one difference.

This is different from cache-aside, the read pattern of Lesson 01. Cache-aside says how a copy gets into the cache when somebody reads. Write-through and write-behind say what happens when somebody changes a value.

## 4. Two crashes on the same timeline

**Theoretical estimate.** These are synthetic timings. Use one editor, no retries, no competing writes and an initially stored caption A. Each policy attempts caption B at 0 ms. Only the completed database commit survives a machine loss.

| Time | Write-through run | Write-behind run |
| --- | --- | --- |
| 1 ms | Database write underway | B in memory and pending, success returned |
| 8 ms | Database commits B | Worker still waiting |
| 9 ms | Cache has B, success returned | B still pending |
| 50 ms | No further work | Worker commits B |

**Reading the table.** In the left column the reply is last: by the time the editor hears "saved", both the database and the cache have B. In the right column the reply is second: the editor hears "saved" 49 ms before the database has B. That stretch is the time at risk. It lasts longer when the worker is busy, so measure how old the oldest pending edit is.

The optional Task in this Chapter leaves out the cache step and replies at the moment of the commit.

Cut both runs at 6 ms and destroy the machine and any unfinished work. The database still holds A in each case. Only one editor has been told the change succeeded.

![Timeline of two write policies. Write-through replies at 9 milliseconds, after the database committed at 8. Write-behind replies at 1 millisecond and keeps the change only in memory until 50. A crash at 6 milliseconds loses the change in both, but only the write-behind editor was already told that it was saved.](../figures/09-02-reply.svg "Theoretical estimate. Compare where “saved” stands with where the crash falls. The time axis stops soon after 9 ms.")

Cut at 8.5 ms instead. In the first run B now survives despite the missing reply. A missing acknowledgement leaves the caller uncertain about the outcome. The caller must check the database or retry safely rather than assuming the edit failed.

**Why the caller is uncertain.** At 8.5 ms the database has B, but no reply has been sent. From the editor's chair, "the reply never came" looks the same whether the crash happened before the commit or after it. You met this in Chapter 08: no reply is not a "no".

Now imagine a second failure where the database commits B at 8 ms, then the cache update fails before 9 ms. The caller sees an error, yet the database already holds B. Later readers could still see A from the cache until its lifetime runs out or a delete removes it.

## 5. Trade-offs and misconceptions

Write-through can spend resources on values never read again. It also ties edit speed to the slowest store on the write path. When the database slows down, every editor waits.

Write-behind can combine several replacements of one caption if only the final text matters. Combining operations this way could erase required records of who edited what. A worker that permanently falls behind needs a limit on new work or the backlog keeps growing.

Neither policy prevents two concurrent writes from reaching the cache out of order. Lesson 04 examines that race.

- **Which one should PulseShop use?** For a price or a banner that an editor expects to keep, start with write-through: saves are rare, and a slightly slower save is cheap. Write-behind fits data that arrives very often and where losing the last moments is acceptable, such as a "recently viewed" counter.
- **"In a queue" says nothing by itself.** Before trusting background work, ask which failures the place holding it can and cannot survive.
- **A failed background write needs somewhere to go.** With write-behind the editor has already left. If the database rejects B an hour later, no open screen is waiting for the error. Somebody has to be told, and the cache must not keep showing B as if it were stored.

## 6. Knowledge Check

1. Move the database commit in the first run from 8 ms to 5 ms, keeping the reply at 9 ms. After a crash at 6 ms, what can each editor prove from the reply alone? What can a database inspection add?
2. Two machines hold the only pending edit. Give a failure that the second copy covers and one it cannot cover.
3. An editor makes three quick edits and the worker writes only the last one. Give one case where that is fine and one where something required is lost.

## 7. Micro-exercise

Use write-behind, with caption A in the database at the start. The editor saves B at 0 ms and C at 5 ms, and each save is acknowledged 1 ms later. The worker commits B at 50 ms and C at 60 ms. For a crash at 3, 30 and 55 ms, write what the editor was told and what the database holds. Then name one change that keeps the fast reply and loses less, and one new problem it brings.

## 8. Feedback and correction

Submit your timeline and answers with `READY`. The instructor will check what each reply promised and what the database held at each crash. Resolve any claim that background work has already finished merely because a caller received a reply.
