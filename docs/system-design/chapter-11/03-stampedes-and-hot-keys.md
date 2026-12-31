---
sidebar_label: "03 · Stampedes and hot keys"
mdx:
  format: md
---

# Lesson 03 — Is the product too popular or is the copy missing?

> **Chapter 11** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

A creator posts a link to PulseShop’s limited-edition headphones. The database sees a sharp burst every time the public description expires. Between bursts the database is quiet, yet one cache machine remains overloaded. The other cache machines have plenty of spare capacity.

Start with the same product name and two intervals. In the first, no usable copy exists. In the second, every lookup hits. Which machine receives the expensive work in each interval?

## 2. Why do these problems look alike?

Hot keys and stampedes both begin with many shoppers wanting the same thing. The difference is whether the cache has it.

A **hot key** is one key with so many requests that its owner struggles. Say one product gets 9,000 reads per second and its server can do 6,000. Every read is a hit, and the server is still overloaded. Move the key to another server of the same size, and the problem moves with it.

A **cache stampede** is different. The copy is missing, and many requests notice at the same time. The first one is already fetching a new copy, but the answer is not back yet. The others see the same gap and start the same fetch. One popular key can cause this when it expires. So can thousands of ordinary keys that expire together.

A third case can hide behind the same busy database. **Cache penetration** means requests for something that does not exist, such as product 99999999. The database answers “not found”. If the app stores only products it found, no copy ever appears. Every repeat goes to the database, and no fetch ends the gap.

In short, a hot key means too many reads of a copy that exists. A stampede means too many fetches of a copy that is missing for a moment. Penetration means repeated fetches for something that will never have a copy.

**Why it matters.** The database was sized for the few reads that miss. A burst of identical misses or a flood for missing products asks it to do work the cache was meant to absorb. If it slows down, waiting requests pile up in the app as well (Chapter 03).

## 3. Count overlapping work for one key

A stampede lasts from the moment the copy becomes unusable until a new one is in place. Suppose a fetch takes 80 ms and a request arrives every 10 ms, starting at 0 ms. Eight requests, at 0, 10, 20 and so on up to 70 ms, arrive before the first fetch is done. If nobody coordinates them, the database does the same work eight times. That may slow it down. Then the gap grows, and even more requests get in.

![Eight requests arrive every 10 milliseconds from 0 to 70. Each starts its own fetch of 80 milliseconds. The first copy is ready only at 80, so all eight fetches run.](../figures/11-03-gap.svg "Theoretical estimate. Every bar is the same database work. The first one would have been enough.")

**Counting eight.** Arrivals are at 0, 10, ..., 70 ms. The first fetch ends at 80 ms. An arrival before 80 sees no copy. A rule of thumb for the pile-up is **arrivals per second × fetch duration in seconds**: here `100 × 0.08 = 8`.

**Request coalescing** stops the repeats. One request fetches, and the others wait for its answer. In Chapter 04 you met this at the edge as request collapsing.

Ask three questions before you rely on it.

1. **Who can see whom?** A group inside one process knows nothing about a fetch in another process.
2. **Who may share?** Only requests that are allowed to get the same answer. A description in English and one in Hindi are two different keys.
3. **What if the fetch fails or hangs?** Each waiting request needs a deadline, and the number of waiting requests needs a limit. If all of them try again at once, the burst is back.

**Coalescing in words.**

```text
a request misses for key K
if a fetch for K is already running here:
    wait for that fetch and use its answer
otherwise:
    start the fetch, and remember that it is running
    if it succeeds, store the answer and give it to the waiting requests
    if it fails, tell the waiting requests
    in both cases, then forget that it is running
```

The last line matters. If a failed fetch stays on the list, later requests keep getting that old failure instead of trying again. If a hung fetch stays there, they wait without end.

## 4. Follow a cold burst through three processes

**Theoretical estimate.** The times are synthetic. At 0 ms a public copy expires. During the next 30 ms, processes A, B and C each receive four requests for it. Every fetch takes 80 ms, whatever the load. Nobody gives up, and no answer is back before all twelve requests have arrived.

| Who shares | Fetches started | Requests served by each |
| --- | --- | --- |
| Nobody | 12 | 1 |
| Requests in the same process | 3 | 4 |
| All processes, ideally | 1 | 12 |

The last row is ideal. Between machines, something has to choose who may fetch, and something has to happen when the chosen one disappears. A permission with a time limit is not enough by itself. If it lasts 60 ms and the fetch takes 80 ms, a second worker starts while the first is still busy. Then you are back at the late answers of Chapter 09, Lesson 04.

![Twelve requests in three processes. Without sharing the database gets 12 fetches. Sharing inside each process leaves 3. Sharing across all processes leaves 1.](../figures/11-03-coalesce.svg "Theoretical estimate. Dots are requests, in three processes of four. Each coloured arrow is one fetch.")

Now the copy is there and every read is a hit. Reads arrive at 9,000 per second, and the owner can finish 6,000. Every second, 3,000 more are waiting. The database is not involved at all, so sharing fetches does not help here.

## 5. Trade-offs and misconceptions

- **Spread the deadlines.** **Jitter**, the random delay you added to retries in Chapter 08, also works for TTLs. Thousands of keys then expire at different moments. It does nothing for one hot key, because all its readers still share one deadline.
- **Remember “not found” too.** Store that answer with a short TTL, say 30 seconds, and repeats become hits. If the product is created in that time, delete the stored answer, or shoppers may miss it for up to 30 seconds. A slow lookup from before the creation can still store the old answer again, so keep the TTL short. A bot that invents a new ID each time still gets through and fills the cache with useless entries. So first reject IDs that cannot be valid. Chapter 13, Lesson 07 shows a small summary that can say “certainly not here”.
- **Fill before the demand.** **Cache warming** loads copies before shoppers ask, for example after a restart. **Theoretical estimate:** 500 sale products at a steady 50 fetches per second take 500 / 50 = 10 seconds. You must guess the right keys. Copies loaded in a short time also expire in a short time, so if you load faster than the database can refill, spread their deadlines.
- **Extra copies help a hot key.** Keep a copy in each app process, and most reads never reach the owner. An old text can now survive in more places. That may be fine for a description. It is not fine for the stock that decides a purchase.
- **Look before you choose.** Compare the load on each owner and the number of fetches running at once, in a quiet minute and right after an expiry. Keep private data out of those measurements.

## 6. Knowledge Check

1. If A receives all twelve arrivals, which rows of the table change? Explain the boundary that matters.
2. An origin slows from 80 ms to 120 ms under the regular 10 ms arrival pattern. How many requests can start before the first completion?
3. Which observation would shift your investigation from duplicate fills to a hot owner?
4. A bot asks for 200 deleted products, each 5 times per second. “Not found” is stored for 20 seconds, and requests for one product share a fetch. Estimate the database reads per second before and after. What changes if the bot invents a new ID every time?

## 7. Micro-exercise

Put six arrivals at 0, 5, 15, 25, 45 and 65 ms, alternating A and B. One shared cache starts empty. Each origin call takes 40 ms. A fill remains usable until the end. Draw independent and process-local sharing timelines, counting starts, waits and hits in each.

## 8. Feedback and correction

Submit the timelines and answers with `READY`. The instructor will check which work is shared, which calls already started before the first fill and which machine remains busy after the cache warms. Resolve any mix-up between simultaneous calls and requests per second.
