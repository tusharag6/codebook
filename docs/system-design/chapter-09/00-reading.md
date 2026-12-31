---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 09 — Further reading

Pick one question after each Lesson and check your answer against the linked source. Optional, never required for READY.

## Lesson 01 — Hits, misses and deadlines

- **[Simplify, Batch, and Cache: How We Optimized Server-side Storefront Rendering](https://shopify.engineering/simplify-batch-cache-optimized-server-side-storefront-rendering)** — Shopify, 2020. **What happened.** A flash sale sends many requests for the same storefront data. Shopify reused frequent results in each application worker and used Redis, a shared in-memory storage service. **Why it matters here.** A page view can use a local copy without reaching a shared service. **Look for** Which requests can reuse a copy held by one worker?
- **[Eviction](https://github.com/ben-manes/caffeine/wiki/Eviction)** — Caffeine, undated. **What happened.** Caffeine, a Java cache library, offers deadlines measured from the last access or from the last write. **Why it matters here.** The choice determines how long a repeatedly read card remains eligible. **Look for** Which deadline would keep moving if shoppers opened the same card every second?

## Lesson 02 — Writing

- **[TAO: The power of the graph](https://engineering.fb.com/2013/06/25/core-infra/tao-the-power-of-the-graph/)** — Facebook, 2013. **What happened.** Facebook’s engineers had to coordinate writes to a graph of people and connections across many caches. They moved the work into a service called TAO. **Why it matters here.** It gives you a real write-through policy to compare with the editor’s success reply. **Look for** Which system records the lasting copy and which system coordinates the writes?
- **[Read-Through, Write-Through, Write-Behind, and Refresh-Ahead Caching](https://docs.oracle.com/cd/E24290_01/coh.371/e22840/readthrough.htm)** — Oracle, undated. **What happened.** The Oracle Coherence guide contrasts updating storage during a write with queuing writes for later, including combining successive edits to the same key. **Why it matters here.** It separates the write policies from read refresh rules and shows what queued updates trade away. **Look for** What happens to multiple changes to one key while they wait in a write-behind queue?

## Lesson 03 — Refreshing early

- **[Refresh](https://github.com/ben-manes/caffeine/wiki/Refresh)** — Caffeine, undated. **What happened.** Caffeine, a Java caching library, documents a refresh that returns the old value while a new one loads. An item that nobody asks for is simply allowed to expire. **Why it matters here.** This is refresh-ahead with an exact trigger, so you can compare it with your own timeline. **Look for** What must happen before a refresh starts?
- **[Caching challenges and strategies](https://aws.amazon.com/builders-library/caching-challenges-and-strategies/)** — Amazon, 2019. **What happened.** Amazon’s teams describe services that came to depend on their caches. One remedy uses two deadlines, a soft one that prompts a refresh and a hard one that forbids reuse. **Why it matters here.** The gap between the two deadlines is a decision about acceptable age, made before an outage. **Look for** What does a reader receive between the soft and the hard deadline when the source is down?

## Lesson 04 — When an old value returns

- **[Cache made consistent](https://engineering.fb.com/2022/06/08/core-infra/cache-made-consistent/)** — Meta, 2022. **What happened.** Meta shows a delayed fill replacing a newer value, then explains why a version number can fail if the newer copy has already been evicted. **Why it matters here.** It is the same race as the Lesson, seen at a company that measures it continuously. **Look for** How does the checking service avoid reporting a delay that would have fixed itself?
- **[Scaling Memcache at Facebook](https://www.usenix.org/system/files/conference/nsdi13/nsdi13-final170_update.pdf)** — Facebook, 2013. **What happened.** Facebook found that a reader could put an outdated value back into a cache after a writer deleted it. Section 3.2.1 describes granting a reader temporary permission to fill a key. **Why it matters here.** It gives you a concrete way to challenge the delayed fill in the Lesson. **Look for** What happens to a reader’s permission when a delete arrives?

## After the Tasks

- **[IdentityCache: Improving Performance one Cached Model at a Time](https://shopify.engineering/identitycache-improving-performance-one-cached-model-at-a-time)** — Shopify, 2013. **What happened.** Shopify, an online shop platform, built a library that deletes a cached record whenever its database row changes. Developers no longer had to remember the delete. **Why it matters here.** Compare it with the invalidation events that your simulator receives as input. **Look for** When does the delete run relative to the database commit?
- **[Keeping it 100(x) with real-time data at scale](https://www.figma.com/blog/livegraph-real-time-data-at-scale/)** — Figma, 2024. **What happened.** Figma, a design tool, replaced copies that were edited in place with copies that are discarded and queried again. A larger database made the extra queries affordable. **Why it matters here.** A changed limit elsewhere can reverse an earlier caching decision. **Look for** Why does the order of updates matter less after the change?
- **[Stack Overflow: How We Do App Caching - 2019 Edition](https://nickcraver.com/blog/2019/08/06/stack-overflow-how-we-do-app-caching/)** — Nick Craver, 2019. **What happened.** An engineer at Stack Overflow, the question and answer site, describes its two layers of storage, memory on each web server and a shared Redis service. A one-line mistake about deadlines once stopped most keys from being kept on the web servers. **Why it matters here.** Read after Task 1 because it shows cache read code. The shared layer hid that mistake for hours because replies stayed correct and fast. **Look for** Which measurement would have shown the mistake sooner?
- **[Caching strategies for Memcached](https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/Strategies.html)** — Amazon Web Services, undated. **What happened.** The guide compares filling a copy on demand with updating it on every write, using short examples. **Why it matters here.** Read after Task 1 because it includes lookup examples. Its “lazy loading” is the cache-aside policy in Lesson 01. One of its claims, that a write-through copy is never stale, is tested in Lesson 04. **Look for** Which three trips make a miss slower than having no cache?
