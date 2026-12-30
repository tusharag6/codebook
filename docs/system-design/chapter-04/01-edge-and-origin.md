---
mdx:
  format: md
---

# Lesson 01 — Where does an image come from?

> **Chapter 04** · **Phase 1 (Learn-First Gate)** · **Estimated time**: 15 min

## 1. PulseShop incident

A product photo becomes popular overseas. The server still has enough processing capacity, but distant shoppers wait on every network round trip. The photo accounts for most outgoing bytes. Would moving a copy closer to shoppers also protect the server?

## 2. Why location matters

The **origin** is the source server for the photo. A **content delivery network (CDN)** operates distributed servers called **edges** where it can keep copies. A **point of presence (PoP)** is a site containing such infrastructure. Routing may use DNS answers or network paths to select a site. The best-connected site can differ from the geographically closest one.

A **hit** means the cache can serve this request from a stored response. On a **miss**, it must obtain a response elsewhere. A browser can have its own copy and skip the CDN entirely. A CDN sees only requests that reach it.

## 3. Who initiates the copy?

| Model | When bytes move | Trade-off |
| --- | --- | --- |
| Push | A publisher uploads a release to the delivery service ahead of user demand. | Publication must succeed and storage is needed even for unpopular assets. Check where the provider actually replicates them. |
| Pull | An edge fetches eligible content when a request needs it. | A first visitor can pay the latency of a miss. Many sites may independently fetch the same file. |

The two can coexist. An upload can populate provider storage while individual sites still fill on demand. Uploading a photo gives no universal guarantee that every edge is warm. An edge can also **evict** a copy, meaning it discards it early to free space.

## 4. Follow the bytes

**Theoretical estimate.** Take 1,000 requests reaching an edge for one 200 kB photo. Of these, 950 are full hits and 50 each fetch a full photo from the origin. Ignore headers, compression, retries, browser caching and other tiers. Use decimal units, with 1,000 kB per MB.

![A shopper asks the edge for a photo. If the edge has a reusable copy it returns it. On a miss it fetches the photo from the origin first. The edge sends shoppers 200 megabytes in total, and the origin sends the edge only 10.](../figures/04-01-bytes.svg "950 of 1,000 requests stop at the edge. The other 50 go to the origin and come back through the edge.")

The **request hit ratio** is `950 / 1,000 = 95%`. Origin body traffic is `50 × 200 kB = 10 MB`. Shoppers still receive `1,000 × 200 kB = 200 MB` in total. The CDN changes who sends the bytes. It does not shrink the image. With unequal file sizes, the fraction of requests served locally can differ greatly from the fraction of bytes served locally.

## 5. What a hit ratio can hide

- **A day can look fine and one second can be terrible.** A daily hit ratio of 99% does not show that 500 requests missed in the same second, just after the photo expired. All of them may go to the origin.
- **Misses can share.** With **request collapsing**, requests for the same file wait for one fetch instead of starting their own.
- **Sites can share too.** An **origin shield** is an extra cache between the edge sites and the origin. If ten sites miss, the shield can turn that into one fetch.
- **A shield is not free.** It adds a stop on the way, it costs money, and many sites now depend on it. It also helps only if the sites really ask it for the same thing. Different cache keys or other network paths can prevent that.

![Three edge sites miss at the same moment. All three ask the origin shield, which sends a single fetch to the origin.](../figures/04-01-shield.svg "Three misses for the same file, one fetch from the origin. The shield is also one more stop, and one more thing that can fail.")

## 6. Knowledge Check

1. What does a publisher control with push delivery, and what might still make a shopper's first request slow?
2. A cache hits on 99 one-kilobyte icons and misses on one 5 MB photo. Compare request hits and byte savings. State your unit convention.
3. Which conditions must hold for a shield to combine misses for one file? Give a case where its extra hop buys little.

## 7. Micro-exercise

Draw two sites receiving three simultaneous requests each for the same public image. Count origin fetches assuming an empty cache and no collapsing, then collapsing per site, then a shared shield able to combine all equivalent requests. Label the assumptions behind each count.

## 8. Feedback and correction

Submit the three counts and `READY`. If you estimated traffic by multiplying the hit percentage by total bytes, check whether every request was for the same size response. Evidence for this Lesson
