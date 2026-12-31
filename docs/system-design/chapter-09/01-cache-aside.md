---
sidebar_label: "01 · Cache aside"
mdx:
  format: md
---

# Lesson 01 — When does a catalog read reach the database?

> **Chapter 09** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

PulseShop’s home page shows a short description and a public price for each featured product. An editor changes one price. A shopper refreshing the page still sees the earlier price, even though the browser contacts the app on every refresh. At the same time, the database team reports far fewer reads than the app reports page views.

Follow one product inside the app. Where could a second copy live, and what would make the app consult the database again?

## 2. Why pay for a lookup before a lookup?

Some words first.

- A **database** is a program that keeps data safely and answers questions about it. Here it holds every product and its price.
- A **read** asks for data without changing it.
- A **cache** is a second, temporary copy kept where it is quicker or cheaper to get.
- The **application**, or app, is PulseShop's own server program. It receives the shopper's request and builds the answer.

Suppose assembling one product card takes several database reads. Many shoppers request exactly the same card. Keeping the assembled result close to the application can save both database work and the time spent assembling each reply. This is **application caching**. The CDN of Chapter 04 kept its copy in front of the app. This copy sits behind the app, so every request still arrives, and the app decides what to reuse. The reusable item might be an object with three fields, even when the page surrounding it is different for every shopper.

Here the **origin** is the operation that obtains the authoritative card from storage. The database decides what the current public price is. Losing the cached card costs work. Losing the only record of a price edit would lose information. That difference determines whether you can safely discard an entry.

