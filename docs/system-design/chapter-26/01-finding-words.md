---
sidebar_label: "01 · Finding words"
mdx:
  format: md
---

# Lesson 01 — The charger is there. Search says no

> **Chapter 26** · **Phase 1** · **Estimated time**: 40 min

## 1. PulseShop incident

On Monday a shopper types `phone charger` into PulseShop and gets an empty page. The catalog holds 80,000 products, and 310 of them are chargers. The search compares the whole typed text with each title, and no title contains those two words side by side. A title such as `Fast charger for your phone` has both words and still does not match.

## 2. Why not read every title?

The text a shopper types is called a **query**. A first repair is to cut the query into words and check all 80,000 titles for each of them.

A **microsecond** (µs) is one millionth of a second, so 1,000 µs make 1 millisecond (ms). A **processor core** is one worker inside the computer's processor; it does one thing at a time. Assume, as a **theoretical estimate**, that checking one title takes 1 µs.

```text
one search       80,000 titles × 1 µs       = 80,000 µs = 80 ms of one core
per second       200 searches × 80 ms       = 16,000 ms = 16 s of work
cores needed     16 s of work every 1 s     = 16 cores
```

Sixteen cores would do nothing but read titles, and doubling the catalog doubles that. Chapter 13 solved a similar problem for database rows: prepare a lookup structure **before** the question arrives. Words need their own kind.

## 3. A list per word

Think of the index at the back of a textbook. You do not read 500 pages to find "deadlock". You look up the word and get the page numbers.

An **inverted index** does the same for search. A **document** is whatever you search; for PulseShop it is a product title. Normally a document leads to its words. An inverted index turns that round: a word leads to the list of documents that contain it.

Start with three titles.

```text
p1  Fast phone charger
p2  Phone case, clear
p3  Laptop charger
```

First cut each title into words. This step is **tokenization**, and each resulting word is often called a **term** or token. Our rules: make everything lowercase, and treat anything that is not a letter or a digit as a separator.

```text
"Phone case, clear"      ->  phone | case | clear
"USB-C charger, 65W!"    ->  usb | c | charger | 65w
```

Notice the second line. `USB-C` became two words, and the comma and `!` vanished. These rules decide what can ever be found. Titles and queries must use the **same** rules, or a word goes into the index in one shape and is asked for in another.

Then build the index one title at a time.

```text
after p1:  fast -> p1     phone -> p1        charger -> p1
after p2:  phone -> p1,p2    case -> p2      clear -> p2
after p3:  charger -> p1,p3  laptop -> p3
```

This work happens once, when a product is added. A search does not repeat it.

## 4. Answering a query

The shopper types `phone charger`. Tokenize it the same way, look up two lists and count how often each product appears.

```text
phone    -> p1, p2
charger  -> p1, p3
count:      p1 = 2, p2 = 1, p3 = 1
order:      p1 first, then p2 and p3
```

![Two query words lead to two product lists. Product p1 is on both lists and is ranked first. Products p2 and p3 are on one list each.](../figures/26-01-index.svg "The work follows the lengths of the two lists, not the size of the catalog.")

Only two lists were read. If each holds a few hundred products, that is a few hundred steps instead of 80,000.

The order of the answers is the **ranking**. Counting matched words is the simplest one. It has an obvious flaw: in the query `the pixel charger`, a match on `the` counts as much as a match on `pixel`. Real engines therefore give a rare word more weight than a common one, and take document length into account. You may meet the names **TF-IDF** and **BM25** for two such formulas. The idea behind both is that a word found in few documents says more about what you want.

Very common words such as `for` or `the` are called **stop words**. Cutting word endings so that `chargers` and `charger` become the same term is called **stemming**. PostgreSQL's **full-text search** (search by words inside longer text) offers both, plus ranking functions, so you rarely build this yourself in production. You build a small one in this Chapter so that nothing about it is magic.

**Assumptions and limits.** The index matches text, not meaning. A title that says `power adapter` is not found by `charger`. Our version ignores word order, so `dress shirt` and `shirt dress` are the same query. And the index is a **copy** of the catalog: when a title changes, the index must change too, or search describes a product that no longer exists.

### Walking the two lists

Engines keep each list **sorted** by product number. Two sorted lists can be combined in one pass, with one finger on each, always moving the finger on the smaller number.

```text
phone:    1  2  9
charger:  1  3  9

compare 1 and 1   -> 1 has both words       move both fingers
compare 2 and 3   -> 2 has only "phone"     move the first finger
compare 9 and 3   -> 3 has only "charger"   move the second finger
compare 9 and 9   -> 9 has both words       done
```

No entry is read twice. Two lists of 300 and 500 entries need at most 800 moves.

The same walk can answer two different questions. **All words** keeps only products 1 and 9, which appear on both lists. It is precise and often returns nothing for long queries. **Any word** keeps 1, 2, 3 and 9 and relies on the ranking to put the best ones first. It rarely returns nothing and often returns noise. This Chapter counts matched words, which is the second kind.

### Why a rare word should weigh more

A common formula idea is to weigh a word by how few documents contain it. One simple version is the logarithm of `all documents ÷ documents with the word`. A base-10 logarithm asks how many times you must multiply by 10 to reach a number, so it grows slowly: 10 gives 1, 100 gives 2, 1,000 gives 3.

```text
80,000 products
word      in how many   80,000 ÷ that   weight (logarithm)
pixel              40           2,000                  3.3
charger         2,000              40                  1.6
the            40,000               2                  0.3
```

One match on `pixel` now counts for more than matches on `charger` and `the` together (`3.3 > 1.6 + 0.3`). These numbers are **synthetic**, and real formulas such as BM25 add further corrections.

## 5. Trade-offs and misconceptions

- **"An index makes search free."** Reading gets cheaper and writing gets dearer. A new title with 8 words adds 8 entries to 8 lists, and the index takes memory.
- **"Common words are harmless."** If `for` appears in 60,000 titles, its list is most of the catalog, about 200 times longer than a list of 300. Engines often drop or down-weight such words, which then breaks a search for a product whose name is made of them.
- **"More matches is better."** A shopper reads the first few results. 4,000 matches in a poor order are worth little.
- **"We need a model for this."** A word index is small, explainable and fast. Build it first and measure what it misses.

## 6. Knowledge Check

1. Add `p4  Phone charger stand` to the three titles. Write the changed lists and the new order for `phone stand`.
2. A shopper types `chargers`. What does the index above return, and which rule would you change? Name one wrong match your rule could create.
3. The query is `case for phone` and `for` is in 60,000 titles. Which lists are read, and which one dominates the cost?
4. A product is renamed from `Laptop charger` to `Laptop power adapter` and only the database is updated. What does a search for `adapter` return, and why?

## 7. Micro-exercise

Take five song titles that you know, write the word lists for them by hand, then run one two-word query and say which single tokenization rule changed your result.

## 8. Feedback and correction

Send your four answers and your song index with `READY`. The instructor will add a title with a hyphen and ask how your rules split it.
