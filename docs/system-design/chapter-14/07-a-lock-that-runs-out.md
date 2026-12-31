---
sidebar_label: "07 · A lock that runs out"
mdx:
  format: md
---

# Lesson 07 — Your lock ran out while you slept

> **Chapter 14** · **Phase 1** · **Estimated time**: 30 min

## 1. Yesterday’s prices, today’s sale

At 09:00 PulseShop starts a sale. A job writes the new price list into a shared file, and a lock makes sure that only one worker writes at a time. At 09:01 the old prices are back, and 212 orders go out at the wrong price.

The log shows that worker A took the lock, and later worker B took the lock. At no moment did the lock have two owners.

So the lock worked exactly as designed. The fault is in the belief that holding a lock a moment ago means holding it now.

## 2. Why must a lock run out?

A **distributed lock** is a record in a shared store that says “this work belongs to A for now”. Workers ask for it before they start.

A **worker** is a background program that does such a job. **Distributed** means the workers run on different machines, so they cannot use a lock inside one program's memory.

If A loses power, nobody removes the record. So the record gets a time limit. In Chapter 08 you met such a claim with a time limit as a **lease**. (In Chapter 03 the word meant a borrowed database connection.)

The limit solves the crash and creates a new problem. The store counts the seconds on its side. A process can be paused by its runtime, by an overloaded machine, or by a slow disk. A message can also wait in the network. When A continues, its next line of code runs as if no time had passed.

Checking the clock just before writing makes the gap smaller. The pause can still come after the check.

## 3. Let the file say no

The lock store cannot stop A. The file’s storage can, because every write has to pass through it.

Lesson 02 named this **fencing** and gave each new owner of a database a higher number. The same works here. Each time the lock is granted, the lock service hands out a number that is higher than all earlier ones, a **fencing token**. The worker sends its token with every request. The storage remembers the highest token it has seen. It refuses anything lower and accepts equal or higher, since one owner may write several times.

This needs two things. The numbers must never go back, even when the lock service loses a machine. And the storage must compare and write in one step.

In pseudocode, the storage does this as one step:

```text
# highest_seen starts at 0
if request.token < highest_seen:
    refuse
highest_seen = request.token
write the data
```

One limit remains. The storage only knows the tokens that have reached it. If B holds token 72 but has not contacted the storage yet, a late write with 71 is still accepted. So B should show its token when it reads the old file, before it calculates anything from it.

## 4. Replay the morning

**Theoretical estimate.** Seconds after 09:00, one clock. The lock lasts 30 s.

```text
 0 s   A gets the lock, token 71, and reads the old price list.
 6 s   A is paused.
30 s   The lock runs out.
33 s   B gets the lock, token 72, and shows it when it reads the file.
36 s   B writes the sale prices.
38 s   B gives the lock back.
45 s   A continues and writes its list, made from the old prices.
```

**The key moment is 45 s.** From A's point of view almost nothing has happened since it read the list. It was paused, so it cannot know that 39 seconds went by and that B has finished the job.

![Three rows over 50 seconds. Worker A works until 6, is paused until 45 and then writes. The lock belongs to A with token 71 from 0 to 30 and to B with token 72 from 33 to 38. Worker B works from 33 to 38.](../figures/14-07-expired.svg "The lock never has two owners. A’s write arrives 15 seconds after its time ran out.")

Without a check, the last write wins and the old prices return. With the check, the storage has seen 72, so it refuses 71. A gets an error.

A longer lock would have hidden this pause, and everyone would wait longer after a real crash.

## 5. Trade-offs and misconceptions

**First ask what a broken lock costs.** Martin Kleppmann separates two purposes.

- **Efficiency.** The lock saves double work. If it fails, a report is calculated twice.
- **Correctness.** The lock protects a rule. If it fails, data is wrong or money is lost.

**For efficiency, one Redis command is enough.** Redis is the store from Chapter 11.

```text
SET lock:report 9f3c81… NX PX 30000
```

`NX` means “only if the key does not exist”. Redis answers `OK` if you got the lock and `(nil)` if you did not. `PX 30000` removes the key after 30,000 ms. The value is random and different for each attempt. It lets you return only your own lock: delete the key only if it still holds your value, in one step. Redis 8.4 has the command `DELEX` with `IFEQ` for this, and older versions use a small script. A plain `DEL` could remove the lock of the next owner. It says “mine” and not “newer”, so it is not a fencing token.

If that Redis machine fails and a copy takes over, the newest lock may be missing, because the copying is asynchronous.

**Redlock** asks five independent Redis machines and needs a majority in time. Experts disagree about it.

| Martin Kleppmann | Salvatore Sanfilippo, who created Redis |
| --- | --- |
| It hands out no rising number | A random value works too: the worker first stores it next to the data, and the storage writes only if it is still there |
| It is only safe if pauses, delays and clock errors stay small | Clocks need only run at about the same speed, and the worker checks the elapsed time after it gets the lock |

They agree on one point. A pause after that last check can hurt every lock that runs out. A lock service built on consensus, such as etcd, does not change this. What etcd adds is a number that rises with every change, its **revision**. It can serve as the fencing token if the outside system checks it.

**For correctness, look for a simpler guard first.**

- The data sits in one database: use a transaction or a conditional update, as in Chapter 12.
- Something may happen only once: use a unique constraint or an idempotency key, as in Chapter 08.
- The work touches another system that can compare numbers: use a lock with a fencing token.
- The other system cannot compare anything: the lock only lowers the risk. Plan how to find and repair the damage.

**A short test for any design that uses a lock.** Imagine the holder freezing just before its write, for ten minutes, then carrying on. If something bad happens, say what stops it. If the only answer is the time limit, the design is not yet safe.

## 6. Knowledge Check

1. A job needs 8 s. Pauses of up to 15 s have been seen. The lock lasts 20 s. Can two workers be active together? What does a limit of 60 s improve, what does it cost, and what does it still not prove?
2. A storage service has seen token 80. Requests arrive with 82, 81, 82 and 83, in this order. Which are accepted? What went wrong for the worker with 81?
3. In section 4, A’s last line is a plain `DEL` of the lock at 46 s. Worker C got the lock at 44 s. Who is unprotected from then on, and what would the random value have changed?
4. Classify two jobs as efficiency or correctness: resizing a product photo, and paying a seller’s weekly balance. Choose a guard for each and defend it.

## 7. Micro-exercise

A teammate protects a stock export with this code. The variable `start` holds the time just before the first line. `await redis.set("lock:export", "locked", { condition: "NX", expiration: { type: "PX", value: 10000 } }); const rows = await readStock(); if (Date.now() - start < 10000) await storage.write("stock.csv", rows); await redis.del("lock:export");` Find at least three faults. For each one, write a short story with times in which it does harm. Then write the rule that the storage should follow, in one sentence. A good answer separates the faults that you can repair in this code from the one that only the storage can repair.

## 8. Feedback and correction

Send your answers and your stories with `READY`. The instructor will move the pause to a new place in your story and ask who refuses the late write. Correct any answer that relies on a longer time limit or one more look at the clock.
