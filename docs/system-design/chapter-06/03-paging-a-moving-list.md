---
sidebar_label: "03 · Paging a moving list"
mdx:
  format: md
---

# Lesson 03 — Turning pages while the list moves

> **Chapter 06** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

A partner copies PulseShop's orders every night, 100 at a time. During a sale its report counts some orders twice, and one large order is missing. The request for page 900 also takes seconds, while page 1 is instant. The partner's code has no bug. It asked for page 1, then page 2, then page 3.

## 2. Why is "the next page" ambiguous?

Think of reading a long chat on your phone. It loads a screenful, then more as you scroll. Meanwhile new messages keep arriving.

Returning two million orders in one response would take too long and fill memory at both ends. So a list is split into pieces, which is called **pagination**. A caller reads one page, thinks for a moment and asks for the next.

The list does not wait. Orders arrive and disappear between two requests. "The next page" can therefore mean two things: the next positions in the list as it is now, or the rows after the ones I have already seen. On a list that never changes they are the same.

## 3. Two ways to say "next"

Both need a fixed sort order. Without one, the database may return rows in a different order each time.

**Offset** says how many rows to skip.

```text
GET /v1/orders?offset=200&limit=100      skip 200 rows, return 100
```

A person can jump straight to page 7. The database still has to produce the skipped rows in order before it throws them away, so deep pages cost more. The position is only a count. Rows added or removed in front of it move everything.

**Cursor** says where you stopped. Each response carries a marker for its last row, and the next request sends that marker back.

```text
GET /v1/orders?limit=100                 {"orders":[...], "next":"eyJ0IjoxNzAwLCJpZCI6OH0="}
GET /v1/orders?limit=100&after=eyJ0IjoxNzAwLCJpZCI6OH0=
```

If the database has an **index** on the sort order, a sorted structure in which it can look up a position quickly, reading starts near that place. The cost no longer grows with depth. You lose the page number, and usually the total count.

The marker must name a single place. Suppose orders sort by creation time and two share 12:00:05. "After 12:00:05" could skip one of them. Add a unique value, such as the order number, and compare both.

Callers should treat the marker as a meaningless string. That is called an **opaque** cursor, and it lets you change what is inside. The marker above is **base64**, a way of writing data as letters and digits, of `{"t":1700,"id":8}`. Encoding it does not hide or protect it. Check it like any other input.

### Offset and cursor, as a book

**Offset** is "skip 200 lines, then read 100". **Cursor** is a bookmark: "carry on after this sentence". If someone adds a paragraph to the front of the book, the line count now points somewhere else. The bookmark still sits beside the same sentence.

An index is like the index at the back of a book: it lets you find an entry without reading every page.

## 4. The same walk, twice

**Illustrative trace.** Newest first, page size 3. Orders are numbered by creation. After page 1 is read, orders 11 and 12 arrive.

![The list first holds orders 10 to 5 and page 1 returns 10, 9 and 8. Then orders 12 and 11 arrive in front. Offset 3 now returns 9, 8 and 7, so 9 and 8 are repeated. A cursor after 8 returns 7, 6 and 5, with no repeat and no gap.](../figures/06-03-moving-list.svg "Two new orders push everything two places to the right. The offset counts places, the cursor remembers a row.")

Now suppose order 10 had been deleted instead. Offset 3 would start at 6. Order 7 would never appear, and nobody would get an error. That is the missing large order.

**Theoretical estimate.** At page 900 with 100 rows each, offset asks the database to step over 89,900 rows to return 100. This counts rows only. Real time depends on indexes, memory and row size, and must be measured.

**Where the model breaks.** A cursor is not a frozen copy of the list. This walk never shows 11 and 12, because they arrived in front of it. If the sort uses a value that changes, such as the last update, a row can jump across the marker. It is then seen twice or not at all. A sync job should match rows by order number, so that receiving one twice does no harm.

Follow the offset walk by hand:

```text
page 1, newest first:        10  9  8            (offset 0, take 3)
orders 11 and 12 arrive
list is now:                 12 11 10  9  8  7 ...
page 2: skip 3 (12 11 10):    9  8  7
```

Orders 9 and 8 were already on page 1. The cursor walk asks "what comes after order 8?" and gets 7, 6, 5.

## 5. Trade-offs and misconceptions

| | Offset | Cursor |
| --- | --- | --- |
| Jump to page 7 | Yes | No |
| Cost of a deep page | Grows with depth | Stays about the same, given a matching index |
| Rows added or removed in front | Repeats or gaps | No effect |
| Several pages at the same time | Possible | Each page needs the marker from the one before |

Offset suits a small, slow list that people browse. A cursor suits a large or busy list that a program walks to the end.

- **"Cursors are always better" ignores the user.** An admin screen with 300 rows and page numbers is fine with offset.
- **A page size needs a ceiling.** Without one, a single caller can ask for everything at once. Enforce it on the server.
- **An empty page is not always the end.** If you filter rows after reading them, a page can be empty while more remain. Say in the contract how a caller recognises the end, for example by a missing `next`.
- **A total count is not free.** Counting millions of matching rows can cost more than the page. Return it only if somebody needs it.

## 6. Knowledge Check

1. In the trace, a customer deletes orders 9 and 8 after page 1 is read, and no order arrives. What does each method return next? Which orders does one of them lose?
2. Products are sorted from cheap to expensive. A partner has read up to ₹500. A product then drops from ₹900 to ₹300. What does the cursor walk do with it, and which sort order would avoid the problem?
3. A partner owns 3,000 orders. Pages hold 100, and each request takes 40 ms. How long does a cursor walk take at the least? Which method would allow a faster one, and at what risk?

## 7. Micro-exercise

Design the request and response for "all orders changed since my last sync". State the sort order, the tie-breaker, the page limit and what the partner does when it receives an order it already has. Name one situation in which your design still misses or repeats a row.

## 8. Feedback and correction

Send your design and answers with `READY`. The instructor will change one row between two of your pages and ask what the partner sees. Correct the design if the answer depends on nobody writing during the walk.
