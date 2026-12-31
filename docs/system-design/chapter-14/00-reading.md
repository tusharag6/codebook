---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 14 — Further reading

Pick one question after each Lesson and check your answer against the linked source. Optional, never required for READY.

## Lesson 01 — Following a write

- **[Postmortem of database outage of January 31](https://about.gitlab.com/blog/postmortem-of-database-outage-of-january-31/)** — GitLab, 2017. **What happened.** GitLab’s standby database fell so far behind that the primary had discarded log segments it needed. **Why it matters here.** A lagging copy may need rebuilding before it can catch up. **Look for** Which recovery step depended on having the missing records?
- **[Working with DB instance read replicas](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html)** — Amazon Web Services, undated. **What happened.** Amazon RDS, a managed database service, documents a deployment with both a readable copy and a separate standby. **Why it matters here.** The purpose of a copy affects which requests can reach it. **Look for** Which machine can the application query in the example with three zones?

## Lesson 02 — Changing leaders

- **[October 21 post-incident analysis](https://github.blog/news-insights/company-news/oct21-post-incident-analysis/)** — GitHub, 2018. **What happened.** A brief network separation triggered database promotions. The teams had to account for changes made on different sides. **Why it matters here.** Restoring connectivity and restoring one trustworthy history took different amounts of time. **Look for** What prevented an immediate switch back?
- **[26.3. Failover](https://www.postgresql.org/docs/current/warm-standby-failover.html)** — PostgreSQL, undated. **What happened.** PostgreSQL describes the hazard of an old primary restarting after promotion. **Why it matters here.** A new writer needs protection from its predecessor. **Look for** What must the recovery system establish before the old host returns?

## Lesson 03 — Conflicting edits

- **[2.3. Replication and conflict model](https://docs.couchdb.org/en/stable/replication/conflicts.html)** — Apache CouchDB, undated. **What happened.** One person changes different fields of the same contact on two disconnected devices, then synchronizes them. **Why it matters here.** Even a single author can create concurrent edits that an ordinary read hides. **Look for** How can the application discover the other revision?
- **[How Figma’s multiplayer technology works](https://www.figma.com/blog/how-figmas-multiplayer-technology-works/)** — Figma, 2019. **What happened.** Figma, a collaborative design platform, needed simultaneous edits to a shared document to make sense to collaborators. **Why it matters here.** Its server-mediated editor illustrates how the unit of change shapes conflicts. **Look for** Which pair of edits can survive together on one object?

## Lesson 04 — Overlapping replies

- **[Eventually Consistent - Revisited](https://www.allthingsdistributed.com/2008/12/eventually_consistent.html)** — Werner Vogels, 2008. **What happened.** Amazon needed to choose how many copies must answer an operation. **Why it matters here.** Check the article’s claim about strong consistency against the more limited overlap proof. **Look for** Which assumptions about membership and version choice does that claim need?
- **[FAQ](https://etcd.io/docs/v3.6/faq/)** — etcd, undated. **What happened.** The makers of etcd, a small replicated data store, explain how many machines a group should have. **Why it matters here.** It applies the counting rule to a real group whose size can change. **Look for** Why can adding a machine at the wrong moment stop the whole group?

## Lesson 05 — One legal order

- **[Linearizability](https://jepsen.io/consistency/models/linearizable)** — Jepsen, undated. **What happened.** Researchers needed a way to judge whether calls on a shared object can be explained by a single order. **Why it matters here.** The definition gives you a test for two calls that overlap. **Look for** Which timing relationship forces one operation to come before another?
- **[Read repair](https://cassandra.apache.org/doc/latest/cassandra/managing/operating/read_repair.html)** — Apache Cassandra, undated. **What happened.** In Cassandra, a distributed database, a write that reached only a minority can appear in one quorum read and disappear in the next. **Why it matters here.** The read repair setting changes which sequences readers can observe. **Look for** Which guarantee does blocking repair trade against partition-level write atomicity?

## Lesson 06 — Electing one leader

- **[Raft Consensus Algorithm](https://raft.github.io/)** — Diego Ongaro and others, undated. **What happened.** The authors of Raft offer an animation of five servers that you can stop and restart. **Why it matters here.** You cannot cut a link here, but you can stop the leader, watch the terms rise and bring it back. **Look for** What must you do to make an election end without a winner?
- **[In Search of an Understandable Consensus Algorithm (Extended Version)](https://raft.github.io/raft.pdf)** — Diego Ongaro and John Ousterhout, 2014. **What happened.** The authors needed servers to agree on an ordered history through leader changes. **Why it matters here.** A majority is only one part of the protocol. **Look for** Why can a voter reject a candidate with an older log?
- **[A Byzantine failure in the real world](https://blog.cloudflare.com/a-byzantine-failure-in-the-real-world/)** — Cloudflare, 2020. **What happened.** A half-broken network switch let some machines reach each other and not others. An etcd group kept holding elections and stopped accepting writes. **Why it matters here.** It shows a fault between “working” and “stopped”. **Look for** Which machine kept starting elections, and why could it not see that a leader existed?

## Lesson 07 — Locks that run out

- **[How to do distributed locking](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html)** — Martin Kleppmann, 2016. **What happened.** A paused lock holder can resume after another process has acquired ownership. **Why it matters here.** It is the source of the two purposes and of the fencing token in this Lesson. **Look for** Where must an old token be rejected?
- **[Is Redlock safe?](https://antirez.com/news/101)** — Salvatore Sanfilippo, 2016. **What happened.** The creator of Redis answered Kleppmann’s criticism one day later. **Why it matters here.** You can test which of the two arguments depends on assumptions about time. **Look for** What does he say about resources that cannot check any token?
- **[The Chubby lock service for loosely-coupled distributed systems](https://research.google.com/archive/chubby-osdi06.pdf)** — Google, 2006. **What happened.** Google built one lock service for many internal systems and had to handle requests that arrive after a lock has changed hands. **Why it matters here.** Section 2.4 describes a proof of ownership that the receiving server checks. **Look for** What does Chubby offer for servers that cannot check it?

## After the Tasks

- **[Dynamo: Amazon’s Highly Available Key-value Store](https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf)** — Amazon, 2007. **What happened.** Amazon wanted shopping carts to stay writable through failures. **Why it matters here.** Read after the optional Task because the paper details quorum operation and alternatives to fixed membership. **Look for** When can a node outside the normal set store a write?
- **[26.2. Log-Shipping Standby Servers](https://www.postgresql.org/docs/current/warm-standby.html)** — PostgreSQL, undated. **What happened.** PostgreSQL lets operators choose which standby acknowledgement delays a commit. **Why it matters here.** Compare the simulator’s single visibility delay with the real stages. **Look for** Which setting waits for replay on the required standbys?
