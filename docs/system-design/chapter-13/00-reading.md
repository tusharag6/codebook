---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 13 — Further reading

Read one article after each Lesson and answer its question in your own words. If you read only one, take the one named after "Start here". Optional, never required for READY.

## Lesson 01 — scan or look up

Start here: Efficient Use of PostgreSQL Indexes.

- **[Fix a top cause of slow queries in PostgreSQL](https://render.com/blog/postgresql-top-cause-slow-queries)** — Render, 2024. **What happened.** Deleting one user took 19 seconds, although the plan found that user at once. The time went into checking other tables that refer to the user. **Why it matters here.** A full scan can hide behind a statement that looks cheap. **Look for** Where in the output does the hidden work show up?
- **[Efficient Use of PostgreSQL Indexes](https://devcenter.heroku.com/articles/postgresql-indexes)** — Heroku, undated. **What happened.** This is a guide, not an incident. It lists reasons why PostgreSQL leaves an index unused. **Why it matters here.** It explains selectivity with everyday examples. **Look for** Why can the same query use an index for one value and not for another?

## Lesson 02 — how a B-tree finds rows

Start here: The Balanced Search Tree (B-Tree) in SQL Databases.

- **[The Balanced Search Tree (B-Tree) in SQL Databases](https://use-the-index-luke.com/sql/anatomy/the-tree)** — Markus Winand, undated. **What happened.** A short, illustrated walk from the root of an index to its leaves. **Why it matters here.** It shows the picture of this Lesson with real key values. **Look for** Why is the tree the same height everywhere?
- **[Pagination with Relative Cursors](https://shopify.engineering/pagination-relative-cursors)** — Shopify, 2019. **What happened.** Asking for a page far into a list of 14 million products became slower with each page and could disturb other shops on the same database. **Why it matters here.** The fix uses a sorted index to continue from a known place. **Look for** What must the database do with the rows before the page you asked for?

## Lesson 03 — column order

Start here: Not all index scans are equal: How we cut query latency by over 99%.

- **[Not all index scans are equal: How we cut query latency by over 99%](https://www.datadoghq.com/blog/detect-inefficient-index-scans-with-dbm/)** — Datadog, 2026. **What happened.** A query used an index and still took 300 ms on average, because the first column of that index was not part of the question. **Why it matters here.** It is this Lesson's incident at a real company. **Look for** What in the plan told them that the index was a poor fit?
- **[The right column order in multi-column indexes](https://use-the-index-luke.com/sql/where-clause/the-equals-operator/concatenated-keys)** — Markus Winand, undated. **What happened.** After a merger a table gets a second key column, and one query of the application becomes slow. **Why it matters here.** The same two columns serve one question and fail another. **Look for** Why is a second index not the first suggestion?

## Lesson 04 — reading a plan

Start here: Understanding EXPLAIN plans.

- **[100x faster Postgres performance by changing 1 line](https://www.datadoghq.com/blog/100x-faster-postgres-performance-by-changing-1-line/)** — Datadog, 2013. **What happened.** A page became slow for some customers. The plan showed a step that took 22 seconds, although almost nothing was read from disk. **Why it matters here.** The authors follow the plan step by step instead of guessing. The version, PostgreSQL 9.0, is very old, so learn the method and not the fix. **Look for** Which numbers ruled out a slow disk?
- **[Understanding EXPLAIN plans](https://docs.gitlab.com/development/database/understanding_explain_plans/)** — GitLab, undated. **What happened.** This is the guide that GitLab gives its own developers for reviewing queries. **Why it matters here.** It uses the same checks with larger examples. **Look for** How do they turn a buffer count into an amount of data?

## Lesson 05 — the price of a faster read

Start here: Fighting PostgreSQL write amplification with HOT updates.

- **[Fighting PostgreSQL write amplification with HOT updates](https://www.adyen.com/knowledge-hub/postgresql-hot-updates)** — Adyen, 2022. **What happened.** A payment company with very busy tables explains why one update can touch many pages, and what it did to avoid that. **Why it matters here.** It shows both conditions for a heap-only update. **Look for** What did they give up to leave free space on each page?
- **[Why Uber Engineering Switched from Postgres to MySQL](https://www.uber.com/blog/postgres-to-mysql-migration/)** — Uber, 2016. **What happened.** Uber describes how updates on tables with many indexes caused extra writes and extra replication traffic. **Why it matters here.** It is the most quoted story about index write cost. It describes PostgreSQL 9.2, so check current behavior before you repeat a claim. **Look for** Which of the listed problems depend on the number of indexes?
- **[Database case study: Namespaces storage statistics](https://docs.gitlab.com/development/database/namespaces_storage_statistics/)** — GitLab, undated. **What happened.** Adding up storage for a large group took up to 1.2 seconds, so GitLab compared several ways to store the total. **Why it matters here.** It weighs a **materialized view**, a stored query result that you refresh by command, against updating a stored value. **Look for** Why did they not update the total inside the original transaction?

## Lesson 06 — the write-ahead log

Start here: PostgreSQL's fsync() surprise.

- **[PostgreSQL's fsync() surprise](https://lwn.net/Articles/752063/)** — Jonathan Corbet, LWN.net, 2018. **What happened.** PostgreSQL's developers learned that the operating system could lose a failed write, and that a later flush could still report success. **Why it matters here.** The whole promise of this Lesson rests on a flush that tells the truth. PostgreSQL changed its behavior afterwards, so read it as history. **Look for** Why could the checkpoint process miss an error?
- **[Postmortem of database outage of January 31](https://about.gitlab.com/blog/postmortem-of-database-outage-of-january-31/)** — GitLab, 2017. **What happened.** A second database fell behind, and the first one had already removed log files that it still needed. During the repair, an engineer deleted the data of the wrong server. **Why it matters here.** A log is only useful while the part you need still exists, and it is not a backup. **Look for** What would have let the second database catch up without a full copy?

## Lesson 07 — the LSM tree and its filter

Start here: MyRocks.

- **[MyRocks: A space- and write-optimized MySQL database](https://engineering.fb.com/2016/08/31/core-infra/myrocks-a-space-and-write-optimized-mysql-database/)** — Facebook, 2016. **What happened.** Facebook put an LSM engine under its MySQL databases, because the B-tree engine wrote too much and wasted space on flash storage. **Why it matters here.** It compares both designs on the same workload. The authors built the new engine, so expect them to like it. **Look for** Where does the wasted space inside B-tree pages come from?
- **[When Bloom filters don't bloom](https://blog.cloudflare.com/when-bloom-filters-dont-bloom/)** — Cloudflare, 2020. **What happened.** An engineer used a Bloom filter to remove repeated lines from a huge file, and it was slower than expected. **Why it matters here.** The filter saves disk reads, but each test still costs memory reads. **Look for** What did the author use in the end, and why was it faster?
- **[Introducing Pebble: A RocksDB-inspired key-value store written in Go](https://www.cockroachlabs.com/blog/pebble-rocksdb-kv-store/)** — Cockroach Labs, 2020. **What happened.** The company replaced RocksDB with its own LSM engine, partly after a fault in which one file was compacted again and again while others waited. **Why it matters here.** It shows that compaction is work that can go wrong. **Look for** How did a tiny difference in a hash function endanger the filter?

## After the Tasks

- **[Choosing the right Postgres indexes](https://incident.io/blog/choosing-the-right-postgres-indexes)** — incident.io, 2024. **What happened.** The team explains how it picks indexes for lists that belong to one customer. **Why it matters here.** It shows how to solve a problem close to Task 2, so read it after you have finished. **Look for** Which of their examples uses a feature that Task 2 did not allow?
- **[The slotted counter pattern](https://planetscale.com/blog/the-slotted-counter-pattern)** — Sam Lambert, PlanetScale, 2022. **What happened.** Counting downloads and views in one row made many writers wait for each other at GitHub. **Why it matters here.** It gives one answer to the busy counter in the design, so finish the design first. **Look for** What becomes slower for the reader?
- **[Running 10 Million PostgreSQL Indexes In Production (And Counting)](https://www.heap.io/blog/running-10-million-postgresql-indexes-in-production)** — Heap, 2016. **What happened.** Heap creates a separate small index for each kind of event that a customer defines. **Why it matters here.** It breaks the usual advice to have few indexes, for a reason. **Look for** Where do they pay for it?
