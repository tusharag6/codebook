---
sidebar_label: "02 · Recency"
mdx:
  format: md
---

# Lesson 02 — Which product did someone use least recently?

> **Chapter 10** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

A reviewer watches PulseShop’s cache fill with three products. The oldest product is a bestseller a shopper just opened. The most recently added product has never been read again. A fourth product arrives. A teammate suggests dropping the oldest, but nobody has said what “oldest” measures.

Before choosing an implementation, write down what a shopper should observe after each operation. Then estimate how the work changes when three entries become thirty thousand.

## 2. Why saving the last use matters

**Recency** tells you how recently an item was used. **Least recently used** (LRU) selects the resident whose most recent qualifying use happened first. The assumption is **temporal locality**, meaning an item used recently is likely to be used again soon. This is a prediction about the workload. A shopper paging through an entire catalog once can defeat it.

Define a qualifying use. In this Lesson a successful lookup, new admission or replacement of an existing value counts. A lookup that misses changes nothing until a fill occurs. Asking how many entries exist changes nothing either. Changing a value to the same text still counts as a write. Other systems can define different rules.

**Why the cache cannot simply keep the right items.** The best item to remove is the one that will be needed furthest in the future. A real cache cannot see the future, so every policy guesses from the past. LRU's guess is that the past few moments resemble the next few.

## 3. Count the work behind each decision

The simplest record is a last-use time beside each resident. To evict, look at all of them and take the earliest. How does that work grow?

Call the number of residents `n`. **Time complexity** describes how the work grows when `n` grows. **O(n)** means that it grows in step with `n`: twice the residents, twice the looks. **O(1)**, or constant time, means that the work stays below a fixed limit, however many residents there are.

| Residents | Looks for one eviction | Looks per second at 100 evictions per second |
| --- | --- | --- |
| 3 | 3 | 300 |
| 30,000 | 30,000 | 3,000,000 |

These are counts, not milliseconds. How long one look takes has to be measured.

**Why growth matters more than speed today.** A method that takes one microsecond per resident is invisible with 3 residents and takes 30 ms with 30,000, for one eviction. A microsecond is one millionth of a second. The number is invented to show the shape.

**Reading the notation.** O(n) says nothing about how fast one step is. It says what happens to the total when `n` changes. A method that does three steps whether there are 3 residents or 30,000 is O(1), even though three steps is more than one.

Asking every resident is therefore an O(n) decision. Lesson 03 shows a structure that keeps an order without asking everyone.

## 4. Reconstruct the order without a clock

**Theoretical estimate.** Use synthetic operations in the order shown. Capacity is three. The third column is a description of observable history, from least to most recent. It places no requirement on memory layout.

| Turn | Operation | History of current residents | Removed |
| --- | --- | --- | --- |
| 1 | Store A | A | None |
| 2 | Store B | A B | None |
| 3 | Store C | A B C | None |
| 4 | Read A | B C A | None |
| 5 | Read missing X without a fill | B C A | None |
| 6 | Replace B | C A B | None |
| 7 | Store D | A B D | C |
| 8 | Read D | A B D | None |

At turn 7 the last uses were C at 3, A at 4 and B at 6. C leaves even though it entered after both others. At turn 8 the last-use turn for D changes, yet its relative position stays the same. A clock that reports all eight operations at the same millisecond cannot reconstruct that order from timestamps alone. Two reads can fall in the same millisecond, but a cache that handles one call at a time still knows which came first. Use the order in which this single cache accepted the operations.

![The order of use after four turns. After storing C it is A B C. Reading A moves it to the end: B C A. Replacing B gives C A B. Storing D removes C from the front and gives A B D.](../figures/10-02-order.svg "Every use moves an item to the right end. Whoever stands at the left end leaves next.")

**Why turn 5 changes nothing.** Turn 5 asks for X, which is not in the cache. Because nothing was used, the order stays the same.

## 5. Trade-offs and misconceptions

- **Even a hit costs work.** The product text stays the same, but the order changes. When several workers share a cache, two such changes can get in each other’s way, and taking turns adds waiting. The Task in this Chapter has one caller at a time.
- **A quick demo says nothing about growth.** With three items every method is fast. Look for hidden work in library calls, such as copying or shifting a long array.
- **The history needs a limit too.** A design can respect the limit on residents and still keep one note for each read of a popular key, forever.
- **"Least recently used" is not "oldest".** Age since admission gives the FIFO rule of Lesson 04. LRU looks at the last use.

## 6. Knowledge Check

1. Which turn first makes admission order differ from last-use order? Explain both orders.
2. With 3,000 residents, how many full inspections per second would match the work of the 30,000-resident example? Why might the elapsed times still differ?
3. Swap turns 4 and 6 but give both the same timestamp. Which resident leaves at 7 and which would leave on a new admission at 9?

## 7. Micro-exercise

Replay turns 1 through 8 with capacity two. Keep a column for whether each read succeeds, including the read of A. A failed read never fills. At turn 6, say whether B is already present and what the write changes. Identify the resident that would leave on the next distinct admission.

## 8. Feedback and correction

Send your trace and answers with `READY`. The instructor will check the exact meaning of a use and ask you to defend a growth claim in words. Correct any argument that treats a short benchmark as proof of a constant bound.
