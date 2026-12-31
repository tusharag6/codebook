---
sidebar_label: "02 · Five store shapes"
mdx:
  format: md
---

# Lesson 02 — Five shapes of database

> **Chapter 12** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

The mobile team moves carts into a store that finds a record by its key in under a millisecond. It works well. Then support asks for "every cart that contains the recalled kettle". The store can answer only one kind of question: "what is under this key?" The team writes a script that reads all 2 million carts, one key after another.

Nothing is broken. The data sits in a store built for a different question.

## 2. Why more than one kind exists

Every database arranges data on disk or in memory in some order. That arrangement makes some questions cheap and others expensive. Families of databases differ mainly in which questions they make cheap, and in which rules they check for you.

Think of a paper phone book sorted by surname. Finding "Rao" is quick. Finding who owns a given number means reading every page, although the fact is in the book. The kettle report has the same problem.

People often split them into **SQL** and **NoSQL**. SQL is a language for asking questions of tables. NoSQL is a loose label for everything else. The label tells you very little, so this Lesson looks at five concrete shapes.

You do not need to memorise product names. For each shape, remember three things: what one record looks like, what you must know to find it quickly and which question it cannot answer cheaply.

## 3. The same shop in five shapes

**Relational.** Data lives in **tables**. A table has named columns and one **row** per record. Rows in different tables are connected by matching values. The database can combine tables, filter by any column and refuse rows that break a declared rule. PostgreSQL and MySQL are examples.

Read the example as two small spreadsheets. A **sku** is a code for one kind of product. The row in `cart_items` belongs to cart `c1` because its `cart_id` column holds that value.

```text
carts:  id | buyer        cart_items:  cart_id | sku    | qty
        c1 | ann                       c1      | kettle | 1
```

Good for: many different questions about connected facts. Watch for: a question that no index supports may read a whole table. An index is a sorted or grouped helper structure, the topic of Chapter 13.

**Key-value.** One key leads to one value. The store may treat the value as sealed bytes. Redis, which you used as a cache in Chapter 11, adds lists, sets and counters inside a value.

```text
"cart:c1" -> [ { sku: "kettle", qty: 1 } ]
```

Here `"cart:c1"` is the key and everything after the arrow is the value. To find carts that contain a kettle, somebody would have to open each value and look inside.

Good for: a known key, very many times. Watch for: every question that does not start from the key.

**Document.** Each record is a nested document, similar to JSON. The database can look inside it and index the inner fields. MongoDB is an example.

```text
{ _id: "c1", buyer: "ann", items: [ { sku: "kettle", qty: 1 } ] }
```

Good for: a thing that is read and written as a whole. Watch for: facts shared by many documents, as in Lesson 01.

**Wide-column.** Rows are grouped by a **partition key**, which decides which machine holds the group. Inside a group, rows are kept sorted by a second key. Apache Cassandra is an example.

```text
partition "parcel p9" -> 09:02 packed | 11:40 left depot | 17:15 delivered
```

One line stands for one group. The partition key `parcel p9` picks the group and which machines hold its copies. The times are the **sort key**, also called a clustering key, so the scans are already stored in time order.

Good for: huge streams of rows that you read as "this group, in this order". Watch for: a question that does not name the partition, and one partition that gets far more traffic than the others.

**Graph.** Records are **nodes** and the connections between them are stored as records too, called **edges**. Neo4j is an example.

```text
(ann) -[BOUGHT]-> (kettle) <-[BOUGHT]- (bo) -[BOUGHT]-> (teapot)
```

The round brackets are nodes and the arrows are edges. To answer "what else did buyers of Ann's kettle buy?", start at Ann, go to the kettle, follow the arrows back to other buyers, then forward to their products.

Good for: following connections several steps away, when the number of steps is not known in advance. Watch for: simple lookups, where the extra machinery buys nothing.

These are families, not strict boxes. PostgreSQL stores JSON documents. MongoDB can join collections. Read what a specific version does before you rule it in or out.

**The same kettle question in each.** Relational: filter `cart_items` by sku, quick with an index on that column. Document: index the field inside the items list and ask for matching documents. Key-value: read every cart, or maintain your own list. Wide-column: easy only if you designed a second table partitioned by sku. Graph: the `BOUGHT` edges above record past purchases, not current carts. With a node for each cart and a `CONTAINS` edge to each product in it, follow those edges from the kettle back to the carts.

![Five store shapes. A relational store has a table of rows and columns. A key-value store has a key that leads to a sealed value. A document store has a nested record. A wide-column store has a group with sorted rows. A graph has nodes joined by edges.](../figures/12-02-shapes.svg "Blue is what you must already know to get a fast answer. The right side is the question each shape makes cheap.")

## 4. Match questions to shapes

**Theoretical estimate** with synthetic volumes. "Records touched" assumes the data is arranged as shown above and the relational table has an index on the column used.

| Question | Shape | Records touched | If you use key-value by cart |
| --- | --- | --- | --- |
| Show cart c1 with 4 items | Key-value | 1 | 1 |
| Every cart with the recalled kettle, 900 of 2,000,000 | Relational | about 900 | 2,000,000 |
| Last 20 scans of parcel p9 | Wide-column | 20 in one group | does not fit |
| Products bought by people who also bought Ann's kettle | Graph | depends on the connections | does not fit |

"Records touched" is a way to compare work. A question that touches 2,000,000 records to return 900 is doing more than 2,000 times the necessary reading, because `2,000,000 / 900` is about 2,222.

You could keep the key-value store and add a second record per product that lists cart IDs. Then every cart change must update two records. You have built an index by hand, and you own the failures between the two writes.

## 5. Trade-offs and misconceptions

"NoSQL scales and SQL does not" confuses a language with a design. Large companies have split relational data across many machines for years. What makes spreading easy is a question that names one group of data. A join across machines is costly in any family.

"NoSQL has no **schema**", meaning no declared structure, is misleading. The structure moves into your application code. Old records keep their old shape, and every reader has to cope with it.

"NoSQL has no transactions" is out of date. A **transaction** groups several changes so that they succeed or fail together. MongoDB and Amazon DynamoDB both document transactions over several records, each with its own limits. Check the limits. The family name does not contain them.

Each extra database also needs backups, upgrades, monitoring and someone awake at 03:00 who understands it. Choosing the best shape for each screen can cost more than living with a good-enough shape in one database you already run.

**A default for a new project.** One relational database handles a surprising range of work, checks rules for you and answers questions you did not plan for. Add a second store when a measured access pattern cannot be met, and name that pattern. "We might need to scale one day" is not a pattern.

## 6. Knowledge Check

1. PulseShop stores courier positions, about 5,000 writes per second. The app always asks "where was courier 12 during the last 10 minutes?" Pick a shape, name the partition key and the sort key, and say which question becomes expensive.
2. The team fixes the kettle report by adding a record `carts-with:kettle`. A process stops after changing the cart and before changing that record. What does the next recall report show?
3. (Optional) A colleague says: "Our app only reads whole carts by ID, so a relational database is wrong here." Give one reason to agree and one reason to stay relational.

## 7. Micro-exercise

Think of a library's loans. Write one question for which key-value would be the natural shape, one for relational and one for graph. Now you may run only one database. Name it, and list which of the three questions gets slower or needs more code.

## 8. Feedback and correction

Send your answers and your library notes with READY; the instructor looks for a question behind each choice, and will push back on any choice defended by a product name or by the word scale alone.
