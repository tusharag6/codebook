---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 10 — Further reading

Pick one question after each Lesson and check your answer against the linked source. Optional, never required for READY.

## Lesson 01 — Memory limits

- **[Key eviction](https://redis.io/docs/latest/develop/reference/eviction/)** — Redis, undated. **What happened.** Redis, a network service that stores named values in memory, documents what its memory limit counts and what happens on the next write after the limit is reached. **Why it matters here.** A configured limit and the memory used by the whole process are different numbers. **Look for** Which memory is left out of the comparison with the limit?
- **[Feature flags recurring outages](https://posthog.com/handbook/company/post-mortems/2025-10-21-feature-flags-recurring-outages)** — PostHog, 2025. **What happened.** PostHog, a product analytics company, had four incidents in ten days. In the first, misses copied full records from the database into Redis during a burst of parallel requests, and Redis ran out of memory. **Why it matters here.** Fills can be the traffic that exhausts the cache. **Look for** Why did errors continue after the faulty release was rolled back?

## Lesson 02 — Remembering recent use

- **[Caches: LRU v. random](https://danluu.com/2choices-eviction/)** — Dan Luu, undated. **What happened.** The author measures several eviction policies on processor caches, including one that picks two items at random and removes the older. **Why it matters here.** Recency is a guess about the future, and the best guess depends on the workload and the size. **Look for** When does strict recency lose to a random choice?
- **[An analysis of Facebook photo caching](https://engineering.fb.com/2014/02/27/web/an-analysis-of-facebook-photo-caching-2/)** — Facebook, 2014. **What happened.** Facebook replayed recorded photo requests against several replacement rules and cache sizes. **Why it matters here.** Holding the trace fixed lets you separate the value of recency from the effect of extra capacity. **Look for** Did changing the eviction rule help equally at the edge and the origin?

## Lesson 03 — Neighbours in a list

- **[Linked Lists in Linux](https://www.kernel.org/doc/html/latest/core-api/list.html)** — Linux kernel documentation, undated. **What happened.** The Linux kernel uses one shared doubly linked list in many places. The guide shows with diagrams how entries are added and removed. **Why it matters here.** The code is C, but the diagrams show the neighbours that you drew by hand. **Look for** What does the kernel do to the references of an entry it has just removed, and why?
- **[Map - JavaScript | MDN](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Map)** — MDN, undated. **What happened.** The JavaScript reference documents `Map` keys, lookup behavior and iteration order. **Why it matters here.** It shows what you may assume about `Map` lookup cost and reminds you not to lean on its built-in order for this Task. **Look for** What average lookup performance does the reference describe without promising exact O(1)?

## Lesson 04 — One-time visitors

- **[Why We Started Putting Unpopular Assets in Memory](https://blog.cloudflare.com/why-we-started-putting-unpopular-assets-in-memory/)** — Cloudflare, 2020. **What happened.** Cloudflare, which keeps copies of websites near visitors, found many stored files were never read again. It now holds new files in memory first and writes to disk only those requested often enough. **Why it matters here.** This tackles the export problem at admission, before eviction has to choose. **Look for** What did the team give up to get fewer disk writes?
- **[FIFO queues are all you need for cache eviction](https://s3fifo.com/blog/2023/08/01/fifo-queues-are-all-you-need-for-cache-eviction/)** — S3-FIFO authors, 2023. **What happened.** Researchers replayed 6,594 recorded request traces and proposed a small first queue that quickly drops items requested once. **Why it matters here.** You can compare its reasoning with your own replay of the short scan. **Look for** Why does a shorter stretch of traffic contain a larger share of one-time items?

## After the Tasks

- **[Design of a Modern Cache](https://highscalability.com/design-of-a-modern-cache/)** — Benjamin Manes, 2016. **What happened.** The author of the Caffeine library explains how it combines recency with an approximate count of past requests. The post also discusses how to structure the bookkeeping. **Why it matters here.** Read it after your attempt because it discusses designs for the operations you build. **Look for** Why does a brand new item get some protection before its count is compared?
- **[Random notes on improving the Redis LRU algorithm](https://antirez.com/news/109)** — Salvatore Sanfilippo, undated. **What happened.** The creator of Redis explains why it compares a few randomly chosen keys instead of tracking an exact order for all of them. **Why it matters here.** Wait until after Task 1 because the post explains exact LRU bookkeeping. An approximate policy trades some accuracy for less memory and work. **Look for** What does the later version keep between evictions that the first version threw away?
