---
mdx:
  format: md
---

# Lesson 01 — Why two shoppers reach different addresses

> **Chapter 02** · **Phase 1 (Learn-First Gate)** · **Estimated time**: 20 min

## 1. PulseShop incident

At noon the team moves the catalogue to a new server. A shopper on mobile data gets the new page. Her laptop on Wi-Fi reaches yesterday's server. Both use `https://shop.example.com/p/7?size=M#reviews`. Can both devices be working correctly?

## 2. Why names need a lookup

A **URL** is a web address identifying a resource. Here `https` chooses secure web communication, `shop.example.com` names the host, `/p/7` is the path, `size=M` is the query, and `reviews` identifies a place within the page. The browser keeps the fragment after `#` local.

The network needs an **IP address**, a numeric destination it can route traffic toward. IPv4 addresses are the shorter, older form, such as `192.0.2.10`. IPv6 addresses are longer, such as `2001:db8::10`. The **Domain Name System (DNS)** lets the operator change addresses without changing every link. It looks up the host name. The path and query will matter later, when requesting the product.

## 3. Who knows the answer?

A **cache** stores a previous result for possible reuse. A typical lookup starts in the browser or operating system. On a miss, a **recursive resolver** does the remaining work on the client's behalf. Imagine it knows how to contact the DNS root but has no cached answers for this name. Names form a tree, read from right to left. Different operators run different parts.

```text
.                      root operators
└─ com                 the operator of the top-level domain "com"
   └─ example.com      PulseShop, or a DNS company it pays
      └─ shop          one name inside PulseShop's part
```

A **top-level domain** is the last label of a name, such as `com` or `in`. Handing part of it to another operator's servers is called **delegation**. A server that publishes the records for its own part is **authoritative** for that part. The browser asks only the resolver. The resolver asks everyone in this table.

| Who the resolver asks | What it learns |
| --- | --- |
| Root server | Which name servers cover the top-level domain `com` |
| A `com` server | Which servers publish answers for `example.com` |
| An authoritative server for `example.com` | An address for `shop.example.com`, assuming no further delegation or alias |

The first two replies above are **referrals**. They provide directions to another authority. The portion of the tree that an authoritative server publishes is called a **zone**. Each published fact is a **record** with a type.

![Sequence of a DNS lookup with an empty cache. The browser asks the resolver. The resolver asks the root, then a com server, and gets a referral from each. It then asks an example.com server and gets the address, which it returns to the browser.](../figures/02-01-lookup.svg "The browser asks one question. The resolver does the walking, one level of the name at a time.")

| Record | What it holds |
| --- | --- |
| `NS` | The name of a server that publishes a zone |
| `A` | An IPv4 address |
| `AAAA` | An IPv6 address |
| `CNAME` | An alias, meaning another name to look up instead |

Following an alias may require additional lookups. The original URL host still matters for identity checks.

A **time to live (TTL)** sets a reuse lifetime in seconds. A resolver with a fresh address can skip the entire chain. With only the delegation cached, it can go directly to the relevant authority. Each record set can have a different clock. A resolver normally returns the remaining lifetime to its caller.

## 4. Work through a cutover

**Theoretical example** with an accurate clock, immediate authoritative update and a new connection for each visit. Exclude **prefetching** (refreshing a record before it expires) and **stale serving** (returning an expired record under a fallback policy). The addresses are examples only.

```text
11:58:00  Resolver A stores 192.0.2.10 with TTL 300 s
12:00:00  Operator publishes 192.0.2.20 with TTL 30 s
12:00:10  Resolver B has no address cached and learns .20
12:01:00  Resolver A still has 120 s of normal reuse for .10
12:03:00  A's old entry expires. Its next query needs a fresh answer.
```

The change at noon cannot edit A's existing entry. To shorten that window, publish a lower TTL far enough ahead for the previous lifetime to elapse. Keep serving the old address during the transition. Existing connections can outlive a DNS entry.

![Timeline of a DNS change at noon. The published address changes at once. Resolver A stored the old address at 11:58 and keeps using it until 12:03. Resolver B had nothing cached and learns the new address.](../figures/02-01-cutover.svg "For three minutes both answers are in use, and both resolvers are behaving correctly.")

## 5. What makes this model incomplete?

- Shorter lifetimes cost more lookups and increase dependence on working DNS servers. Some resolvers can serve expired records during failures under a defined stale-answer policy.
- TTL does not bound how fast traffic moves. Some resolvers enforce a minimum lifetime. Some applications look up an address once and keep it until they restart. Changing DNS is therefore a slow and uneven way to escape a dead server.
- A missing name (`NXDOMAIN`) or a name with no record of a requested type (`NODATA`) can also be cached. Creating a record may leave a temporary negative answer in place.
- One name may deliberately return several addresses or different regions. Browsers can overlap IPv4 and IPv6 attempts. A successful DNS answer alone says nothing about service health.

## 6. Knowledge Check

1. Which parts of the example URL must the DNS resolver know? Which part stays in the browser even during the web request?
2. A resolver knows the authoritative servers for a zone but has no address for the host. Which lookup steps can it skip, and why?
3. A resolver stores an address at 09:00:00 for 180 seconds. At 09:01:00 the operator publishes a new address with TTL 10. What could the resolver return at 09:02:30? Give your assumptions.

## 7. Micro-exercise

Draw two timelines for a newly published `offers.example.com`. Resolver A cached a missing-name answer for 90 seconds just before publication. Resolver B starts empty. Mark what each shopper might observe after 30 and 100 seconds.

## 8. Feedback and correction

Submit your reasoning and `READY`. If the timeline jumps directly to the new address, identify which party could have told each cache about the change. Correct the trace before moving on.

Evidence for this Lesson
