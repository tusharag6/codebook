---
sidebar_label: "03 · Refresh ahead"
mdx:
  format: md
---

# Lesson 03 — Who waits for the next copy?

> **Chapter 09** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

PulseShop’s sizing guide is read every few seconds and hardly ever edited. Its cached copy lives for 60 seconds. Once a minute one shopper meets an expired copy and waits 4 seconds for the database. Everybody else gets the guide at once.

The guide itself did not change. Does anybody have to wait for it?

## 2. Why is a refresh a separate decision?

Lesson 01 showed what a miss costs: one shopper waits while the database is asked. For a popular item that happens again each time the copy expires.

Lesson 02 was about a **write**, which changes a value. A **refresh** reads a value again to replace an existing copy. It can run without any edit. It protects no data, because the database already has the value. It only decides who pays for the next read.

Keeping writes and refreshes separate helps you compare costs. A write policy governs durability and what a success reply promises. A refresh policy governs latency around the expiry boundary. A product can use write-through for edits and still let unchanged guides expire every minute.

**Three ways to treat an old copy.** Do not confuse them.

- **Expire and wait:** the next reader after the deadline asks the origin and waits.
- **Refresh ahead:** a reader shortly before the deadline gets the old copy, and a new one is fetched.
- **Serve stale:** after the deadline, the old copy is still returned under an explicit rule, as in Chapter 04, Lesson 03.

## 3. Start before the deadline

**Refresh-ahead** starts fetching a replacement while the old copy may still be used. You choose a **refresh window**, the last part of the lifetime. In the common form, a read inside that window does two things. It gets the existing copy immediately, and it starts one fetch in the **background**, meaning that no shopper waits for it.

Think of the entry as having a **soft deadline**, when the window opens, and a **hard deadline**, when the old copy stops being usable. Before the soft deadline, reads return the cached copy and start nothing. Between the soft and hard deadlines, the first read triggers a background load while returning the existing copy.

Two limits follow.

- Something has to start the fetch. Here it is a read. Merely setting a refresh window does not create a timer or background job. If nobody reads during the window, nothing starts and the copy expires as usual.
- The fetch has to finish before the hard deadline. If it finishes late, readers in the gap have no usable copy.

**The arithmetic.** With a lifetime of 60 s and a window of 10 s, the soft deadline is `60 - 10 = 50` s after the fill. A **background** fetch is one that no shopper is waiting for. The request that started it is answered without waiting, and the fetch finishes on its own.

```text
0 s                               50 s (soft)        60 s (hard)
|--- fresh: just answer -----------|--- answer, and ---|--- must not use
                                        start one fetch      the old copy
```

## 4. Reads inside and outside the window

**Theoretical estimate.** A copy is filled at 0 s, lives 60 s and has a 10 s refresh window. The soft deadline is 50 s and the hard deadline is 60 s.

| Read at | Fetch takes | New copy ready | What readers see |
| --- | --- | --- | --- |
| 42 s | Not started | None | The old copy at once. Window has not opened yet. |
| 54 s | 4 s | 58 s | The old copy until 58 s, then the new one. Nobody waits. |
| 54 s | 9 s | 63 s | The old copy until 60 s. From 60 s to 63 s there is no usable copy. |
| 62 s (no earlier read in 50–60 s) | 4 s | 66 s | Expired copy at 62 s. Reader waits 4 s for a normal miss. |

For the third row, decide in advance what a reader in the gap receives. They can wait for the load that is already running, receive an older copy that the rules explicitly allow, or get an error. Leaving that choice unwritten causes surprises during a slow database minute.

![Three timelines between 40 and 70 seconds. A read at 54 seconds with a 4 second fetch leaves no gap. With a 9 second fetch there is no usable copy from 60 to 63 seconds. With no read until 62 seconds there is no usable copy from 60 to 66 seconds.](../figures/09-03-window.svg "Theoretical estimate. The window is open from 50 s to 60 s. Orange is the time without a usable copy.")

The fourth row shows the cost of waiting for a read to start the fetch. Because no shopper arrived between 50 s and 60 s, the window did not prevent an ordinary miss. For a quiet page that hardly matters, because few people wait.

**The rule behind rows two and three.** A fetch started at time `t` is ready at `t + duration`. There is no gap only if that is no later than the hard deadline. So the window has to be longer than a slow fetch, not just a normal one, and a read has to arrive early enough inside it.

The new copy gets its own lifetime when it is stored. In row two it is stored at 58 s, so its hard deadline is 118 s and its soft deadline is 108 s.

**How to choose the window.** Start from how long a slow fetch takes, then add the usual gap between reads. If slow fetches take 4 s and this guide is read every few seconds, a 10 s window leaves room to spare. If it is read once every 30 s, most lifetimes pass with no read in the window.

## 5. Trade-offs and misconceptions

- **It is a bet on demand.** A background fetch is wasted if nobody asks for the new copy after it completes. If a promotion ends at 60 s, the read at 54 s still paid the database for one more copy.
- **It can multiply work.** If twenty readers arrive in the window and each starts a fetch, the database gets twenty reads instead of one. The rule “one fetch” has to be enforced by something. Chapter 11 returns to this.
- **It cannot hide a slow outage indefinitely.** If the database stops answering before 50 s, the copy still reaches its hard deadline at 60 s. Decide whether serving an older copy beyond the hard deadline is allowed for this field.
- **It does not save an edit.** Refreshing reads from storage; it cannot bring back a change that never reached lasting storage.
- **It does not remove staleness.** While the background fetch runs, readers continue receiving the old copy until the replacement replaces it.
- **Use it for items that are popular and slow to build.** For an item read once an hour, almost no read falls inside a short window, and you have added moving parts for nothing.

## 6. Knowledge Check

1. Use the 60 s lifetime and the 10 s window. The guide is read only at 49 s and at 61 s. What does each reader experience, and why did the window not help?
2. A teammate says that a larger window is always safer. Give one benefit and one cost of a 40 s window.

## 7. Micro-exercise

A guide lives 40 s and has an 8 s refresh window. Reads arrive at 31, 35 and 41 s. A fetch takes 7 s and only one runs at a time. Nobody may receive an expired copy. For each read, write whether it gets an answer at once and whether it starts a fetch. Propose an answer for the read that has no usable copy.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will check when the window opens, what started each fetch and when the new copy became usable.
