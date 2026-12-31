---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 12 — Further reading

Read one article after each Lesson and answer its question in your own words. If you read only one, take the one named after "Start here". Optional, never required for READY.

## Lesson 01 — shaping data around questions

Start here: Online migrations at scale.

- **[Online migrations at scale](https://stripe.com/blog/online-migrations)** — Stripe, 2017. **What happened.** Subscriptions first lived inside each customer record, then grew into a list, and finally had to move to their own table without stopping the service. **Why it matters here.** A nested part that starts small can outgrow its parent. **Look for** Which step keeps the old and new shapes equal while both are in use?
- **[The data model behind Notion's flexibility](https://www.notion.com/blog/data-model-behind-notion)** — Notion, 2021. **What happened.** Notion stores every paragraph, list and page as a separate block that points to its content and to its parent. **Why it matters here.** Two kinds of pointer answer two different questions about the same page. **Look for** Why is the parent pointer needed if the content list already links the blocks?
- **[Best Practices for Data Modeling in MongoDB](https://www.mongodb.com/docs/manual/data-modeling/best-practices/)** — MongoDB, undated. **What happened.** This is documentation, not an incident. It lists the choices to make before storing nested data. **Why it matters here.** It asks the same questions as this Lesson from the side of a document database. **Look for** Which advice depends on how often data is updated?

## Lesson 02 — five shapes of database

Start here: How Discord Stores Billions of Messages.

- **[How Discord Stores Billions of Messages](https://discord.com/blog/how-discord-stores-billions-of-messages)** — Discord, 2017. **What happened.** At about 100 million stored messages, the data and its index no longer fitted in memory and response times became unpredictable. Discord moved the messages to Cassandra. **Why it matters here.** The team wrote down its read patterns first and then chose a partition key. **Look for** Why is the channel alone not enough as a partition key?
- **[TAO: The power of the graph](https://engineering.fb.com/2013/06/25/core-infra/tao-the-power-of-the-graph/)** — Facebook, 2013. **What happened.** Product engineers had to handle a cache and MySQL as two separate stores. Facebook gave them one service that speaks in objects and associations. **Why it matters here.** It offers a graph model while the data still rests in MySQL. **Look for** Which kinds of graph question does it leave out?
- **[Designing Schemaless, Uber Engineering's Scalable Datastore Using MySQL](https://www.uber.com/blog/schemaless-part-one-mysql-datastore/)** — Uber, 2016. **What happened.** Uber's trip data was outgrowing one PostgreSQL database, so it built an append-only store on top of many MySQL servers. **Why it matters here.** It shows that a family name and the software underneath can differ. **Look for** What becomes easier when a stored cell can never change?

## Lesson 03 — what ACID and BASE promise

Start here: Postmortem of database outage of January 31.

- **[Postmortem of database outage of January 31](https://about.gitlab.com/blog/postmortem-of-database-outage-of-january-31/)** — GitLab, 2017. **What happened.** Data was deleted from the main database by mistake, and several backup methods turned out not to work. GitLab estimated that about 5,000 projects were affected. **Why it matters here.** Committed data was lost although the database did nothing wrong. **Look for** Why did nobody notice that the daily backups were missing?
- **[PostgreSQL's fsync() surprise](https://lwn.net/Articles/752063/)** — LWN, 2018. **What happened.** PostgreSQL developers learned that the operating system could drop a failed disk write and report success later. **Why it matters here.** Durability rests on promises made by the layers below. **Look for** Why did trying the call a second time not help?
- **[Eventually Consistent - Revisited](https://www.allthingsdistributed.com/2008/12/eventually_consistent.html)** — Werner Vogels, 2008. **What happened.** The author names several useful promises that lie between "always current" and "equal some day". **Why it matters here.** It replaces the vague word eventual with things you can ask for. **Look for** Which promise would a buyer notice first if it were missing?

## Lesson 04 — asking and changing with SQL

Start here: SQL queries don't start with SELECT.

- **[SQL queries don't start with SELECT](https://jvns.ca/blog/2019/10/03/sql-queries-don-t-start-with-select/)** — Julia Evans, 2019. **What happened.** The author could not say in which order the parts of a query take effect, looked it up and drew it. **Why it matters here.** The order explains what `WHERE` can see and what it cannot. **Look for** Which part takes effect before `SELECT`, although you type it later?
- **[Cloudflare outage on November 18, 2025](https://blog.cloudflare.com/18-november-2025-outage/)** — Cloudflare, 2025. **What happened.** After a change of permissions, one query without a filter on the database name returned extra rows. The file built from the result doubled in size and software across the network failed. **Why it matters here.** A missing condition can stay harmless for years. **Look for** What did the authors of the query assume about its result?
- **[The SQL Language](https://www.postgresql.org/docs/17/tutorial-sql.html)** — PostgreSQL 17 manual, undated. **What happened.** This is a tutorial, not an incident. It covers the statements of this Lesson with a weather table. **Why it matters here.** It gives you a second set of examples to run. **Look for** How does the page on aggregate functions explain the difference between `WHERE` and `HAVING`?

## Lesson 05 — snapshots and the lost update

Start here: Hacking Starbucks for unlimited coffee.

- **[Hacking Starbucks for unlimited coffee](https://sakurity.com/blog/2015/05/21/starbucks.html)** — Egor Homakov, Sakurity, 2015. **What happened.** The author moved money between gift cards from two sessions at once, ended up with more than was paid in, and then struggled to report it. **Why it matters here.** It is the store credit incident on a real website. **Look for** The author names one "only right way" to fix it. Which other ways does the Lesson offer?
- **[Hermitage: Testing the "I" in ACID](https://martin.kleppmann.com/2014/11/25/hermitage-testing-the-i-in-acid.html)** — Martin Kleppmann, 2014. **What happened.** The author ran the same small overlaps against several databases and compared what each level let through. **Why it matters here.** The same level name gave different results. **Look for** Which database surprised you most at its default level?

## Lesson 06 — write skew and Serializable

Start here: What write skew looks like.

- **[What write skew looks like](https://www.cockroachlabs.com/blog/what-write-skew-looks-like/)** — Cockroach Labs, 2022. **What happened.** The author explains snapshot isolation formally, with two transactions that swap `x` and `y`, and shows that every history without a serial order contains two read-write conflicts in a row. **Why it matters here.** It gives the general rule behind this Lesson. It is harder than the other articles. **Look for** Why can two transactions that write different keys still have no serial order?
- **[Jepsen: PostgreSQL 12.3](https://jepsen.io/analyses/postgresql-12.3)** — Jepsen, 2020. **What happened.** Testers generated many overlapping transactions and found histories that Serializable should have refused. **Why it matters here.** They judged the database by its histories, much like the paper test in this Lesson. **Look for** What did the testers have to record in order to prove the error?

## After the Tasks

- **[We replaced Redis with MySQL for inventory reservations—and it scaled](https://shopify.engineering/scaling-inventory-reservations)** — Shopify, 2026. **What happened.** A single row with a quantity could not take the load of many checkouts, so Shopify changed what one row stands for. **Why it matters here.** Read it after Task 4, because it shows a different answer to the same problem. **Look for** Why did Shopify drop from MySQL's default `REPEATABLE READ` to `READ COMMITTED` for these transactions?
- **[Investigating serialization anomalies in PostgreSQL](https://www.nirvanatech.com/blog/investigating-serialization-anomalies-in-postgresql)** — Nirvana, 2024. **What happened.** A team using Serializable saw a flood of failed transactions and traced them to what the database remembered about reads. **Why it matters here.** It continues your retry work with real contention. **Look for** Why can a transaction conflict with rows that it never needed?
- **[Serializable Snapshot Isolation in PostgreSQL](https://arxiv.org/abs/1208.4179)** — Dan Ports and Kevin Grittner, 2012. **What happened.** The authors describe how they added the strictest level to PostgreSQL without making readers wait. **Why it matters here.** It explains the mechanism behind the `40001` errors that you handled. **Look for** Why does the database accept some false alarms?
