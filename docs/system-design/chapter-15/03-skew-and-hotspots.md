---
sidebar_label: "03 · Skew and hotspots"
mdx:
  format: md
---

# Lesson 03 — Why is one shard melting down?

> **Chapter 15** · **Phase 1** · **Estimated time**: 25 min

## 1. PulseShop incident

Every PulseShop seller shard holds 10,000 sellers. The capacity report is green. A popular musician posts a link to one store, and buyers of unrelated items from the same shard start timing out. Three other shards remain quiet.

Both reports are true. One adds up what all the machines could do together. The other looks at the one machine that has to serve this store.

Support reports that the database has plenty of capacity in total. The on-call engineer reports an overload. To reconcile those observations, ask what the capacity report counted and over what interval.

## 2. Why equal storage can conceal unequal work

**Skew** means a distribution is uneven. Name the quantity before calling a distribution skewed. Equal seller counts can hide very different numbers of products per seller. Equal storage in bytes can hide very different numbers of requests. Equal request counts can hide different processing costs.

A **distribution** is how some quantity, such as requests, is spread over the machines.

A **hotspot** is a concentration of activity that puts pressure on a limited resource. A **hot key** is a particular key receiving heavy traffic. A shard can also become hot because many moderately busy keys arrive together. The distinction matters. Moving half the keys may help in one case while doing little in the other. You met hot keys in Chapter 11, where another cached copy could help. Here the machine also owns the data, and another read copy takes no writes off it.

Choose a time window that reflects the failure. A ten-second burst in an otherwise quiet hour can be invisible in requests per hour. Count attempted requests alongside completions. Once the machine is full, successful completions alone can hide growing demand.

For example, 3,600 requests spread over an hour average 1 per second. If 3,000 of them arrived in the same ten seconds, the rate then was 300 per second, and the hourly figure hides it completely.

## 3. Compare a local peak with its baseline

For equal machines one number says a lot: the load of the busiest shard divided by the average load of all shards. This is the **peak-to-mean ratio**.

**Mean** is the ordinary average: add all the loads and divide by the number of shards. **Peak** is the largest of them.

- 1 means that the load is perfectly even.
- 3 means that the busiest shard has three times the average.
- Idle shards count in the average. If you leave them out, the problem looks smaller than it is.
- With no requests at all you would divide zero by zero, so say what your report shows then.

The ratio does not tell you whether anything is overloaded. For that you need the capacity. If the machines differ, compare each load with that machine’s own limit first. A small shard at its limit is more urgent than a big one that is half full.

To find the cause, look at the keys. **Cardinality** is the number of different values, for example 10,000 sellers. **Frequency** is how often one value occurs. High cardinality looks reassuring, because there is much to spread. It does not help when one of the 10,000 sellers gets most of the requests. Look at both for the same period.

## 4. The sale’s first second

**Theoretical estimate.** Synthetic numbers for a single second. Every request costs the same, none is retried, and each machine can complete 400 requests in this second. Assume all requests arrive early enough to use the capacity and there is no old backlog.

| Shard | Ordinary requests | Musician’s store | Total offered |
| --- | ---: | ---: | ---: |
| A | 100 | 0 | 100 |
| B | 100 | 600 | 700 |
| C | 100 | 0 | 100 |
| D | 100 | 0 | 100 |

**Offered** means asked for, whether or not the machine managed to do it.

The four machines receive 1,000 requests, or 250 each on average. B receives 700, giving a ratio of 700 divided by 250, or 2.8. Across the fleet, capacity is 1,600. On B at least 300 requests cannot finish within that second. They might wait or be refused. The table cannot tell which.

![Bar chart of requests in one second. Shards A, C and D get 100 each. Shard B gets 700, of which 600 are for the musician's store. Each machine can finish 400.](../figures/15-03-hot.svg "Theoretical estimate. The orange part belongs to one store, and it is longer than one machine’s limit on its own.")

Now imagine moving the musician’s store to an empty machine with the same capacity. Even there the store alone exceeds capacity by 200 requests. No rearrangement that keeps this key intact on one such machine can make all of those requests finish in the window.

## 5. Trade-offs and misconceptions

- **A finer key can split a store.** Placing by product instead of seller spreads one store over several shards. That helps only if the traffic is not all for one product. It also makes “show me the whole store” more expensive.
- **Sometimes a cache is the better answer.** If most requests read the same public description, reuse the reply. Do not do that for the last unit of stock.
- **Hotspots can move.** With an increasing key, all of today’s rows land in the newest range. A report of stored rows, made at midnight, looks well balanced and shows nothing.
- **Even is not the goal.** An even fleet can be overloaded everywhere. An uneven one can be far below every limit.

**A diagnosis in three steps.** Which machine is at its limit, in which unit and time window? Is its load made of one key or many? Then choose: cache or split a single key, or move some of many keys elsewhere.

## 6. Knowledge Check

1. If demand on every shard doubles, what happens to the ratio and the number of requests B cannot finish?
2. How could a shard with fewer requests consume more CPU time than B?
3. What observation would distinguish one hot product from a store with many equally popular products?

## 7. Micro-exercise

Create two one-second traces for three equal shards with the same total demand and the same busiest-shard count. Make one trace depend on a single hot seller and the other on several sellers. Show whether moving one seller would help in each case.

## 8. Feedback and correction

Submit both traces and your answers with `READY`. The instructor checks the time window, the inclusion of idle machines and the unit of demand. Revise any conclusion about overload that lacks a capacity comparison.
