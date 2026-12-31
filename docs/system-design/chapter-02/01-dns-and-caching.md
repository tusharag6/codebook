---
sidebar_label: "01 · DNS and caching"
mdx:
  format: md
---

# Lesson 01 — Why two shoppers reach different addresses

> **Chapter 02** · **Phase 1 (Learn-First Gate)** · **Estimated time**: 40 min

## 1. PulseShop incident

At noon the team moves the catalogue to a new server. A shopper on mobile data gets the new page. Her laptop on Wi-Fi reaches yesterday's server. Both use `https://shop.example.com/p/7?size=M#reviews`. Can both devices be working correctly?

By the end of this Lesson you can answer that, step by step.

## 2. Why names need a lookup

### Four words first

- A **server** is a computer running a program that waits for requests and answers them. PulseShop's catalogue lives on one.
- A **client** is whatever sends the request. Here it is the shopper's browser.
- A **request** is the message that asks for something, such as "send me product 7".
- A **response** is the answer that comes back.

So visiting a web page means: your browser (client) sends a request across a network to PulseShop's computer (server), and that computer sends a response back.

### Reading the address she typed

A **URL** is a web address identifying one thing you want. Split hers into parts.

| Part | Name | What it says |
| --- | --- | --- |
| `https` | scheme | Use the secure web rules (Lesson 03 explains them) |
| `shop.example.com` | host name | Which service to talk to |
| `/p/7` | path | Which thing on that service: product 7 |
| `size=M` | query | Extra detail about what you want: size M |
| `#reviews` | fragment | A spot inside the page to scroll to |

The browser keeps the fragment to itself. It is never sent to the server, because scrolling is the browser's job.

### The problem

The network cannot deliver anything to `shop.example.com`. It delivers to an **IP address**, a number that identifies where to send data. Think of the host name as a contact's name in your phone, and the IP address as the phone number. You pick the name, and the phone dials the number.

There are two kinds of address. **IPv4** is the older, shorter form, such as `192.0.2.10`: four numbers from 0 to 255. **IPv6** is longer, such as `2001:db8::10`, and exists because the world was running out of IPv4 addresses.

Why not put the number in the link? Then moving to a new server would break every saved bookmark, search result and advert. A name lets PulseShop change the number while the link stays the same.

The **Domain Name System (DNS)** is the system that turns a host name into an address. It looks up only the host name. It never sees `/p/7` or `size=M`. Those matter later, when the browser asks the server for the product.

## 3. Who knows the answer?

### Nobody has the whole list

No single computer holds every name on the internet. The list would be huge and change every second. Instead the work is split up, and each operator looks after its own part.

Read a name from right to left and you walk down a tree.

```text
.                      root operators
└─ com                 the operator of the top-level domain "com"
   └─ example.com      PulseShop, or a DNS company it pays
      └─ shop          one name inside PulseShop's part
```

A **top-level domain** is the last label of a name, such as `com` or `in`. When one operator hands part of the tree to another operator's servers, that is called **delegation**. The `com` operator does not know the address of `shop.example.com`. It knows who does.

A server that holds the official answers for its part of the tree is **authoritative** for that part. The part it publishes is called a **zone**.

### The helper that does the walking

Your laptop does not walk the tree itself. It asks a **recursive resolver**: a server, often run by your internet provider or a public DNS service, whose job is to find the answer for you.

A **cache** is a saved copy of an earlier answer, kept so the work is not repeated. Your browser, your operating system and the resolver each have one. The lookup goes like this.

1. The browser checks its own cache. The operating system checks its cache.
2. If both have nothing (a **miss**), they ask the resolver.
3. The resolver checks its cache. If it has a usable answer, it returns it and you are done.
4. If not, the resolver walks the tree, as in the table below.

| Who the resolver asks | What it asks, in plain words | What it learns |
| --- | --- | --- |
| Root server | "Where is `shop.example.com`?" | "I don't know. These servers cover `com`." |
| A `com` server | The same question | "I don't know. These servers publish `example.com`." |
| An authoritative server for `example.com` | The same question | "It is at this address." |

The first two replies are **referrals**: directions to someone closer to the answer. Only the third is the answer itself. This assumes there is no further delegation or alias.

![Sequence of a DNS lookup with an empty cache. The browser asks the resolver. The resolver asks the root, then a com server, and gets a referral from each. It then asks an example.com server and gets the address, which it returns to the browser.](../figures/02-01-lookup.svg "The browser asks one question. The resolver does the walking, one level of the name at a time.")

### What an answer looks like

Each published fact is a **record**. A record has a name, a type and a value.

These rows show record types one at a time. The `CNAME` row is an **alternative** setup for `shop.example.com`: a name that has a `CNAME` cannot also publish its own `A` or `AAAA` records.

