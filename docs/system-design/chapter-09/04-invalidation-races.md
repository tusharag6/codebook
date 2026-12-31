---
sidebar_label: "04 · Invalidation races"
mdx:
  format: md
---

# Lesson 04 — How an old value comes back

> **Chapter 09** · **Phase 1** · **Estimated time**: 40 min

## 1. PulseShop incident

PulseShop support has three records for a correction. The catalog database committed “cotton” at 12:00. The cache confirmed a deletion just afterwards. A shopper who opened the product later still saw “linen.” All records identify the same product, language and market. The team has already ruled out a browser copy.

One engineer proposes updating the cache on every write. Before deciding, reconstruct what a read already underway could do, then test the proposed change with two writers.

## 2. Why can a successful deletion be undone?

So far the only way an old price left the cache was its deadline. When an editor corrects a mistake, you may not want to wait for that.

**Invalidation** withdraws permission to use a cached copy. Deleting a key is one way to do that. A delete can remove everything present at the moment it runs and still leave a problem. A previous request might carry an old answer that has yet to reach the cache.

**Concurrent** operations overlap in time. A **race** occurs when their relative timing can change a meaningful outcome. A single app process waiting for two network replies can have a race even without running two instructions simultaneously. Logs showing that every individual call succeeded are compatible with several different orders.

## 3. Follow one version through two independent systems

Give each committed change of the product a **version**, a number that the database increases each time. Version 8 is newer than version 7, whatever the clocks on the machines say.

**Versions in one line.** The database keeps the number beside the product and adds one inside the same change that edits the text. So a higher number always means a later commit of that product. Two machines' clocks can disagree by a few milliseconds or more, so a clock time from each writer cannot give the same promise.

An **atomic** action looks like one single step to everybody else. Assume that each database operation is atomic and that each cache operation is atomic. The two together are not. Between “read the database” and “fill the cache”, other requests can do anything. The same gap lies between committing an edit and updating the cache.

**Why "atomic" is not enough.** Think of two notebooks, the database and the cache. You can write one line in one notebook without anybody seeing half a line. You cannot write in both at the same instant. Somebody can always look, or write, between your first line and your second.

So keep three questions apart:

- Which version does the database hold now?
- Which version would the cache return now?
- Which versions are still travelling inside unfinished requests?

A drawing of stored values leaves out the third question. That is usually where the surprise comes from.

## 4. Two ways to finish with an older copy

**Theoretical estimate.** Synthetic offsets use one clock, a single cache and a database that returns the latest commit when it reads. Each fill receives a fresh 30 s lifetime. Network delays can vary.

| Offset | Event | Database | Cache |
| --- | --- | --- | --- |
| 0 ms | Reader misses and reads linen, version 7 | 7 | Empty |
| 4 ms | Writer commits cotton | 8 | Empty |
| 6 ms | Writer invalidates the key | 8 | Empty |
| 20 ms | Delayed reader fills from its earlier result | 8 | 7 |
| 25 ms | New reader hits | 8 | 7 |

The final reader receives linen. The deadline for the old fill is 30,020 ms. That permits a lookup more than 30 s after the correction to reuse the old answer. Delaying the fill further makes the gap larger. Deleting before commit introduces another opening, when a new reader can miss and still read the old database value.

![A reader reads linen, version 7, from the database. A writer then commits cotton as version 8 and deletes the cache key. After that the slow reader fills the cache with version 7.](../figures/09-04-late-fill.svg "The delete worked. The old answer was still travelling inside the reader, where no delete could reach it.")

**The first trace in slow motion.** The reader did nothing wrong. It missed, asked the database and received the value that was correct at that moment. Then it was delayed, for example by a slow network, a busy process or a pause in the program. While it was delayed, the writer changed the database and deleted the key. The key was already empty, so the delete removed nothing. Then the reader arrived with its answer and stored it. The cache has no way to know that this answer is older than the delete.

Now test the engineer's proposal to update the cache on every write, using database-first **write-through**. Each writer waits for both its own operations before replying. There is no rule ordering the two writers’ cache publications.

![Writer A commits version 9 and Writer B commits version 10. B stores 10 in the cache at 5 milliseconds. A's delayed request stores 9 at 12 milliseconds. The database holds 10 and the cache holds 9.](../figures/09-04-two-writers.svg "The database saw A then B. The cache saw B then A. Both writers were told that everything worked.")

**The second trace, step by step.** A commits 9, then B commits 10, so the database ends at 10. B's message to the cache is quick and arrives at 5 ms. A's message was held up and arrives at 12 ms. The cache does what it is told and replaces 10 with 9. Nothing corrects it until the next delete, the next write or the deadline.

The cache obeyed its arrival order. The database obeyed its commit order. Those orders differ. Waiting for both operations within each request gave neither writer control over the other.

## 5. Trade-offs and misconceptions

There are two families of defence, and each has a price.

- **Take turns.** Only one operation at a time may work on a product, from its database step until its cache step. Every reader, writer and repair script has to obey. One slow operation then holds up all the others.
- **Check the version while storing.** The cache accepts a copy only if its version is newer than the newest one it has recorded for that key. The check and the store must be one atomic step, otherwise a newer write slips in between. A delete therefore cannot forget the version: the cache keeps a short-lived marker, called a **tombstone**, that holds it. If the marker is lost, for example when memory runs short, a late older version looks fine again.

A third answer is not to depend on the copy. For a charge, ask the database at the moment of purchase. For a caption, a short delay might be acceptable. Say what harm an old value does, then agree how long it may last.

“Every call succeeded, so the data is right” is the belief behind this incident. All calls in both traces succeeded.

**What most teams start with.** Delete the key after the database commit, and also give every copy a TTL. The delete handles the common case quickly. If a late fill slips through, the TTL limits how long the mistake normally lasts. This accepts a rare stale answer in exchange for simple code. It is a choice about risk, not a proof of correctness. Where a stale answer is not acceptable, use one of the defences above.

## 6. Knowledge Check

1. Move the delete from 6 ms to 22 ms. What changes for lookups at 21 ms and 25 ms? Assume a miss fills immediately from storage.
2. Which successful operation would you move to change the final cache value in the two-writer trace while preserving commit order?
3. Suppose a restart at 10 ms erases the cache and its version information. What evidence would a recovering cache need to reject A?

## 7. Micro-exercise

Draw a log with two writers, one reader and two app instances. Give both writers positive acknowledgements, then show one reader returning an old version. Mark the smallest interval your proposed coordination rule must cover and one failure that could defeat it.

## 8. Feedback and correction

Submit the log and answers with `READY`. The instructor checks both races, version ordering and the limits of TTL. Explain the difference between an old reply already in flight and a later reader discovering an old cache entry before the Learn-First Gate review.