**Why a copy can be so much cheaper.** Building the card from the database means sending a query over the network, letting the database find the stored records and assembling the reply. Reading a finished card from **memory** (the program's fast working space) skips that work. **Latency** is the time you wait for an answer, and a cache lowers it for hits. It also lowers the **load**, the amount of work arriving at the database.

The price is that there are now two places holding a price, and they can disagree. Most of this Chapter is about that disagreement.

## 3. Give each copy a name and a deadline

With **cache-aside**, the application looks for a stored copy first and goes to the origin only when it has to. A usable copy is a **hit**. Without one, the lookup is a **miss**. The application then asks the origin and can save the answer for the next reader. Saving it is called a **fill**. An empty cache is **cold**. It becomes **warm** as useful copies collect.

![The app looks in the cache first. On a miss it reads the database, then fills the cache with the answer.](../figures/09-01-aside.svg "The cache never talks to the database. The app does all three steps, and steps 2 and 3 happen only on a miss.")

The **key** is the name a copy is stored under. Everyone who uses the same key gets the same answer. Suppose a price depends on the market. Under the key `product-17`, a visitor in India could receive the price for Germany. Under `product-17:IN` they cannot. The colon only separates the parts of the name. A member discount is a separate question, because it depends on who is asking. In this Lesson the card holds public fields only.

**What makes a good key.** Include every input that changes the answer, and leave out inputs that do not. Too little in the key shows somebody the wrong answer. Too much gives everybody a private copy, and then there are hardly any hits.

A **time to live** (TTL) says how long a copy may be used. With a fixed lifetime, the clock starts at the fill. A copy stored at 2 s with a TTL of 10 s answers lookups before 12 s. At exactly 12 s it has expired. A hit does not move that deadline. Some caches restart the clock at every use instead. Under that rule a busy copy might never expire.

Expired means “may no longer be used”. It does not mean “already deleted”, and it does not start a new read. The origin is asked only when somebody wants the card again.

In words, one lookup goes like this.

```text
look in the cache under the key
if a copy is there and its deadline has not passed:
    answer with that copy                      (hit)
otherwise:
    ask the origin                             (miss)
    if it gave an answer, store it with a new deadline
    answer with what the origin said
```

The cache is passive. It does not know that a database exists. The application decides when to look, when to ask the origin and what to store.

## 4. Follow a price edit between two reads

**Theoretical estimate.** Use a single clock, instantaneous operations, one key and a fixed 10 s TTL. These synthetic numbers describe an application policy. Ignore browser and edge caches.

| Time | Event | What the shopper receives |
| --- | --- | --- |
| 2 s | First lookup, origin price ₹400 | ₹400 from origin |
| 5 s | Editor saves ₹360 at the origin only | No lookup |
| 7 s | Second lookup | ₹400 from cache |
| 11 s | Third lookup | ₹400 from cache |
| 12 s | Fourth lookup | ₹360 from origin |
| 14 s | Fifth lookup | ₹360 from cache |

**Read the table one row at a time.** At 2 s the cache is cold, so the app asks the database, gets ₹400 and stores it until `2 + 10 = 12` s. At 5 s the editor changes the database. Nothing tells the cache, so its copy still says ₹400. At 7 s and 11 s the deadline has not passed, so the cache answers and the database is never asked. At 12 s the copy has expired. The app asks again, gets ₹360 and stores it until `12 + 10 = 22` s. At 14 s the deadline has not passed, so the cache answers ₹360.

Notice how long the old price stayed visible: from 5 s to 12 s, which is 7 s. With a fixed lifetime, the wait after an edit is at most the time left on the copy, as long as the read that filled it was quick. An edit just after a fill waits almost the whole lifetime. An edit just before the deadline waits hardly at all.

Three hits divided by five lookups gives a **hit ratio** of 60%. Two hits delivered a price already superseded at the source. An entry can be within its lifetime and still be out of date. Count those observations separately. Checkout must confirm the charge against trusted current data under its own purchase rules.

![Timeline of one price. The database changes from 400 to 360 rupees at 5 seconds. The cached copy keeps 400 until it expires at 12 seconds. The lookups at 7 and 11 seconds get the old price.](../figures/09-01-stale.svg "Theoretical estimate. The orange stretch is the time in which a valid copy is also a wrong one.")

A **millisecond** (ms) is one thousandth of a second. The **mean** is the total cost divided by the number of lookups.

Now change only the timing model. Suppose a hit takes 1 ms. A miss costs 1 ms for lookup, 8 ms at the origin and 1 ms to fill, all in sequence. For this mix the mean cost is `(3 × 1 + 2 × 10) / 5 = 4.6 ms`. This calculation assumes constant costs and no overlapping work.

## 5. Trade-offs and misconceptions

- **Not everything is worth caching.** People rarely type exactly the same search, so a stored search result is seldom used twice. One product can also sit in dozens of stored searches, and an edit would have to reach all of them. A single card is easier to name and to reuse, but one page may need several lookups.
- **A high hit ratio is not freshness.** In the table, two of the three hits delivered an old price.
- **A TTL counts from the fill, not from the edit.** If the origin read the old price and then answered slowly, the copy is already out of date when its 10 s begin.
- **Choosing a TTL is a business question first.** Ask how long an old value may be shown, and what it costs when it is. A shorter TTL gives fresher answers and sends more reads to the database. A longer one does the opposite.
- **Every app process may have its own cache.** A process is one running program. A copy kept inside its memory is invisible to the others. Two shoppers served by different processes can then see different prices at the same moment. Chapter 11 moves the copy to a shared server.

## 6. Knowledge Check

1. Suppose the 7 s visit reset the deadline but the 11 s visit vanished. Which price would a visit at 12 s receive?
2. If every lookup missed, how would the mean compare with a direct origin read under the second cost model?
3. Give one field that must distinguish two public cards and one field that would needlessly reduce reuse.

## 7. Micro-exercise

Replay the table with a fixed 6 s TTL and one additional visit at 8 s, placed before the 11 s visit. Mark each source, returned price, deadline and whether the price is current. Calculate the hit ratio using only lookups.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will check the expiry boundary, the denominator and which price the shopper can safely treat as a final charge. Correct any timeline that silently extends a fixed deadline.
