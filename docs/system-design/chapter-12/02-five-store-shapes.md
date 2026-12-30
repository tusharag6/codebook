---
mdx:
  format: md
---

# Lesson 02 — Five shapes of database

> **Chapter 12** · **Phase 1** · **Estimated time**: 20 min

## 1. PulseShop incident

The mobile team moves carts into a store that finds a record by its key in under a millisecond. It works well. Then support asks for "every cart that contains the recalled kettle". The store can answer only one kind of question: "what is under this key?" The team writes a script that reads all 2 million carts, one key after another.

Nothing is broken. The data sits in a store built for a different question.

## 2. Why more than one kind exists

Every database arranges data on disk or in memory in some order. That arrangement makes some questions cheap and others expensive. Families of databases differ mainly in which questions they make cheap, and in which rules they check for you.

People often split them into **SQL** and **NoSQL**. SQL is a language for asking questions of tables. NoSQL is a loose label for everything else. The label tells you very little, so this Lesson looks at five concrete shapes.

## 3. The same shop in five shapes

**Relational.** Data lives in **tables**. A table has named columns and one **row** per record. Rows in different tables are connected by matching values. The database can combine tables, filter by any column and refuse rows that break a declared rule. PostgreSQL and MySQL are examples.

```text
carts:  id | buyer        cart_items:  cart_id | sku    | qty
        c1 | ann                       c1      | kettle | 1
```

Good for: many different questions about connected facts. Watch for: a question that no index supports may read a whole table. An index is a sorted or grouped helper structure, the topic of Chapter 13.

**Key-value.** One key leads to one value. The store may treat the value as sealed bytes. Redis, which you used as a cache in Chapter 11, adds lists, sets and counters inside a value.

```text
"cart:c1" -> [ { sku: "kettle", qty: 1 } ]
```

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

Good for: huge streams of rows that you read as "this group, in this order". Watch for: a question that does not name the partition, and one partition that gets far more traffic than the others.

**Graph.** Records are **nodes** and the connections between them are stored as records too, called **edges**. Neo4j is an example.

```text
(ann) -[BOUGHT]-> (kettle) <-[BOUGHT]- (bo) -[BOUGHT]-> (teapot)
```

Good for: following connections several steps away, when the number of steps is not known in advance. Watch for: simple lookups, where the extra machinery buys nothing.

These are families, not strict boxes. PostgreSQL stores JSON documents. MongoDB can join collections. Read what a specific version does before you rule it in or out.

![Five store shapes. A relational store has a table of rows and columns. A key-value store has a key that leads to a sealed value. A document store has a nested record. A wide-column store has a group with sorted rows. A graph has nodes joined by edges.](../figures/12-02-shapes.svg "Blue is what you must already know to get a fast answer. The right side is the question each shape makes cheap.")

## 4. Match questions to shapes

**Theoretical estimate** with synthetic volumes. "Records touched" assumes the data is arranged as shown above and the relational table has an index on the column used.

| Question | Shape | Records touched | If you use key-value by cart |
| --- | --- | --- | --- |
| Show cart c1 with 4 items | Key-value | 1 | 1 |
| Every cart with the recalled kettle, 900 of 2,000,000 | Relational | about 900 | 2,000,000 |
| Last 20 scans of parcel p9 | Wide-column | 20 in one group | does not fit |
| Products bought by people who also bought Ann's kettle | Graph | depends on the connections | does not fit |

You could keep the key-value store and add a second record per product that lists cart IDs. Then every cart change must update two records. You have built an index by hand, and you own the failures between the two writes.

## 5. Trade-offs and misconceptions

"NoSQL scales and SQL does not" confuses a language with a design. Large companies have split relational data across many machines for years. What makes spreading easy is a question that names one group of data. A join across machines is costly in any family.

"NoSQL has no **schema**", meaning no declared structure, is misleading. The structure moves into your application code. Old records keep their old shape, and every reader has to cope with it.

"NoSQL has no transactions" is out of date. A **transaction** groups several changes so that they succeed or fail together. MongoDB and Amazon DynamoDB both document transactions over several records, each with its own limits. Check the limits. The family name does not contain them.

Each extra database also needs backups, upgrades, monitoring and someone awake at 03:00 who understands it. Choosing the best shape for each screen can cost more than living with a good-enough shape in one database you already run.

## 6. Knowledge Check

1. PulseShop stores courier positions, about 5,000 writes per second. The app always asks "where was courier 12 during the last 10 minutes?" Pick a shape, name the partition key and the sort key, and say which question becomes expensive.
2. The team fixes the kettle report by adding a record `carts-with:kettle`. A process stops after changing the cart and before changing that record. What does the next recall report show?
3. (Optional) A colleague says: "Our app only reads whole carts by ID, so a relational database is wrong here." Give one reason to agree and one reason to stay relational.

## 7. Micro-exercise

Think of a library's loans. Write one question for which key-value would be the natural shape, one for relational and one for graph. Now you may run only one database. Name it, and list which of the three questions gets slower or needs more code.

## 8. Feedback and correction

Send your answers and your library notes with READY; the instructor looks for a question behind each choice, and will push back on any choice defended by a product name or by the word scale alone.
