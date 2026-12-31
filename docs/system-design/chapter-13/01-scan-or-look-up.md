---
sidebar_label: "01 · Scan or look up"
mdx:
  format: md
---

# Lesson 01 — Read everything or look it up

> **Chapter 13** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

Support searches for an order by the buyer's email. In January the answer came back at once. In June the same search takes four seconds, and during lunch it slows down the whole site. The query has not changed. The table has grown from 60,000 to 1,000,000 orders.

An engineer adds one line to the database and the search is instant again. The next day they add the same kind of line for a monthly report. The report does not get any faster.

## 2. Why a table needs help to find rows

PostgreSQL stores table rows in fixed blocks of 8 KiB called **pages**. This storage area is the **heap**. New rows go wherever there is room, so the heap has no order you can rely on.

When you ask for `email = 'ann@example.com'`, nothing in the heap says where Ann's rows are. The database must look at every row. That is a **full scan**, also called a sequential scan. Its cost follows the size of the table, not the size of the answer.

**KiB** means 1,024 bytes. With rows of about 80 bytes, one 8 KiB page holds about 100 of them. That is the figure section 4 assumes.

An **index** is a second structure that stores chosen column values together with the position of each row. It is like the index at the back of a book. You look up the word, get page numbers, and open only those pages.

The analogy also shows the cost. The publisher had to build the index, it takes pages of its own, and if the book is revised the index must be revised too. A database index is kept up to date on every insert, update and delete.

`CREATE INDEX orders_email ON orders (email);` builds one. Your query stays the same.

## 3. The model: two costs and one ratio

An **entry** in an index is one stored value with the position of one row, something like `ann@example.com -> page 41, row 7`.

Reading through an index has two parts:

1. Find the matching entries in the index. This is a few pages, even for a large table.
2. Open the heap page of each match. If the matches are scattered, nearly every match can need its own page.

A full scan has one part: read every heap page once.

**Selectivity** describes how much of the table a condition matches. This Lesson writes it as a fraction, matching rows divided by all rows. A condition that matches 20 of 1,000,000 rows is very selective. A condition that matches 300,000 of them is not.

For the two searches in section 4: `20 / 1,000,000 = 0.00002`, or 2 rows in every 100,000. `300,000 / 1,000,000 = 0.3`, or 3 rows in every 10.

The model assumes that the matches are spread evenly through the heap. That can be wrong. If you load orders by date, orders from one day sit next to each other, and even many matches live on few pages.

Pages are read from memory or from disk. PostgreSQL keeps recently used pages in memory. The number of pages touched stays a useful measure either way, because it does not depend on how busy your laptop is.

## 4. The same index, two questions

**Theoretical estimate.** The table has 1,000,000 orders with 100 rows per page, so 10,000 heap pages. Assume 3 index pages to find the first match and 250 index entries per page, and that the 20 entries for one email sit on the same index page.

| | Orders of one email | All orders with status "delivered" |
| --- | --- | --- |
| Matching rows | 20 | 300,000 |
| Selectivity | 0.00002 | 0.3 |
| Index pages | 3 | about 1,200 |
| Heap pages through the index | at most 20 | nearly all 10,000 |
| Total through the index | **at most 23** | **about 11,200** |
| Total for a full scan | 10,000 | **10,000** |

**Reading the table.** The scan costs the same for both questions, because it reads every page whatever you ask for. The index cost changes with the answer. For 20 rows it opens at most one heap page each. For 300,000 rows, at 250 entries per index page, it reads `300,000 / 250 = 1,200` index pages, and then nearly every heap page as well.

Why nearly all pages in the second column? A page holds 100 rows, and each row has a 30% chance of matching. The chance that a page has no match at all is 0.7 multiplied by itself 100 times, which is close to zero. So the index saves no heap pages, and its own pages come on top.

![Bar chart of pages read. For one email the index path needs at most 23 pages and a scan 10,000. For all delivered orders the index path needs about 11,200 pages and a scan 10,000.](../figures/13-01-pages.svg "Theoretical estimate. The same kind of index is a huge win for 20 rows and a small loss for 300,000.")

It gets worse. A full scan reads neighbouring pages in order, which disks and operating systems do well. Following an index can jump around the heap. PostgreSQL's default settings treat a page fetched out of order as four times as expensive as one read in sequence. For many matches it can also collect the positions first and then read each heap page once, in order. Lesson 04 shows such a plan.

This is why the database decides for each query. The part that decides is the **planner**. It keeps **statistics**, a summary built from a sample of each table's values, estimates how many rows will match, and picks the plan with the lowest estimated cost.

## 5. Trade-offs and misconceptions

"The database ignores my index, so something is broken." Often the planner is right. For a large share of the table, or for a table of only a few pages, a scan is the cheaper plan.

"Every column in a condition needs an index." An index on `status` costs space and extra work for every write, and it helps only for the rare values. The same column can be selective for one value and not for another: `cancelled` may match 0.1% of the rows while `delivered` matches 30%.

"An index makes the query fast forever." Data changes. If a rare status becomes common, the same index stops paying.

"A scan is always bad." A nightly report that needs most rows should scan. The problem is a scan that reads 1,000,000 rows to return 20, many times per second.

The planner can also be wrong. Its statistics may be old, or two columns may depend on each other in a way it does not know. You will learn to check its estimate against reality in Lesson 04.

**Before adding an index, ask:** which query is slow, how many rows it returns out of how many, how often it runs and how often the table is written. An index earns its place when the query returns a small share of a large table and runs often.

## 6. Knowledge Check

1. The orders table doubles to 2,000,000 rows, and Ann still has 20 orders. Estimate the pages for a scan and for the index path. Which one noticed the growth?
2. Orders arrive in date order and are stored that way. A query asks for one day out of 200, which is 0.5% of the table. How many heap pages do you expect, and which assumption of section 3 no longer holds?
3. The report for "delivered" did not get faster. Your colleague suggests forcing the database to use the index. What would you predict for the number of pages, and why?
4. A table has 40 rows on one page. Is an index on it ever useful for reading? Give the arithmetic.

## 7. Micro-exercise

Take a paper notebook or a chat history you own. Choose one question that an index would answer faster, and one where reading everything is better. For both, estimate how many pages or messages you would open with the index and without it.

## 8. Feedback and correction

Send your answers and both estimates with READY; the instructor checks that each claim rests on a count of pages and a share of rows, and that you treat the planner's choice as something to verify and not as a mistake by default.
