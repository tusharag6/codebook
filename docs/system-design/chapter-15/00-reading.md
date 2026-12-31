---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 15 — Further reading

Pick one question after each Lesson and check your answer against the linked source. Optional, never required for READY.

## Lesson 01 — Choosing a boundary

- **[The growing pains of database architecture](https://www.figma.com/blog/how-figma-scaled-to-multiple-databases/)** — Figma, 2023. **What happened.** Traffic grew while Figma prepared another product. Engineers studied which tables participated in the same operations. **Why it matters here.** A table group can move together when its dependencies allow it. **Look for** What did the team measure before choosing tables?
- **[Partitioning GitHub’s relational databases to handle scale](https://github.blog/engineering/infrastructure/partitioning-githubs-relational-databases-scale/)** — GitHub, 2021. **What happened.** GitHub introduced schema domains before moving heavily used tables. **Why it matters here.** A split changes which queries can stay local. **Look for** What could the team detect while the tables still lived together?

## Lesson 02 — Locating a record

- **[Herding elephants: Lessons learned from sharding Postgres at Notion](https://www.notion.com/blog/sharding-postgres-at-notion)** — Notion, 2021. **What happened.** Notion, a workspace app, had connected trees of content and customers of very different sizes. **Why it matters here.** A placement key affects how many locations a page needs. **Look for** Why did workspace identity matter to related tables?
- **[Sharding pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/sharding)** — Microsoft, undated. **What happened.** Microsoft compares three ways to locate data for each tenant, an organization sharing an application with others. **Why it matters here.** Each placement rule requires different information at request time. **Look for** Which rule can move one tenant by updating a mapping?

## Lesson 03 — Uneven demand

- **[Choose a Shard Key](https://www.mongodb.com/docs/manual/core/sharding-choose-a-shard-key/)** — MongoDB, undated. **What happened.** MongoDB, a document database, describes cases where repeated shard values restrict how far a collection can spread. **Why it matters here.** Many distinct values can coexist with one frequent value. **Look for** Which observation would a count of distinct keys miss?
- **[Schema design best practices](https://cloud.google.com/spanner/docs/schema-design)** — Google Cloud, undated. **What happened.** In Google’s example successive timestamp writes reach the same end of an ordered table. **Why it matters here.** A large historical table can have one busy insertion point. **Look for** Which part of the key determines where the newest writes go?

## Lesson 04 — Cross-shard reports

- **[A Pods Architecture To Allow Shopify To Scale](https://shopify.engineering/a-pods-architecture-to-allow-shopify-to-scale)** — Shopify, 2018. **What happened.** Shopify found actions that needed every shard to respond. One shard going down could break an action across the platform. **Why it matters here.** A supposedly isolated failure can spread through a query. **Look for** How did the team define a unit that could operate independently?
- **[The Tail at Scale](https://research.google/pubs/the-tail-at-scale/)** — Google, 2013. **What happened.** Occasional slow responses became a major issue as online services grew. **Why it matters here.** A report that needs every reply can expose a delay affecting just one shard. **Look for** Why can a rare delay matter more when a service has many dependencies?

## Lesson 05 — Moving a seller

- **[Online migrations at scale](https://stripe.com/blog/online-migrations)** — Stripe, 2017. **What happened.** Stripe moved subscription data while customers continued making changes. **Why it matters here.** Its table migration illustrates the cost of copying past records alongside live updates. **Look for** How did engineers find old records without overwhelming the production database?
- **[Resharding](https://vitess.io/docs/archive/22.0/user-guides/configuration-advanced/resharding/)** — Vitess, undated. Version 22, archived. **What happened.** Vitess manages sharded MySQL databases. Its guide moves a live table group into a new shard layout and checks the copied data. **Why it matters here.** Compare the routing experiment with the work needed to switch real traffic. **Look for** At what point can read traffic move separately from writes?

## Lesson 06 — Numbers without asking

- **[Snowflake](https://github.com/twitter-archive/snowflake/tree/snowflake-2010)** — Twitter, 2010. **What happened.** Twitter was moving from MySQL to Cassandra, a database without a built-in counter for new IDs. It wrote a small service that builds numbers from a time, a machine number and a counter. **Why it matters here.** The page lists the requirements before the layout. **Look for** What does the service do when its clock runs backwards?
- **[Ticket Servers: Distributed Unique Primary Keys on the Cheap](https://code.flickr.net/2010/02/08/ticket-servers-distributed-unique-primary-keys-on-the-cheap/)** — Flickr, 2010. **What happened.** The photo site Flickr kept central counters and split the numbers between two of them. **Why it matters here.** It is a simpler division than the one in the Lesson, and it ran for years. **Look for** Why did nobody mind that the two servers drifted apart?
- **[Our Journey to Multi-Region: VTickets, Hublet-Compatible MySQL Auto-Increment](https://hubspot.engineering/blog/our-journey-to-multiregion-vtickets/)** — HubSpot, 2022. **What happened.** HubSpot, a maker of sales software, opened a second data center, and both would have counted 1, 2, 3 in the same tables. **Why it matters here.** It is the collision from the Lesson's incident, found before it happened. **Look for** Why did they not simply ask one central counter for each number?
- **[RFC 9562, Universally Unique IDentifiers](https://www.rfc-editor.org/rfc/rfc9562.html)** — IETF, 2024. **What happened.** The standard for UUIDs added versions that sort by time. **Why it matters here.** Section 6.2 covers the same questions about order within a millisecond. **Look for** What does the standard say about true global uniqueness in section 6.8?

## Lesson 07 — One counter, many slots

- **[The slotted counter pattern](https://planetscale.com/blog/the-slotted-counter-pattern)** — PlanetScale, 2022, updated in 2026. **What happened.** Engineers who had worked at GitHub describe how they counted downloads and page views when single rows became too busy. **Why it matters here.** You see the table and the two SQL statements. **Look for** When does the author advise against slots?
- **[Distributed counters](https://firebase.google.com/docs/firestore/solutions/counters)** — Google, undated. **What happened.** The document database Firestore limits how often one document should change, so its guide splits a counter into several documents. **Why it matters here.** The same idea works without SQL. **Look for** Which cost grows with the number of shards?

## After the Tasks

- **[The Simple Magic of Consistent Hashing](https://www.paperplanes.de/2011/12/9/the-magic-of-consistent-hashing.html)** — Mathias Meyer, 2011. **What happened.** Assigning busy evening hours to one machine concentrated requests in the author’s example. **Why it matters here.** Read after the Task because the article explores an alternative placement rule and the cost of moving keys. **Look for** Why might adding a machine still leave unequal shares?
- **[Dynamo: Amazon’s Highly Available Key-value Store](https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf)** — Amazon, 2007. **What happened.** Amazon needed to redistribute keys as machines joined or left its storage service. **Why it matters here.** Read after the Task because the paper describes a more flexible routing algorithm. **Look for** What can several positions per server change about redistribution?
