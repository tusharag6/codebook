---
mdx:
  format: md
---

# Lesson 05 — What should a shopper see when Redis stops?

> **Chapter 11** · **Phase 1** · **Estimated time**: 20 min

## 1. PulseShop incident

A maintenance restart stops the cache server. The application’s miss counter falls to zero, yet catalog errors rise. The team suggests sending every request to the database until the cache returns.

What did the application actually observe, and how many extra reads can the database take?

## 2. Why does a failure need its own counter?

A lookup can end in three ways. Redis returns a value. Redis answers that the key is missing. Or no usable answer arrives at all. In the third case you know nothing about the key.

If your code counts the third case as a miss, the miss counter lies. If it counts nowhere, the graph looks calm during an outage. Keep three counters: hits, confirmed misses and failed lookups. Count requests deliberately sent around the cache separately too.

## 3. Choose the fallback before you need it

A **fallback** is what you do when the preferred way fails. For a public description there are four.

| Fallback | Shopper sees | Limit |
| --- | --- | --- |
| Read the database | The text, a little later | The database has a fixed budget |
| Leave the text out | A page without the description | Only for parts the page can do without |
| Show an older copy | Older text | Another copy must exist, and its age must be allowed |
| Refuse | A clear error | Keeps the rest of the shop alive |

A failed lookup also takes time. The database gets only what is left before the caller’s deadline. Pick the fallback for each field before an outage starts, not while alarms are ringing. For a public description, leaving the text out keeps the product price and buy button usable.

## 4. Two budgets

**Theoretical estimate, load.** In one second there are 2,000 public reads. Normally 1,900 hit and 100 miss, and each miss is one database read. The database can give public reads 350 per second, because checkout needs the rest. When Redis stops, all 2,000 go to the database.

```text
demand 2,000 - budget 350 = 1,650 reads per second too many
```

A waiting room for 330 requests is full after 330 / 1,650 = 0.2 s. Waiting does not solve this. Most of these requests need another fallback.

![Bar chart of database reads each second. Normally 100. With Redis stopped, 2,000. The budget is 350.](../figures/11-05-load.svg "Theoretical estimate. Right of the dashed line are 1,650 reads each second that the database cannot give.")

**Theoretical estimate, time.** One request has 180 ms left before its caller stops waiting.

| Step | Time used | Left |
| --- | --- | --- |
| Failed cache lookup | 70 ms | 110 ms |
| Kept back for sending the reply | 30 ms | 80 ms |
| Normal database read | 40 ms | 40 ms |

Trying Redis a second time would spend another 70 ms and leave only 10 ms for the database. The page would then fail because of an optional copy.

![Two timelines of 180 milliseconds. After one failed lookup of 70 there is room for a database read of 40, a spare 40 and the reply of 30. After two failed lookups only 10 milliseconds are left before the reply.](../figures/11-05-time.svg "Theoretical estimate. In the second row the database read needs 40 ms and finds the thin blue strip, 10 ms wide.")

## 5. Trade-offs and misconceptions

- **Stopped is the easy case.** A stopped server refuses quickly. A connection that stays open and never answers costs your full timeout every time.
- **The client may wait for you.** Some libraries reconnect or hold commands back while they are disconnected. Check the settings. Our lab turns both off, so a failure shows at once.
- **An empty cache is still a problem.** When Redis returns it holds nothing. Let traffic back in step by step while it fills, or the database takes the same cold surge all over again.

## 6. Knowledge Check

1. In one second 1,700 lookups hit, 100 miss and 200 fail. Every miss and every failure goes to the database. How many reads is that, and do they fit the budget of 350?
2. The cache lookup now takes 120 ms to fail instead of 70 ms. Use the time budget above. Is a normal database read still possible? What would you change first?
3. During the outage the miss counter shows zero. What does that tell you about the database load?

## 7. Micro-exercise

Keep 2,000 reads per second and lower the database budget to 200. Plan one second of the outage. Give the number of requests that read the database, that go without the description and that are refused. The three numbers must add up to 2,000. Then name the signal that tells you that normal service may return.

## 8. Feedback and correction

Send your plan and answers with `READY`. The instructor will check that misses and failures are counted apart and that every request is accounted for. This is the last assessment before the Learn-First Gate.
