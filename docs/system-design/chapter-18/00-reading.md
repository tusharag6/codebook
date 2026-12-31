---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 18 — Further reading

Read one entry after its Lesson and answer the question from the article. Optional, never required for READY.

## Lesson 01 — Telling everyone once

- **[What do you mean by “Event-Driven”?](https://martinfowler.com/articles/201701-event-driven.html)** — Martin Fowler, 2017. **What happened.** A group of experienced developers met to discuss events and found that they meant several different things by the word. **Why it matters here.** It names the trap of a command dressed up as an event. **Look for** What does a sender lose when no program text shows the whole flow?
- **[Running Kafka At Scale](https://engineering.linkedin.com/kafka/running-kafka-scale)** — LinkedIn, 2015. **What happened.** LinkedIn moved queues, metrics, logs and activity events through one publish/subscribe system, 800 billion messages a day. **Why it matters here.** It shows how many unrelated readers one stream of facts can have. **Look for** Which kinds of messages do they keep apart, and why?
- **[Redis Pub/sub](https://redis.io/docs/latest/develop/pubsub/)** — Redis, undated. **What happened.** The manual states what a disconnected subscriber will miss. **Why it matters here.** It is the "live only" answer from this Lesson in a real product. **Look for** Which other Redis feature is suggested when a miss is not acceptable?

## Lesson 02 — Slow subscribers

- **[Maxjourney: Pushing Discord’s Limits with a Million+ Online Users in a Single Server](https://discord.com/blog/maxjourney-pushing-discords-limits-with-a-million-plus-online-users-in-a-single-server)** — Discord, 2023. **What happened.** In a very large community, both the number of messages and the number of people who must get each one kept growing. **Why it matters here.** Fan-out cost grows with every added reader. **Look for** Which users do they stop sending everything to, and how does the app cope?
- **[Real-time Messaging](https://slack.engineering/real-time-messaging/)** — Slack, 2023. **What happened.** Slack describes how a message reaches every open window of a channel, across many regions. **Why it matters here.** It is a complete fan-out path with a separate place for each reader's connection. **Look for** Which kind of server holds a user's subscriptions, and which kind holds a channel's history?
- **[Intelligent, automatic restarts for unhealthy Kafka consumers](https://blog.cloudflare.com/intelligent-automatic-restarts-for-unhealthy-kafka-consumers/)** — Cloudflare, 2023. **What happened.** Some readers looked healthy to the monitoring but had stopped making progress. **Why it matters here.** A connection that is open does not mean that events are being read. **Look for** Which signal replaced the simple health check?

## Lesson 03 — Order

- **[Should You Put Several Event Types in the Same Kafka Topic?](https://www.confluent.io/blog/put-several-event-types-kafka-topic/)** — Martin Kleppmann at Confluent, 2018. **What happened.** Teams that split their events by type found that a reader could see an address change for a customer who did not exist yet. **Why it matters here.** It explains the scope of order with one customer's life. **Look for** Why does a timestamp on each event not solve it?
- **[Using Apache Kafka to process 1 trillion inter-service messages](https://blog.cloudflare.com/using-apache-kafka-to-process-1-trillion-messages/)** — Cloudflare, 2022. **What happened.** A growing message system showed uneven load between partitions, hidden dependencies between teams and disagreements about format. **Why it matters here.** It touches both this Lesson and the next. **Look for** What did they do so that every topic has a known owner?

## Lesson 04 — Changing events

- **[Schema Evolution and Compatibility for Schema Registry on Confluent Platform](https://docs.confluent.io/platform/current/schema-registry/fundamentals/schema-evolution.html)** — Confluent, undated. **What happened.** The manual turns "which side do we update first?" into named rules. **Why it matters here.** It gives you the exact words for the two directions in the Lesson. **Look for** Under which rule may you update the publishers first?
- **[Schema evolution in Avro, Protocol Buffers and Thrift](https://martin.kleppmann.com/2012/12/05/schema-evolution-in-avro-protocol-buffers-thrift.html)** — Martin Kleppmann, 2012. **What happened.** The author encodes one small record in three formats and then changes its fields. **Why it matters here.** You can see in the bytes why adding a field is easy and reusing one is not. **Look for** How does an old reader skip a field it has never seen?

## Lesson 05 — Reading again

- **[The Log: What every software engineer should know about real-time data's unifying abstraction](https://web.archive.org/web/20240105095933/https://engineering.linkedin.com/distributed-systems/log-what-every-software-engineer-should-know-about-real-time-datas-unifying)** — Jay Kreps at LinkedIn, 2013, archived copy. **What happened.** One of Kafka's authors explains how a simple list became the way LinkedIn moves data between its systems. **Why it matters here.** It starts from the same list and bookmarks as the Lesson. Read Part One and Part Two only. **Look for** How many connections do many systems need with a log between them, and how many without?
- **[Publishing with Apache Kafka at The New York Times](https://www.confluent.io/blog/publishing-apache-kafka-new-york-times/)** — The New York Times, 2017. **What happened.** The newspaper put every article since 1851 into one log, and lets each service build its own store from it. **Why it matters here.** It is replay as a daily tool, with retention set to "for ever". **Look for** Why does this log have a single partition, and why is that not a problem for them?
- **[How to Choose the Number of Topics/Partitions in a Kafka Cluster?](https://www.confluent.io/blog/how-choose-number-topics-partitions-kafka-cluster/)** — Confluent, 2015. **What happened.** One of Kafka's authors lists what every extra partition gains and costs. Its numbers are old, the reasoning is not. **Why it matters here.** You choose this number before you know the load. **Look for** What may happen to events with the same key when you add partitions later?

## Lesson 06 — A second model for reading

- **[CQRS](https://martinfowler.com/bliki/CQRS.html)** — Martin Fowler, 2011. **What happened.** The author explains the pattern and then reports that most uses he had met went badly. **Why it matters here.** It gives the definition and the warning on one page. **Look for** What does he suggest when only a few questions are too heavy for your main system?
- **[Don't Let the Internet Dupe You, Event Sourcing is Hard](https://chriskiehl.com/article/event-sourcing-is-hard)** — Chris Kiehl, 2019. **What happened.** A developer led a team through a year of building an event-sourced system and wrote down every surprise. **Why it matters here.** It is one person's experience, and it tests each promise you have heard. **Look for** Which advertised benefit did he never get to use?
- **[Event Sourcing pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing)** — Microsoft, undated. **What happened.** The guide describes the pattern and says that ordinary data management is enough for most systems. **Why it matters here.** Its list of considerations is a checklist for your exercise. **Look for** Which two ways does it give to handle a request to delete personal data?

## After the Tasks

These show how real systems handle readers that fall behind. Read them after your own attempt.

- **[Slow Consumers](https://docs.nats.io/learn/resilient-clients/slow-consumers)** — NATS, undated. **What happened.** The manual sizes a buffer for a warehouse that cannot keep up with orders, and shows how drops become visible. **Why it matters here.** It reveals a full slow-consumer policy close to your Task. **Look for** Which client library never drops, and what is the risk?
- **[How LinkedIn customizes Apache Kafka for 7 trillion messages per day](https://www.linkedin.com/blog/engineering/open-source/apache-kafka-trillion-messages)** — LinkedIn, 2019. **What happened.** At that size, ordinary operations such as replacing a server became slow enough to need changes to Kafka itself. **Why it matters here.** It shows what remains hard when the topic model is settled. **Look for** When do they put a fix into their own version before offering it to the open project?
