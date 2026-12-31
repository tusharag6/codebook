---
sidebar_label: "03 · Column order in an index"
mdx:
  format: md
---

# Lesson 03 — Column order decides what you can skip

> **Chapter 13** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

The "my orders" page lists one buyer's orders from the last 30 days. The team created an index on `(placed_at, buyer)`, because both columns appear in the query. The database uses the index. The page is still slow.

A colleague creates another index with the same two columns in the other order. The page becomes fast. Nobody can explain why the first index was used and did not help.

Both indexes contain exactly the same information. Only the order of the entries differs, and order decides how many of them must be read.

## 2. Why two columns are not a set

An index on several columns is a **composite index**. Its entries are sorted by the first column. Only entries with the same first value are sorted by the second one, and so on. A paper phone book works like this: by last name, then by first name.

Written out, an index on `(buyer, placed_at)` keeps entries in this order:

```text
(ann, 2 June)  (ann, 9 June)  (bo, 1 June)  (bo, 30 June)  (cy, 3 June)
```

All of one buyer's entries are side by side. The dates are only in order within one buyer.

Finding "Khan, Mia" is easy. Finding everyone called Mia means reading the whole book, because the Mias are scattered across all last names. The book contains both columns. Its order serves only one of the two questions.

## 3. The rule: equal first, then one range

Entries that sit next to each other can be read in one short walk. So ask: with this column order, are all my matches next to each other?

The **walk** is the stretch of neighbouring index entries the database reads from the first possible match to the last. A shorter walk means fewer entries and fewer pages.

A practical rule for B-trees follows from that:

1. Put the columns that you compare with **equals** first.
2. Then put **one** column that you use as a **range** or for **sorting**.
3. Columns after a range column cannot shorten the walk. The database can still check them inside the index, which saves trips to the heap, but it reads those entries.

Why does the range end it? Inside `placed_at >= 1 June`, each moment has its own little group of buyers. The buyers are sorted within each moment, not across the whole range.

One index can serve several questions if they share the first columns. An index on `(buyer, placed_at)` also serves "all orders of this buyer". It cannot jump to the matches for "all orders since 1 June", because that question does not name a buyer.

The rule describes PostgreSQL 17, which this Chapter uses. Version 18 can sometimes skip through the different values of a missing first column, which helps when there are few of them. The planner compares costs in any version, so treat the rule as a prediction that you then check.

## 4. Count the entries read

Here are 8 entries under both orders. The question: buyer `cy`, placed after day 4.

![The same eight entries in two orders. Sorted by buyer and then day, the three matches are the last three entries. Sorted by day and then buyer, the walk reads five entries and two of them belong to other buyers.](../figures/13-03-order.svg "Blue entries match. Orange entries are read and thrown away. Grey entries are never touched.")

The matches on the left form one block. On the right they are mixed with other buyers.

**Theoretical estimate** at full size. There are 1,000,000 orders over 365 days, spread evenly. This buyer has 480 of them.

| Index | Entries read for the last 30 days | Matches |
| --- | --- | --- |
| `(buyer, placed_at)` | 480 × 30 ÷ 365 ≈ 39 | 39 |
| `(placed_at, buyer)` | 1,000,000 × 30 ÷ 365 ≈ 82,000 | 39 |

**The two calculations.** The first index goes straight to this buyer and then takes only the last 30 of 365 days, so it reads about a twelfth of 480 entries. The second index goes to the first day of the period and must then read every order by everybody since then, to keep the few that belong to this buyer.

Both plans would mention an index. One reads about 2,000 times more entries. At 200 entries per page that is about 411 index pages instead of 1 or 2.

The order also matters for sorting. If the page shows this buyer's newest orders first with `ORDER BY placed_at DESC LIMIT 10`, the first index already holds them in that order. The database walks backwards through ten entries and stops. With only an index on `buyer`, it must fetch all 480 orders, sort them, and throw 470 away.

## 5. Trade-offs and misconceptions

"Put the most selective column first." This advice is repeated often and is wrong as a general rule. If both columns are compared with equals, the matches form one block in either order, and the walk has the same length. Choose the order that also serves your other queries.

"Two single-column indexes are as good as one composite index." PostgreSQL can combine two indexes by collecting the positions from each and keeping those in both. It must still read all entries for each condition, and the result is no longer sorted. Sometimes that is good enough and saves a third index.

"One wide index with every column covers everything." Columns after the first range help little, and each one makes entries larger, so fewer fit on a page. Every write that touches any of those columns has more work.

An index can hold extra columns so that a query never visits the heap, called an **index-only scan**. PostgreSQL must still know that the rows are visible to you. For each heap page it keeps a mark in the **visibility map** that says "everyone can see every row here". Only `VACUUM`, PostgreSQL's cleanup job, sets the mark, and any change to the page removes it. Without the mark the scan visits the heap page anyway, even for new rows that nobody has changed.

**A method for choosing.** Write the query. List the columns compared with equals, then the one used as a range or for sorting. Put them in that order. Then check the other common queries: could the same index serve one of them if two equals columns swapped places? Finally, confirm with the query plan, which the next Lesson teaches.

## 6. Knowledge Check

1. In the small example, count the entries read by each index for the question "every buyer, after day 4". Which order wins now?
2. A page lists one courier's failed deliveries, newest first, 20 per page. The conditions are courier and result, both with equals. Give two column orders that work equally well for this page, and a second question that would make you prefer one of them.
3. An index exists on `(country, city, street)`. For each of these, say how much of the index order helps: country and city, city alone, country and street.
4. The first index at PulseShop was used by the database. Why was "it uses an index" the wrong thing to check?

## 7. Micro-exercise

Write ten entries for train departures with station, platform and time. Sort them by hand for an index that serves "next five departures from one station". Mark the block you would read. Then name a real question about the same trains that this order does not serve.

## 8. Feedback and correction

Send your answers and your sorted entries with READY; the instructor looks for one unbroken block of matches and asks you to count the entries that are read without being returned.