| Type | What the value holds | Example |
| --- | --- | --- |
| `A` | An IPv4 address | `shop.example.com` → `192.0.2.10` |
| `AAAA` | An IPv6 address | `shop.example.com` → `2001:db8::10` |
| `CNAME` | An alias: another name to look up instead | `shop.example.com` → `shop.host.example.net` |
| `NS` | The name of a server that publishes a zone | `example.com` → `ns1.example.net` |

A `CNAME` can mean more lookups, because the new name needs its own answer. The browser still remembers you asked for `shop.example.com`. That matters for security in Lesson 03.

### How long a copy may be used

A saved answer cannot be kept forever, or nobody could ever move. So each record carries a **time to live (TTL)**: the number of seconds a copy may be reused. TTL 300 means "you may reuse this for 300 seconds, then ask again".

Three details:

- The clock starts when that cache fetched the record, not when the operator published it.
- A resolver that passes on a saved answer normally reports the seconds **remaining**, not the original number.
- Different records have different TTLs. A resolver can forget an address but still remember who is authoritative, and then it starts the walk partway down.

## 4. Work through a cutover

A **cutover** is the moment you switch from the old server to the new one.

**Theoretical example.** Assume accurate clocks, an instant update on the authoritative server, and a new connection for each visit. Ignore **prefetching** (refreshing a record before it expires) and **stale serving** (returning an expired record as a backup). The addresses are examples only.

```text
11:58:00  Resolver A stores 192.0.2.10 with TTL 300 s
12:00:00  Operator publishes 192.0.2.20 with TTL 30 s
12:00:10  Resolver B has no address cached and learns .20
12:01:00  Resolver A still has 120 s of normal reuse for .10
12:03:00  A's old entry expires. Its next query needs a fresh answer.
```

Walk through Resolver A's arithmetic:

1. It stored the answer at 11:58:00.
2. TTL 300 s is 5 minutes.
3. 11:58:00 + 5 min = 12:03:00. That is when the copy expires.
4. At 12:01:00 it has 12:03:00 − 12:01:00 = 120 s left.

The publish at noon does not reach into Resolver A and erase anything. DNS has no "everybody forget this" message. A only learns the new address when its own copy runs out and it asks again.

The new TTL of 30 also does not shorten A's copy. A has never seen the new record.

So the shopper's two devices can both be correct: they may be using different resolvers, each with its own saved copy and its own clock.

![Timeline of a DNS change at noon. The published address changes at once. Resolver A stored the old address at 11:58 and keeps using it until 12:03. Resolver B had nothing cached and learns the new address.](../figures/02-01-cutover.svg "For three minutes both answers are in use, and both resolvers are behaving correctly.")

### How to plan a move

1. Well before the move, lower the TTL (for example from 300 to 30).
2. Wait at least the old TTL, so every copy that says 300 has expired.
3. Change the address.
4. Keep the old server running for a while.

Step 4 matters because an already-open connection keeps talking to the old address. DNS is consulted when a connection is **made**, not for every message sent on it.

### Try it on your computer

In PowerShell, run `Resolve-DnsName example.com -Type A`. You will see one or more rows with a `TTL` and an `IPAddress`. Run it again a few seconds later. If your machine answered from its cache, the TTL has counted down.

## 5. What makes this model incomplete?

**Misconception: "The TTL is 30, so everyone moves within 30 seconds."** No.

- Some resolvers enforce their own minimum lifetime.
- Some programs look up an address once and keep it until they restart.
- Some resolvers may serve an expired record when they cannot reach the authoritative server, under a defined stale-answer policy.

Changing DNS is therefore a slow and uneven way to escape a dead server.

**The trade-off.** A short TTL lets you change sooner, but causes more lookups and makes you depend more on DNS being up. A long TTL does the reverse.

**"No such name" is cached too.** If a name does not exist, the answer is called `NXDOMAIN`. If the name exists but has no record of the type you asked for, it is called `NODATA`. Both can be saved. So creating a record may not be visible at once to someone who asked a moment too early.

**An answer is not a health check.** One name may return several addresses, or different ones by region. A browser may try IPv4 and IPv6 at overlapping times. A successful DNS answer only means "here is an address". It does not mean the server there is working.

## 6. Knowledge Check

1. Which part (or parts) of the example URL must the DNS resolver know? Which part stays in the browser even during the web request?
2. A resolver knows the authoritative servers for a zone but has no address for the host. Which lookup steps can it skip, and why?
3. A resolver stores an address at 09:00:00 for 180 seconds. At 09:01:00 the operator publishes a new address with TTL 10. What could the resolver return at 09:02:30? Give your assumptions.

## 7. Micro-exercise

Draw two timelines for a newly published `offers.example.com`: Resolver A cached a missing-name answer for 90 seconds just before publication, and Resolver B starts empty; mark what each shopper might observe after 30 and 100 seconds, and write one sentence under each mark saying which cache gave that answer.

## 8. Feedback and correction

Submit your answers, your two timelines and `READY`; if a timeline jumps directly to the new address, identify which party could have told each cache about the change, and correct the trace before moving on. Evidence for this Lesson
