---
sidebar_label: "05 · The price of a faster read"
mdx:
  format: md
---

# Lesson 05 — Every faster read is paid by a write

> **Chapter 13** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

After the success of the last weeks, every slow page got its own index. The `products` table now has nine. Reads are fast. Then a sale begins. Stock counts change 1,500 times per second and the disk cannot keep up with writing. The page that shows "4,212 reviews" is also slow, because it counts the reviews of the product on every view.

One engineer wants to delete indexes. Another wants to store the number of reviews in the product row. Both are asking the same question: who should do the work, the reader or the writer?

Every design in this Lesson is an answer to that question. An index makes writers do a little extra so that readers can skip most of the table. A stored count makes writers add one so that readers need not count.

## 2. Why a copy is never free

An index is a sorted copy of some columns. A stored count is a copy of an answer. Each one makes a read cheaper because some work was done earlier. That work happens during writes, and it happens every time, whether or not anyone reads the result.

**Write amplification** is the ratio between what you asked to change and what the storage has to write.

A small example: you change one number, the stock of a mug. The database writes a new copy of the row, and perhaps a new entry in each of several indexes. You asked for one change and it made several writes.

## 3. Two kinds of copy

**Copies the database maintains.** An index is updated in the same transaction as the row, so it never disagrees with the table. Remember from Chapter 12 that PostgreSQL writes a new row version for an update. That new version has a new position. Normally every index then needs a new entry, including indexes on columns that did not change.

An index entry points to a position, so a row that has moved needs to be findable from its new position. That is why an update can cost an entry in every index, although only one column changed.

There is a shortcut, a **heap-only tuple** update, or HOT. A tuple is a row version. PostgreSQL can skip all index entries when both conditions hold:

1. No indexed column changed.
2. The new version fits on the same heap page as the old one.

A table can reserve space for this with a setting called `fillfactor`. With 90, pages are filled to 90% at first. The price is a table that is about 11% (one ninth) larger.

**Where one ninth comes from.** At 90% full, the same rows need `100 / 90`, about 1.11 times as many pages.

**Copies you maintain.** Storing a fact again to avoid work when reading is **denormalization**. A `review_count` in the product row is an example. The database does not know that it should match the reviews. Someone must update it, and it can drift away from the truth.

Three common ways to keep it in step:

| Method | Freshness | Main cost |
| --- | --- | --- |
| Change it in the same transaction as the review | Always equal | All reviews of one product compete for one row |
| Collect changes and apply them in groups through a background job | Seconds behind | A lost or repeated job makes it wrong |
| Recalculate it on a schedule | Minutes or hours behind | Reads all the source data again |

A **background job** is a program that runs on its own, with no shopper waiting for it. **Drift** means the stored copy and the true answer have come to differ.

A job that adds up 10 seconds of reviews writes the row once, however many reviews arrived.

For a product with 50 reviews a second, that is one write every 10 seconds in place of 500 writes. The price is a number that can be up to 10 seconds old, or older if the job is late.

## 4. Count both sides

**Theoretical estimate** with synthetic numbers. `products` has 9 indexes. Stock changes 1,500 times per second. One of the nine indexes is on the stock column.

| Situation | Heap versions per second | Index entries per second | Total |
| --- | --- | --- | --- |
| Nine indexes, one of them on stock | 1,500 | 1,500 × 9 = 13,500 | 15,000 |
| Index on stock removed, every update stays on its page | 1,500 | 0 | 1,500 |
| Index on stock removed, 60% stay on their page | 1,500 | 600 × 8 = 4,800 | 6,300 |

**The third row, step by step.** 60% of the 1,500 updates, 900 of them, stay on their page and need no index entry. The other 600 need a new entry in each of the remaining 8 indexes: `600 × 8 = 4,800`. Add the 1,500 row versions to get 6,300.

Removing one index cut far more than one ninth of the work, because it was the one that blocked the shortcut for all the others. The count ignores the log that PostgreSQL writes for safety, which also grows with every index entry.

![Bar chart of writes each second. With nine indexes there are 1,500 heap versions and 13,500 index entries, 15,000 in total. Without the stock index and with every update on its page there are 1,500. With 60 percent on their page there are 6,300.](../figures/13-05-writes.svg "Theoretical estimate. Blue is the row itself, orange is index entries. The row costs the same in all three.")

Now the reviews. The product page is viewed 800 times per second and a product has 500 reviews on average. New reviews arrive twice per second.

- Counting on every view: 800 × 500 = 400,000 index entries read per second.
- Stored count: 800 product rows, which the page reads anyway, and 2 extra updates per second.

On average the stored count wins clearly. Now look at one product that is on television and gets 300 reviews per second. With the first method, 300 transactions per second want the same row, and each must wait until the one before it commits. If a transaction holds the row for 5 ms, at most 200 can pass per second. A design that is fine on average fails at one row.

## 5. Trade-offs and misconceptions

"Unused indexes are harmless." They take space and memory, and they slow every write. Before you drop one, check that it does not protect a `UNIQUE` rule, that no monthly job needs it, and that it is also unused on the other copies of the database.

"Denormalization means bad design." It is a trade with written terms: the source of truth, the allowed age of the copy, and the way to repair it. Without those terms it is a bug that has not happened yet.

"Normalized first" is still good advice. An index is often enough, and the database keeps it correct for you. Store a copied fact when you have a measured read that an index cannot make cheap enough.

**How to review an index list.** For each index, name the query or rule it serves. One that serves nothing is a candidate to drop, after the checks above. For one that exists only for a rare report, compare what it costs on every write with what it saves that report.

## 6. Knowledge Check

1. In the table, the stock index is needed after all, for a report that runs once per night. What does keeping it cost per second, and what could you offer the report instead?
2. The stored review count uses the second method, a background job. A job runs twice. Describe what the page shows, and one way to detect the error and repair it.
3. The product on television needs a count. The page may be 30 seconds behind. Choose a method, and use the numbers from section 4 to show that it survives 300 reviews per second.
4. A team sets `fillfactor` to 50 "to be safe". Name one thing that gets better and one that gets worse, and say how a full scan is affected.

## 7. Micro-exercise

Choose an app that shows a number next to a name, such as unread messages or likes. Write down who does the counting work if the number is not stored, and who does it if it is. Estimate both rates with numbers you invent, and label them as invented. Then say how wrong the number may be before a user complains.

## 8. Feedback and correction

Send your answers and your estimate with READY; the instructor checks that every copy has a source of truth, an allowed age and a repair path, and that you looked at the busiest single row as well as the average.
