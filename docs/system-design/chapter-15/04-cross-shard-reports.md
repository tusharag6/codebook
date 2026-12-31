---
sidebar_label: "04 · Cross shard reports"
mdx:
  format: md
---

# Lesson 04 — What does one report cost across shards?

> **Chapter 15** · **Phase 1** · **Estimated time**: 25 min

## 1. PulseShop incident

A support agent opens the morning returns report. Counts appear quickly for three groups of sellers. The page keeps spinning. When it finally opens, the agent sees buyer names beside each return. The database team says most of the individual queries finished in under 12 ms. The agent waited more than 80 ms.

Both observations fit the same request. Follow one report from the click to the last piece of information it needs. Which answers can arrive together, and which requests cannot even start yet?

Those two questions decide the response time of any request that touches several machines.

## 2. Why requests cross a placement boundary

PulseShop groups returns by seller. A support agent looking up one seller can supply the seller number and reach one owner. The morning report asks for every return in a region. In this example sellers in that region live on all four shards, and there is no separate regional copy.

**Fan-out** is the number of destinations a request reaches. For the first stage of this report the fan-out is four. One click creates four database requests even if some of them find no matching rows. A reply saying “no returns” is useful evidence. A missing reply leaves the count unknown.

A **region** in this Lesson is a sales area, such as the north of a country. It is not a place where servers stand.

The report needs every shard’s answer before it can claim to be complete. Starting the requests together saves waiting time compared with asking each shard in turn. It still consumes work on four machines. Counting one user request as one database request would understate that work.

The more destinations there are, the more likely one of them is slow at that moment. If each shard is slow 1 time in 100, a request to four shards meets at least one slow shard about 4 times in 100, assuming they are slow independently.

## 3. Match records from different owners

A **cross-shard join** matches related records held by different owners. Imagine a return record containing a return number and a buyer number. The buyer’s name lives with the buyer record somewhere else. To put the name on the report, you need to match the buyer number on the return with the corresponding buyer record.

A join inside one database is done by the database. Across shards, usually your program, or a layer in front of the databases, has to collect both sides and match them.

```text
Return 71 carries buyer 9.     Buyer 9 has name Asha.
Return 72 carries buyer 4.     Buyer 4 has name Arun.
Return 73 carries buyer 9.
```

Three returns here refer to only two distinct buyers. Suppose both buyers are on the same buyer shard, which accepts several numbers in one request. One request can fetch both names. A report that looks up each return separately could send three requests for the same information. The number of output rows alone cannot tell you how many other machines were contacted.

Assume this report collects all the returns before asking for the names. That choice makes the name lookup depend on the last returns reply. A different implementation could ask earlier for names already known. Check which sequence the actual report uses before explaining its delay.

## 4. Follow five requests from one click

**Theoretical estimate.** These are synthetic offsets from the report’s start. All four return requests start at 0 ms. Their durations include travel both ways. One buyer shard holds all the requested names and accepts the whole list at once. Combining the results takes 3 ms. Ignore other work.

| Time | Evidence |
| --- | --- |
| 8 ms | A returns two rows. |
| 9 ms | B returns one row. |
| 11 ms | C returns no rows. |
| 70 ms | D returns three rows. The name lookup starts. |
| 84 ms | The buyer shard replies after 14 ms. |
| 87 ms | The complete report is ready. |

**Where 87 comes from.** `70` for the slowest of the four requests, which run side by side, then `14` for the names, then `3` to combine: `70 + 14 + 3 = 87`.

At 11 ms the agent has evidence for three returns, but D could still contribute any number. The four initial requests overlap. Their total elapsed wait is 70 ms. The name lookup and final combination then add 14 and 3 ms. The complete report contains six rows and took five database requests.

![Timeline of one report. Shards A, B and C answer within 11 milliseconds. Shard D needs 70. Only then does the name lookup start, and the report is ready at 87.](../figures/15-04-fanout.svg "Theoretical estimate. The slowest of the four sets the start of the next stage.")

Now suppose 20 agents independently run this report in one second with exactly the same distribution and no shared results. The application issues 80 return queries and 20 name queries. The single buyer shard receives a request for every report. The timing of the first report cannot predict how that shard performs under the extra load.

## 5. Trade-offs and misconceptions

A chart labelled “three of four seller groups reported” might help operations. A final payout has a different requirement. If D times out, treating it as an empty result silently changes the meaning of the report. Decide which caller can use incomplete information and how they will recognize it.

Even when every request succeeds, the name might have changed after the return was submitted. Does the report require the buyer’s current name or the one used at purchase? Decide which moment the fields should describe.

Shopify, an online commerce platform, found that some actions depended on every shard. One unavailable shard could affect users elsewhere. Inspect each report’s dependencies before assuming a split isolates failures.

**Ways to make a report cheaper.** Keep a copy of the fields it needs next to each return, or build a separate reporting database that receives changes from all shards. Both make the report quick and make it a little old, so decide how old is acceptable.

## 6. Knowledge Check

1. D now answers in 6 ms. Keeping the same name and combination costs, when does the full report finish? Which reply determines when the next stage starts?
2. Suppose names require two buyer shards. They start together at 70 ms and take 14 and 22 ms. How many requests and how much elapsed time does the complete report require?
3. At 11 ms, how does the evidence about C differ from the evidence about D? Give one misleading statement a report could make then.

## 7. Micro-exercise

Replay the original four return requests one at a time in alphabetical order, with the same durations. Keep the name lookup and combination unchanged. Draw the start and finish of every stage. Compare elapsed time and the number of requests with the original run.

## 8. Feedback and correction

Send your timeline and answers with `READY`. The instructor checks which waits overlap, when the join can begin and what an absent reply means. Revisit any calculation that treats elapsed time and total database work as the same quantity.
