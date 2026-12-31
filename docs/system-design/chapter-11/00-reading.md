---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 11 — Further reading

Pick one question after each Lesson and check your answer against the linked source. Optional, never required for READY.

## Lesson 01 — The cost of a changed divisor

- **[Introducing mcrouter: A memcached protocol router for scaling memcached deployments](https://engineering.fb.com/2014/09/15/web/introducing-mcrouter-a-memcached-protocol-router-for-scaling-memcached-deployments/)** — Facebook, 2014. **What happened.** Facebook needed many applications to agree on where a given key belonged across thousands of cache servers. The team moved routing decisions into software called mcrouter. **Why it matters here.** A membership change has consequences for each application sending requests to the pool. **Look for** How does spreading different keys over many servers differ from keeping several copies of one key?
- **[Configuring your ElastiCache client for efficient load balancing (Memcached)](https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/BestPractices.LoadBalancing.html)** — Amazon Web Services, undated. **What happened.** Amazon explains how adding a cache node can redirect requests for values still sitting on the original machines. **Why it matters here.** The examples give you a second way to check the scale of the movement you calculated. **Look for** Which assumption would make the quoted share a poor prediction for a small cache?

## Lesson 02 — Positions on a ring

- **[Consistent Hashing with Bounded Loads](https://research.google/blog/consistent-hashing-with-bounded-loads/)** — Google, 2017. **What happened.** Google researchers added a maximum load per server to ring placement. The video site Vimeo then used the idea and reported that cache bandwidth fell by a factor of almost eight. **Why it matters here.** A ring limits movement but does not limit the load on one owner. **Look for** Where does an item go when its first server is full?
- **[How Discord Scaled Elixir to 5,000,000 Concurrent Users](https://discord.com/blog/how-discord-scaled-elixir-to-5-000-000-concurrent-users)** — Discord, 2017. **What happened.** Discord, a chat service, used a ring to find the machine that owns each chat community. As it grew, the lookup itself became a bottleneck. **Why it matters here.** The placement rule and the cost of consulting it are separate concerns. **Look for** What did the team change so that many processes could read the ring quickly?

## Lesson 03 — Many requests, one key

- **[More Details on Today's Outage](https://engineering.fb.com/2010/09/23/uncategorized/more-details-on-today-s-outage/)** — Facebook, 2010. **What happened.** Every application worker tried to repair the same invalid cached value by querying the database. Errors made the workers delete the copy again, keeping the overload going even after the original fix. The outage lasted about 2.5 hours. **Why it matters here.** A stampede can continue after its first cause is fixed. **Look for** What did the team have to do before the databases could recover?
- **[Sometimes I cache: implementing lock-free probabilistic caching](https://blog.cloudflare.com/sometimes-i-cache/)** — Cloudflare, 2024. **What happened.** The author replaces a lock with a random choice. Each request may refresh early, and the chance rises as the deadline approaches. **Why it matters here.** It offers a way to spread refills without asking a shared coordinator. **Look for** What information does each server need to choose a sensible probability?
- **[How Discord Stores Trillions of Messages](https://discord.com/blog/how-discord-stores-trillions-of-messages)** — Discord, 2023. **What happened.** Bursts of reads for one busy chat channel slowed database work elsewhere. Discord grouped concurrent requests for the same row. **Why it matters here.** Where a request lands affects whether it can join a fetch already in progress. **Look for** Why did the team route related requests together before trying to combine them?

## Lesson 04 — One key at a time

- **[EXPIRE](https://redis.io/docs/latest/commands/expire/)** — Redis documentation, undated. **What happened.** The section “How Redis expires keys” describes two ways in which a key past its deadline is removed. **Why it matters here.** A key can stop answering before its memory is free. **Look for** What happens to an expired key that nobody ever asks for again?
- **[Key eviction](https://redis.io/docs/latest/develop/reference/eviction/)** — Redis documentation, undated. **What happened.** Redis documents how `maxmemory` and `maxmemory-policy` choose keys to remove when memory runs out, using sampling rather than an exact global list. **Why it matters here.** It explains why an `allkeys-lru` eviction can differ from your exact LRU in Chapter 10. **Look for** Which command counter changes when a key leaves because memory is full?

## Lesson 05 — Losing the cache

- **[Slack’s Incident on 2-22-22](https://slack.engineering/slacks-incident-on-2-22-22/)** — Slack, 2022. **What happened.** A routine upgrade replaced cache servers with empty ones, one after another. At peak traffic the hit rate dropped and an expensive query overloaded the database. **Why it matters here.** The same upgrade step had already succeeded twice in the previous week. The third met the day’s peak traffic. **Look for** How did the team let users back in without repeating the overload?
- **[Making the AI Gateway Resilient to Redis Failures](https://docs.litellm.ai/blog/redis-circuit-breaker)** — LiteLLM, 2026. **What happened.** The team behind a gateway for AI models describes a slow Redis as worse than a stopped one. Their gateway now stops calling Redis after repeated failures and tests it again later. **Why it matters here.** The time spent waiting for a sick cache comes out of the fallback’s budget. **Look for** What triggers the first probe after a period of failures?

## After the Tasks

- **[Consistent Hashing](https://tom-e-white.com/2007/11/consistent-hashing.html)** — Tom White, 2007. **What happened.** The author builds a small ring in Java and measures how evenly 10,000 items spread as positions are added. **Why it matters here.** Read it after your attempt because it contains a full implementation. **Look for** How many positions per server gave an acceptable spread in this experiment?
- **[Feature flags recurring outages](https://posthog.com/handbook/company/post-mortems/2025-10-21-feature-flags-recurring-outages)** — PostHog, 2025. **What happened.** An overloaded Redis was shared by the feature flag service and the main application, so trouble in one reached the other. **Why it matters here.** Compare its missing limits with the ones in your lab report. **Look for** Which retries multiplied the number of Redis calls?
- **[libketama: Consistent Hashing library for memcached clients](https://www.metabrew.com/article/libketama-consistent-hashing-algo-memcached-clients)** — Richard Jones, 2007. **What happened.** An engineer behind the music site Last.fm describes choosing a server by remainder. Each time the server list changed, almost the whole cache was lost. **Why it matters here.** Wait until after Task 1 because the article describes implementing placement. It is the incident that this Lesson’s table models. **Look for** Which circumstance would make the replacement unnecessary?
