---
sidebar_label: "01 · Modulo churn"
mdx:
  format: md
---

# Lesson 01 — Why did adding a cache server cause misses?

> **Chapter 11** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

PulseShop’s catalog has outgrown the memory of one machine. The team divides the cache between A and B. On Friday it adds an empty server C. Neither old server restarts. A few seconds later, database reads jump. Operators check A and B and find many of the supposedly missing keys still sitting there.

Start with a single question about one lookup. Did the application ask the same machine as before?

## 2. Why the same key needs a repeatable destination

One machine has a fixed amount of memory (Chapter 10). When the useful copies no longer fit, you can use several machines and let each hold a part.

Spread the cache over several servers, and each lookup brings a new question: which server do I ask? Each server is called a **node**. Dividing the keys among them is **partitioning**, also called sharding, and the part on one node is a **shard**. Assume that each key has exactly one **owner**, the node that is asked for its copy. The database still has the final word.

Why not take turns, as a load balancer does with app servers? Because the nodes hold different copies. If five lookups for one product go to five nodes, each of the five may need its own fill. When the key alone decides, one **worker** (one of the app processes that look things up) finds the copy that another worker stored.

This works only if all workers use the same **membership**, the list of nodes that take part now. If the rule uses positions in that list, the order must match too. A worker with yesterday’s list asks yesterday’s owner, and no error tells you so.

**Partitioning is not replication.** Partitioning gives each node different keys, so the total room grows. **Replication** keeps copies of the same keys on several nodes, so that one can stand in for another. This Lesson only partitions: if node B stops, B's copies are gone.

## 3. Route by remainder and define what moves

A **hash function** turns a key into a repeatable number: the same text always gives the same number, and different texts usually give numbers that look scattered. So every worker can work out the owner by itself, with no central list of which key lives where. Use nonnegative whole numbers in this example. **Modulo**, written `%` here, gives the remainder after whole-number division. For example, `17 % 3 = 2` because five groups of three leave two. With three servers numbered from zero, the remainder always selects an available index.

In the simple placement rule `hash(key) % N`, `N` is the number of nodes. Assign index 0 to A and index 1 to B. When C joins, keep both old indices and give C index 2. The hash for each product stays exactly the same. The divisor changes for every product.

**Key churn** here is the fraction of a fixed set of distinct keys whose physical owner changes between two membership views. Count each key once. If a popular product has a million reads, it still contributes one key. Separately count the fraction of requests affected and the number of bytes associated with changed owners.

## 4. Compare two servers with three

**Theoretical estimate.** Six synthetic keys have hash values 0 through 5. All are present at their old owners. Assume no copying during the change and no other stored copies.

| Hash | Old index, modulo 2 | New index, modulo 3 | Change |
| --- | --- | --- | --- |
| 0 | A | A | Same |
| 1 | B | B | Same |
| 2 | A | C | A to C |
| 3 | B | A | B to A |
| 4 | A | B | A to B |
| 5 | B | C | B to C |

Four of six keys change owner, about 66.7%. Only two move to C. The others change between existing servers. These are routing changes. No network transfer is implied. The first request that reaches a new owner without a copy misses, even if the old owner still holds one. A later request can hit after a successful fill.

![Six keys with hashes 0 to 5. With two servers the owners are A B A B A B. With three they are A B C A B C. Hashes 2, 3, 4 and 5 change owner.](../figures/11-01-churn.svg "Orange keys changed owner. Not all of them went to the new server.")

The six-row pattern repeats for consecutive hashes because adding six leaves both remainders unchanged. A population spread evenly across those six possibilities will approach these fractions. A small set of real product names can land unevenly. If nearly every lookup is for key 0, the impact on actual reads can be small despite the high key churn.

**What a changed owner costs.** The app asks the new owner, gets a miss, reads the database and fills the new owner. The old copy stays on the old server, unused, until it expires or is evicted. So for a while memory holds both.

## 5. Trade-offs and misconceptions

- **Fewer keys later, more misses now.** In the end a new node takes work from the others. Until it has filled up, the database pays. Plan for that peak, not only for the final balance.
- **Moved does not have to mean missed.** If you copy an entry to its new owner first, the first lookup there is a hit.
- **Several requests can miss at once.** All that arrive before the first fill has finished go to the database. Lesson 03 looks at this.
- **A returning node can hold old copies.** Its data looks usable and may be out of date. The rule that places keys says nothing about that. Decide how a returning node becomes safe, for example by starting empty.
- **Losing a server has the same effect.** With the remainder rule, going from three servers to two also changes the divisor, so keys move even between the two survivors.
- **Why not keep a table of every key's owner?** It works, but the table has to be stored, updated and shared by all workers, and it grows with the number of keys. A rule that calculates the owner needs only the list of nodes.

## 6. Knowledge Check

1. Suppose C is preloaded with both assigned items while A and B keep their old contents. Which first requests would still miss?
2. If workers use lists A B C and B A C, what happens to a key with hash 6?
3. What measurements could distinguish high key churn from high request impact?

## 7. Micro-exercise

**Optional.** Experiment 1 counts the same kind of change with your own code. Add D after C and use the twelve hashes 0 through 11. Draw the old and new owners. Count keys moving to D separately from keys changing between earlier owners. Then give hash 1 one hundred requests and every other hash one request. Calculate the affected request fraction.

## 8. Feedback and correction

Send your answers with `READY`, and your table if you drew one. The instructor will check that your denominator matches your unit and that you distinguish a changed destination, a cache miss and an actual data transfer.
