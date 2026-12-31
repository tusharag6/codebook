---
sidebar_label: "02 · How a b tree finds rows"
mdx:
  format: md
---

# Lesson 02 — How a B-tree finds a row

> **Chapter 13** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

PulseShop keeps gift card codes in memory in a JavaScript `Map`. Finding one code among 8 million is instant. The fraud team then asks for "all codes created between 14:00 and 14:05" and for "the ten codes with the highest balance". The `Map` cannot help. The team loops over 8 million entries for each question.

The lookup structure was built for one kind of question: is this exact key present?

## 2. Why order is worth paying for

Two families of index answer different questions.

The difference is about what you ask. "Give me this exact code" needs only to find one value. "Give me the codes from five particular minutes" needs values that are near each other to be stored near each other.

A **hash index** turns each value into a number with a fixed calculation, a **hash**, and files the entry under that number. Equal values always land in the same place. Neighbouring values, such as 14:00 and 14:01, land in unrelated places. So a hash index answers "equal to" and nothing else. PostgreSQL's hash index has exactly this limit.

An **ordered index** keeps entries sorted by value. Equal values sit together, and so do neighbours. It can answer "equal to", "between", "greater than" and "in this order, first ten".

A dictionary shows the difference. Because words are sorted, you can open near the right place and you can read all words from "cat" to "cow" in a row. A cloakroom that hands out random numbered pegs finds your own coat quickly, but has no way to list coats in any useful order.

The difficulty is keeping millions of entries sorted while new ones arrive all the time. The usual answer is the **B-tree**. It is the default index type in PostgreSQL and MySQL.

## 3. The model: a tree of pages

A B-tree is made of pages, like the heap. There are two kinds:

- **Leaf pages** hold the sorted entries. Each entry has the value and the position of a row in the heap. Each leaf also knows its left and right neighbour.
- **Inner pages** hold signposts: "values from K onwards are down there". The single page at the top is the **root**.

A **tree** here is pages that point to lower pages, drawn upside down with the root at the top. A **level** is one row of that drawing. Reaching a leaf costs one page per level.

![A B-tree with three levels. The root holds signposts A, H and P. The H signpost leads to an inner page with H, K and M. The K signpost leads to a leaf with ka, ke and ki. The entry ke gives the row's position on heap page 7,214. Leaves are linked to their neighbours.](../figures/13-02-tree.svg "Blue is the walk to “ke”: one choice on each level, then one jump to the heap. The arrows between the leaves let a range continue without going back up.")

To find `ke`, start at the root, choose the signpost, go down, choose again, and arrive at one leaf. To read a range, find the first leaf and then walk to the right through the neighbours until the values are too large.

**The walk in words.** At the root, `ke` comes after `H` and before `P`, so follow `H`. On that page `ke` comes after `K` and before `M`, so follow `K`. The leaf under it holds `ke` and says which heap page has the row.

When a leaf is full and a new entry belongs there, the page **splits** in two, and the parent gets one more signpost. All paths from root to leaf keep the same length.

The model leaves out some details. Other sessions change the tree while you read. Repeated values can be stored in a compact form. The upper pages are used so often that they are nearly always in memory.

## 4. Count the levels

**Theoretical estimate.** Suppose an entry or signpost takes about 40 bytes, so a page of 8,192 bytes holds about 200.

| Levels, including leaves | Entries it can reach |
| --- | --- |
| 1 | 200 |
| 2 | 200 × 200 = 40,000 |
| 3 | 200 × 200 × 200 = 8,000,000 |
| 4 | 1,600,000,000 |

**Why it multiplies.** With 200 signposts, the root leads to 200 pages. Each of those leads to 200 more, so three levels end in `200 × 200` leaves of 200 entries each. Every extra level multiplies the reach by 200 and adds only one page to a lookup.

One exact code among 8 million needs 3 index pages and 1 heap page. With 200 times more codes it needs one page more. This slow growth is called **logarithmic**.

Compare that with a full scan, where 200 times more rows means 200 times more pages. With the tree it means one more page per lookup.

Now the fraud team's range. If 1,000 codes were created in those five minutes, the search goes down 3 pages, and the third one is the first leaf with a match. The matches fill about 1,000 ÷ 200 = 5 leaves in total, so it reads about 4 more. After that it needs the heap rows, up to 1,000 pages if they are scattered, and far fewer if codes created together are stored together.

The last request needs "the ten highest balances". The database starts at the right end of an index on balance and walks left through ten entries. No sorting is needed, because the work was done when the entries were written.

## 5. Trade-offs and misconceptions

"Hash is faster, so use hash for lookups." For a structure in memory you avoid a few steps. In a database, the tree needs only three or four pages, most of them in memory. The difference is often small, and you lose ranges and order. Measure before you give those up.

"An index on a column helps any condition on that column." It helps only if the condition fits the order. Take an index on `email`:

| Condition | Can the order help? |
| --- | --- |
| `email = 'ann@example.com'` | Yes, one place |
| `email LIKE '%@example.com'`, where `%` stands for any text | No, the matches are spread everywhere |
| `lower(email) = 'ann@example.com'` | No, the index is sorted by the original spelling |

For the third case you can build an index on the calculated value itself. PostgreSQL calls it an **expression index**. For prefix searches such as `LIKE 'ann%'`, whether the order helps depends on the sorting rules of the text, so check the plan.

"The tree must be rebalanced every night." It stays balanced through splits. Pages can become half empty over time, which wastes space. Most systems need a rebuild rarely, not on a schedule.

Where new entries land also matters. A rising ID always goes to the rightmost leaf, so the same few pages stay busy. A random ID goes anywhere, so a write may need a page that is not in memory.

**In practice.** You rarely choose the structure by name: `CREATE INDEX` gives you a B-tree. What you choose is which columns, in which order, which is the subject of the next Lesson.

## 6. Knowledge Check

1. With 400 entries per page instead of 200, how many can three levels reach? Would that save a page for a table of 8 million rows? For 50 million?
2. The fraud team asks for codes created between 14:00 and 14:05 with an odd last digit. Which part of the question can the ordered index on creation time narrow down, and what happens to the rest?
3. Explain why a hash index cannot return "the ten highest balances", even though it contains every balance.
4. A phone app shows the 20 newest messages. Describe the walk through a suitable index. How does the number of pages change when the table becomes 200 times larger?

## 7. Micro-exercise

Write 12 short words in sorted order. Group them into four leaves of three, with one root above. Draw the pages you touch to find one word, then the pages for a range of five. Last, add a word that belongs in a full leaf and show the split.

## 8. Feedback and correction

Send your answers and your drawings with READY; the instructor follows your path from the root one page at a time and checks that ranges use neighbouring leaves and that every estimate states its page size.
