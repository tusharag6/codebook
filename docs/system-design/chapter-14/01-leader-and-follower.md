---
sidebar_label: "01 · Leader and follower"
mdx:
  format: md
---

# Lesson 01 — Why did the saved address disappear?

> **Chapter 14** · **Phase 1** · **Estimated time**: 25 min

## 1. PulseShop incident

You change your PulseShop delivery address from Park Road to Lake Road. The screen says “Saved.” You reopen the page and see Park Road. A minute later Lake Road returns without another edit. Support suspects the browser, but both reads reached the database. One went to a different machine.

Which machine did the save reach? Which machine supplied each answer? Those questions are worth asking before you tell a buyer to submit the form again.

## 2. Why keep another copy?

A **replica** is a copy of data maintained by a database system. **Replication** is the process of carrying changes between copies. A cached card from Chapter 09 could be thrown away at any time. A replica is meant to hold all the data, because one day it may have to take over. A second machine could handle some reads while the first serves writes. A copy in another building might also help if the first building loses power. Those goals place different demands on a copy.

Here each copy lives on its own **machine**, meaning a separate computer running the database. Changes travel between machines over a network, which takes time and can fail.

For browsing, you care about which answers the copy can serve and how quickly. For recovery, you care about which changes survive and who can safely accept the next write. This Lesson follows a read while both machines are running normally.

One rule of thumb helps throughout this Chapter: whenever there are two copies, ask "which one did this answer come from, and how far behind was it?"

## 3. Follow one change through the database

In **leader-follower replication**, one machine, the leader, accepts all changes for this data. A follower receives those changes and repeats them. Our follower also answers read queries. Some standbys, machines kept ready for recovery, do not.

The leader writes each change into a **log**, an ordered record of changes. Number the edits 41, 42 and so on. (A real database may use byte positions instead.) On the follower, edit 42 passes three stations:

1. **Received.** The record has arrived.
2. **Stored durably.** The record is on disk and survives a restart.
3. **Replayed.** The change has been applied to the data that queries see.

Think of a parcel: it has arrived at your building, then it is safely in your mailroom, then it is unpacked on your desk. It is yours from the second step, and usable from the third.

Between stations 2 and 3 the follower safely owns edit 42 and still answers with edit 41. That is the gap in the incident.

**Why not apply at once?** Receiving and storing are quick appends to a file. Applying has to change the data itself, and it may wait behind a long query that is still reading the old version.

An **acknowledgement** is a message that confirms one particular step. Under an **asynchronous** policy, the leader tells you “Saved” without waiting for the follower. Under a **synchronous** policy it waits until named copies have reached a named station. So ask two things about any “synchronous” setup: which copies, and which station?

**Replication lag** says how far a copy is behind. You can count the missing changes, or you can measure the time from a change’s commit until it is visible on the copy. These are different numbers. Always say which one you mean.

For example, "3 edits behind" says nothing about seconds, and "2 seconds behind" says nothing about how many edits. A busy shop can fall thousands of edits behind in 2 seconds.

## 4. Reconstruct the two answers

**Theoretical estimate.** This synthetic trace uses one clock, one address and no cache. Every read begins a fresh query. There are no further edits. A millisecond is one thousandth of a second.

```text
  0 ms   Both machines show edit 41, Park Road.
 10 ms   Leader commits edit 42, Lake Road.
 12 ms   Phone receives the save acknowledgement.
 16 ms   Follower receives edit 42.
 20 ms   Follower stores the log record durably.
 30 ms   Phone opens the address page on the follower.
 85 ms   Follower applies edit 42.
 90 ms   Phone opens the page again on the follower.
```

**What the phone sees.** The read at 30 ms asks the follower, which has not yet applied edit 42, so it shows Park Road, although the leader already holds Lake Road. The read at 90 ms comes after the apply at 85 ms and shows Lake Road. Nothing was edited in between.

At 30 ms the follower is one edit behind. The missing edit is 20 ms old. Its complete visibility delay is 85 minus 10, or 75 ms. You can compute that last number only after you know the replay time. A dashboard showing the gap at 30 ms cannot tell you how much longer the phone will wait.

![The leader shows edit 42 from 10 milliseconds on. The follower receives it at 16 and stores it at 20 but shows edit 41 until 85. A read at 30 milliseconds gets Park Road and a read at 90 gets Lake Road.](../figures/14-01-lag.svg "Theoretical estimate, in milliseconds. Edit 42 is already on the follower’s disk at 20 ms. Queries see it at 85 ms.")

At 90 ms the follower is current. Leave the address alone for an hour. The last edit becomes an hour old even though no work is outstanding. Time since the last change is a poor alarm on a quiet account.

## 5. Trade-offs and misconceptions

You want buyers to see their own edits. This promise is called **read your writes**: a later read in your session shows your change or something newer. Three ways to try it:

| Idea | Cost or risk |
| --- | --- |
| Send that buyer’s reads to the leader | Uses up the leader’s capacity |
| Wait until the follower has reached the edit’s position | Takes time, and you need a rule for when it takes too long |
| Sleep for a fixed time, then read | Proves nothing. The replay may still be unfinished |

- **“Synchronous” is not one setting.** PostgreSQL can wait for replay on chosen standbys, with `remote_apply`. Other followers may still be behind.
- **A stale read is not always a problem.** It shows an older version than you needed. For a photo caption that hardly matters. For a parcel address it does.
- **An up-to-date machine can still give an old answer.** A query inside a transaction that started earlier may keep using its older snapshot.

**A simple plan for one page.** Send the reads that follow a user's own save to the leader for a short while, and send everything else to followers. Then measure how often a follower is further behind than you assumed, because the "short while" is a guess until you do.

## 6. Knowledge Check

1. A log lists edit 42 as durable at 20 ms. Which extra timestamp would settle a dispute about the answer to a fresh query at 40 ms?
2. A second follower applies edit 42 at 110 ms. What could two reads at 95 and 100 ms show if they switch followers?
3. What evidence would you ask for before promising visibility within 50 ms of every save?

## 7. Micro-exercise

Draw a separate timeline for an order note committed at 8 ms, stored on a follower at 13 ms and applied at 28 ms. Place fresh follower reads at 12, 18 and 29 ms and one leader read at 12 ms. Mark what changes if the buyer only receives success after replay.

## 8. Feedback and correction

Send your timeline and answers with `READY`. The instructor will check which clock interval you measured and what each acknowledgement proves. Correct any claim that treats a received log record as a visible row.
