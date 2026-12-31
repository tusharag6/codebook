---
sidebar_label: "04 · Read a query plan"
mdx:
  format: md
---

# Lesson 04 — Read what the database really did

> **Chapter 13** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

The help desk page shows the five oldest tickets of one topic. It feels slow. A developer adds an index on `topic`, reloads the page, and it answers in 1 ms instead of 7. They close the task.

At peak time the page is slow again. The developer measured one quiet moment and never looked at the work behind the number. This Lesson shows what they would have seen.

## 2. Why time alone misleads

Time depends on what else the computer is doing and on what is already in memory. The work, counted in rows and pages, is much steadier.

A **query plan** is the list of steps the database chose. `EXPLAIN` shows the plan with estimates and does not run the query. `EXPLAIN (ANALYZE, BUFFERS)` runs the query for real and adds what happened. Because it really runs, an `UPDATE` or `DELETE` changes data. Put it between `BEGIN` and `ROLLBACK`.

Use plain `EXPLAIN` when running the query would be slow or would change data. Use `ANALYZE` when you need to know whether the guesses were right.

**Indented** lines in a plan are inputs. Read a plan from the inside out: the deepest step produces rows, the step above uses them, and the top line is what comes back to you.

## 3. How to read a plan

A **child** of a step is one of the steps indented beneath it. A **bitmap** is a compact list of which pages hold matches.

A plan is a tree. The most indented steps run first and hand their rows to the step above. The steps you will meet most often:

| Step | Meaning |
| --- | --- |
| Seq Scan | Reads every page of the table |
| Index Scan | Walks an index and visits the heap for each match, in index order |
| Index Only Scan | Answers from the index, visiting the heap only when needed |
| Bitmap Index Scan with Bitmap Heap Scan | Collects matching positions first, then visits each heap page once in heap order. Index order is lost |
| Sort | Sorts its input |
| Nested Loop | Runs its second child once for each row of the first |

For each step, check four things:

1. **Estimated rows against actual rows.** `cost=… rows=1028` is the guess. `actual … rows=1000` is the truth. A guess that is wrong by 100 times can lead to a poor plan.
2. **Rows read and thrown away.** Look at `Rows Removed by Filter`.
3. **Pages.** `Buffers: shared hit` came from PostgreSQL's memory. `read` had to be fetched from outside it. A step's number includes the steps below it.
4. **Loops.** Rows and time are averages per loop. With `rows=1 loops=40`, the step produced about 40 rows. Buffers are already totals. They count accesses, so a page that is read twice counts twice.

`cost` is a unit made up by the planner for comparing plans. It is not milliseconds.

**A first pass over any plan.** Find the deepest step. Ask what it reads, how many rows it produces and how many it throws away. Then move up one step at a time. The step where a large number of rows shrinks to a small one is usually where the work is wasted.

## 4. The help desk before and after

**Measured result** from PostgreSQL 17 on one laptop, with 50,000 synthetic tickets in 1,000 pages. Some lines are left out. The words of the query come back as steps:

```sql
SELECT * FROM tickets
WHERE topic = 'topic-7'   -- becomes Filter or Index Cond
ORDER BY opened_at        -- becomes Sort
LIMIT 5;                  -- becomes Limit
```

In words: of all tickets with this topic, give me the five that were opened first. `ORDER BY` sorts, and `LIMIT 5` keeps only five.

Before the index:

```text
Limit  (actual time=6.859..6.862 rows=5 loops=1)
  ->  Sort  (actual time=6.858..6.859 rows=5 loops=1)
        Sort Key: opened_at
        ->  Seq Scan on tickets  (cost=0.00..1625.00 rows=1028) (actual rows=1000 loops=1)
              Filter: (topic = 'topic-7'::text)
              Rows Removed by Filter: 49000
              Buffers: shared hit=1000
Execution Time: 6.893 ms
```

After `CREATE INDEX tickets_topic ON tickets (topic)`:

```text
Limit  (actual time=1.122..1.124 rows=5 loops=1)
  ->  Sort  (actual time=1.121..1.123 rows=5 loops=1)
        Sort Key: opened_at
        ->  Bitmap Heap Scan on tickets  (actual rows=1000 loops=1)
              Heap Blocks: exact=1000
              Buffers: shared hit=1003
              ->  Bitmap Index Scan on tickets_topic  (actual rows=1000 loops=1)
                    Index Cond: (topic = 'topic-7'::text)
Execution Time: 1.380 ms
```

Read the pages. Before: 1,000. After: 1,003. The page needs five tickets, and the database still opens the entire table, because each of the 1,000 heap pages holds exactly one ticket of this topic.

**Line by line, the second plan.** The bitmap index scan walks `tickets_topic` and collects the positions of 1,000 tickets. The bitmap heap scan opens each page on that list. `Heap Blocks: exact=1000` says there are 1,000 of them. The extra 3 buffers are index pages. The sort then orders 1,000 rows and the limit keeps five.

![Heap pages with 50 tickets each. Every page holds exactly one ticket of topic 7, so an index that lists the 1,000 tickets still leads to all 1,000 pages.](../figures/13-04-one-each.svg "The index knows which 1,000 tickets match. They sit on 1,000 different pages, so every page is still opened.")

Time fell because all pages were in memory, and comparing 1,000 rows is cheaper than comparing 50,000. When those pages are not in memory, 1,003 of them must be fetched, and most of the gain disappears. The plan warned about this. The stopwatch did not.

Two clues point to a better design. A `Sort` receives 1,000 rows and gives back 5. And the condition on `topic` was used, but the order by `opened_at` was not.

## 5. Trade-offs and misconceptions

"Index in the plan means good, Seq Scan means bad." The example uses an index and touches more pages than the scan.

"It was fast on my computer." A development table of 200 rows fits on a few pages, so a scan is the right plan there. Test with a realistic number of rows and a realistic spread of values.

"One run is enough." The first run may read from disk and the second from memory. Compare pages first. If you must compare times, repeat the measurement and note what was in memory.

`ANALYZE` in `EXPLAIN` also adds the cost of measuring each step. And the separate command `ANALYZE tablename` is something else: it refreshes the planner's statistics. Run it after a bulk load, because the estimates may still describe the old table.

You cannot run every query by hand. PostgreSQL has an extension, `pg_stat_statements`, that adds up calls, time and pages per query. A query of 5 ms that runs 2,000 times per second deserves attention before a report of 5 seconds that runs once a day.

**Write down the before state.** Save the old plan before you change anything. Without it you cannot say what improved, by how much or whether the planner even uses what you added.

## 6. Knowledge Check

1. The topic had 1,028 estimated and 1,000 actual rows. Suppose the estimate had been 3. Would the planner find an index more or less attractive, and why?
2. A step shows `actual time=0.002..0.002 rows=3 loops=50` and `Buffers: shared hit=200`. About how many rows did it produce in total, and what is the average number of buffer accesses per loop?
3. Propose an index for the help desk page. Predict which steps disappear from the plan and about how many heap pages remain.
4. A colleague wants to run `EXPLAIN ANALYZE DELETE FROM tickets WHERE topic = 'topic-7'` in production "just to see the plan". What do you say, and what do you offer instead?

## 7. Micro-exercise

Redraw the second plan as a tree with an arrow for each step. Write the number of rows on every arrow. Circle the step where the most rows are thrown away. Then explain the slow peak hour to the developer in one sentence, without using the word index.

## 8. Feedback and correction

Send your answers and your tree with READY; the instructor checks that you read from the innermost step outwards, that you separate estimates from measurements, and that your conclusion rests on rows and pages before time.
