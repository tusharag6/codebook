---
sidebar_label: "01 · Edge and origin"
mdx:
  format: md
---

# Lesson 01 — Where does an image come from?

> **Chapter 04** · **Phase 1 (Learn-First Gate)** · **Estimated time**: 30 min

## 1. PulseShop incident

A product photo becomes popular overseas. The server still has enough processing capacity, but distant shoppers wait on every network round trip. The photo accounts for most outgoing bytes. Would moving a copy closer to shoppers also protect the server?

## 2. Why location matters

### Distance costs time

Data travels fast, but not instantly. A message from a shopper on another continent to PulseShop's server and back can take a few hundred milliseconds. Chapter 02 showed that a new connection needs several such round trips before the first byte arrives. A nearer server shortens every one of them.

Think of a popular book kept only in one library in another city. Everyone travels there. Put copies in local branches and most people walk a few minutes.

### The words

A **cache** is a place that keeps a copy of an answer so it can be used again.

| Term | Plain meaning |
| --- | --- |
| **Origin** | PulseShop's own server: the source of the real photo |
| **Content delivery network (CDN)** | A company's many servers around the world that keep copies for you |
| **Edge** | One of those servers, close to shoppers |
| **Point of presence (PoP)** | A site (a building) that holds edge servers |
| **Hit** | The cache already has a usable copy and answers from it |
| **Miss** | It does not, so it must fetch the answer from somewhere else |

How is a shopper sent to a nearby site? Through DNS answers or network routing. The best-connected site can differ from the one closest on a map.

The browser is a cache too. If it has its own usable copy, it contacts nobody, and the CDN never sees that request.

## 3. Who initiates the copy?

| Model | When bytes move | Trade-off |
| --- | --- | --- |
| Push | A publisher uploads a release to the delivery service ahead of user demand. | Publication must succeed and storage is needed even for unpopular assets. Check where the provider actually replicates them. |
| Pull | An edge fetches eligible content when a request needs it. | A first visitor can pay the latency of a miss. Many sites may independently fetch the same file. |

In short: **push** means "I deliver copies before anyone asks". **Pull** means "fetch it the first time somebody asks, then keep it".

The two can coexist. An upload can populate provider storage while individual sites still fill on demand. Uploading a photo gives no universal guarantee that every edge is **warm** (already holds a copy). An edge can also **evict** a copy, meaning it discards it early to free space.

## 4. Follow the bytes

**Theoretical estimate.** Take 1,000 requests reaching an edge for one 200 kB photo. Of these, 950 are full hits and 50 each fetch a full photo from the origin. Ignore headers, compression (shrinking data before sending), retries, browser caching and other tiers. Use decimal units, with 1,000 kB per MB.

### One request through an edge

1. The shopper asks the edge for the photo.
2. **Hit:** the edge returns its copy. The origin hears nothing.
3. **Miss:** the edge asks the origin, receives the photo, returns it to the shopper and keeps a copy for the next one.

![A shopper asks the edge for a photo. If the edge has a reusable copy it returns it. On a miss it fetches the photo from the origin first. The edge sends shoppers 200 megabytes in total, and the origin sends the edge only 10.](../figures/04-01-bytes.svg "950 of 1,000 requests stop at the edge. The other 50 go to the origin and come back through the edge.")

### The arithmetic

The **request hit ratio** is the share of requests answered from the cache.

```text
request hit ratio   = 950 / 1,000          = 95%
bytes from origin   = 50 × 200 kB          = 10 MB
bytes to shoppers   = 1,000 × 200 kB       = 200 MB
```

The origin now sends 10 MB where it would have sent 200 MB. Shoppers still receive all 200 MB. The CDN changes **who sends** the bytes. It does not make the image smaller.

A second measure is the **byte hit ratio**: the share of bytes served from the cache. Here every file is the same size, so it matches the request ratio. With files of different sizes the two can be far apart, so always ask which one a number is.

## 5. What a hit ratio can hide

Say the photo expires and 500 shoppers ask for it in the same second. If all 500 arrive before the first refill finishes, and the edge does not combine misses, all 500 can reach the origin. This pile-up is why the items below matter.

- **A day can look fine and one second can be terrible.** A daily hit ratio of 99% does not show that 500 requests missed in the same second, just after the photo expired. All of them may go to the origin.
- **Misses can share.** With **request collapsing**, requests for the same file wait for one fetch instead of starting their own.
- **Sites can share too.** An **origin shield** is an extra cache between the edge sites and the origin. If ten sites miss, the shield can turn that into one fetch.
- **A shield is not free.** It adds a stop on the way, it costs money, and many sites now depend on it. It also helps only if the sites really ask it for the same thing. Different cache keys or other network paths can prevent that.

### Collapsing and shielding, step by step

Without collapsing, at one edge site:

1. The copy has expired. Shopper 1 asks, so the edge goes to the origin.
2. Shopper 2 asks before that answer is back. The edge still has nothing to give, so it goes to the origin too.
3. The same happens for every shopper in that gap.

With collapsing, shopper 2 and everyone after simply wait for shopper 1's fetch and share the answer.

Collapsing works inside one place. A shield moves the meeting point further back, so that **different sites** also meet before they reach the origin.

![Three edge sites miss at the same moment. All three ask the origin shield, which sends a single fetch to the origin.](../figures/04-01-shield.svg "Three misses for the same file, one fetch from the origin. The shield is also one more stop, and one more thing that can fail.")

## 6. Knowledge Check

1. What does a publisher control with push delivery, and what might still make a shopper's first request slow?
2. A cache hits on 99 one-kilobyte icons and misses on one 5 MB photo. Compare request hits and byte savings. State your unit convention.
3. Which conditions must hold for a shield to combine misses for one file? Give a case where its extra hop buys little.

## 7. Micro-exercise

Draw two sites receiving three simultaneous requests each for the same public image. Count origin fetches assuming an empty cache and no collapsing, then collapsing per site, then a shared shield able to combine all equivalent requests. Label the assumptions behind each count.

## 8. Feedback and correction

Submit the three counts and `READY`. If you estimated traffic by multiplying the hit percentage by total bytes, check whether every request was for the same size response. Evidence for this Lesson
