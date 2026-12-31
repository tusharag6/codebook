---
sidebar_label: "02 · Choosing a peer"
mdx:
  format: md
---

# Lesson 02 — Equal turns, unequal work

> **Chapter 05** · **Phase 1** · **Estimated time**: 35 min

## 1. The dashboard looks balanced

At PulseShop, two identical workers each received two requests. One is still busy after the other has gone idle. A worker here means an application instance that can serve a request. A **peer** is one candidate in the balancer's list of upstream servers.

What did the dashboard count, and what did it miss?

## 2. Why a selection rule exists

Picture a supermarket where a greeter sends each shopper to a checkout. The greeter can count how many people were sent to each till. The greeter cannot see how full each trolley is. Every rule below is a different thing the greeter might look at.

After deciding which service a request needs, you may have several eligible instances. A selection rule distributes work without asking a human to assign every arrival. The rule can only use signals it can observe. A count of starts, a count of active connections and the amount of computation left describe different things.

## 3. Three ways to choose

An **eligible** peer is one currently allowed to receive work.

### Round robin: take turns

**Round robin** gives eligible peers turns in a repeating order: East, West, East, West. With equal weights and stable membership (no peers added or removed), it spreads the number of assignments evenly over complete rounds. It knows nothing about their duration.

### Weighted round robin: unequal turns

**Weighted round robin** gives a peer a larger target share. With weights 2 and 1 the target over many assignments is about two thirds and one third. The weights express relative capacity, not a mandatory three-request sequence. A capacity estimate can go stale after a release.

For example, give a big machine weight 2 and a small one weight 1. Over 6 requests the big one gets about 4 and the small one about 2. The same total could arrive in more than one order.

### Least connections: ask who is busy

**Least connections** favors peers with fewer active connections. NGINX, a widely used reverse proxy and load balancer (Lesson 03), also divides by the weight: a weight 2 peer with 3 active connections scores 1.5 and beats a weight 1 peer with 2. Long work stays visible to the next decision, but the count can still mislead. An idle connection is doing no work. A connection to a slow phone holds a place while doing almost nothing. One HTTP/2 connection can carry many requests at once.

## 4. Work the timeline

This is a **theoretical estimate** for an invented workload. Assume one active upstream connection per unfinished request, no queue, no retries, equal weights and completion events before new arrivals at the same time.

| Arrival | Time | Service duration | Round robin assignment | Finish |
| --- | --- | --- | --- | --- |
| A | 0 ms | 90 ms | East | 90 ms |
| B | 1 ms | 5 ms | West | 6 ms |
| C | 7 ms | 80 ms | East | 87 ms |
| D | 8 ms | 4 ms | West | 12 ms |

### Read the first three rows slowly

- A arrives at 0 and goes to East. It needs 90 ms, so it finishes at `0 + 90 = 90`.
- B arrives at 1 and goes to West. It finishes at `1 + 5 = 6`.
- C arrives at 7. The turn is East's, so East gets it, although East is still busy with A.

At 7 ms, B has finished and A has 83 ms left. East receives C even though West is idle. At 12 ms, just after D finishes, each peer has started two requests. East still has two unfinished (A and C) and West has none. Now add up how long each request took, in **connection-milliseconds** (one connection busy for 1 ms counts as 1, like worker-minutes). East's total is `90 + 80 = 170` and West's is `5 + 4 = 9`. A and C overlap, so 170 is total work, not 170 ms on the clock.

Equal counts, very unequal work. That is what the dashboard missed: it counted **starts**, not **time spent busy**.

Least connections would have looked at C's arrival and seen East with one active connection and West with none, so C would have gone to West.

![Round robin on two workers. East works on A from 0 to 90 milliseconds and also on C from 7 to 87. West only has B from 1 to 6 and D from 8 to 12, then sits idle.](../figures/05-02-turns.svg "Time in milliseconds. Each worker got two requests, so the counts look equal. The two small blue boxes are B and D.")

## 5. When the signal misleads

Least connections could choose a machine running one expensive report over another running three tiny lookups. A new peer with zero connections can attract a rush before its caches warm up. If all requests are equally short, extra state may buy little.

### Sticky sessions

Sometimes a peer remembers something about a shopper, such as a cart held in its memory. Then the shopper's next request should reach the same peer.

**Affinity**, also called sticky sessions, means trying to return a client to the same peer. A cookie can carry a routing token that names the peer.

The client's address can serve instead. A **hash** is a repeatable calculation that maps an input such as an IP address to a value used to choose a peer. Many shoppers behind one shared address can land together, and moving networks can change their assignment. NGINX `ip_hash` uses the first three parts of an IPv4 address as the key (`192.0.2` in `192.0.2.10`). Different addresses with that prefix normally go to the same available peer. Losing that peer can expose any cart stored only in its memory.

A hash in miniature, with a made-up rule: take the last digit of a shopper number and divide by 2. Remainder 0 goes to East, remainder 1 goes to West. Shopper 14 ends in 4, so always East. Shopper 27 ends in 7, so always West. No list of who went where is needed. The catch: add a third peer, "divide by 3", and many shoppers suddenly move. Chapter 11 deals with that.

## 6. Knowledge Check

1. At 8 ms in the trace, immediately before D arrives, how many active connections does each peer have? Show which completions you counted.
2. If you reroute C to the least busy peer at 7 ms, which later decision becomes a tie? Why does that change the trace?
3. A branch office shares one public address. What might go wrong with affinity based on client IP?
4. Name a workload where a connection count is a poor estimate of remaining work. What would you measure alongside it?

## 7. Micro-exercise

At 8 ms, suppose East has one job with 82 ms left and West has one with 3 ms left. Least connections breaks a tie in favor of East. Each machine handles only one job at a time. Predict the waiting time for a new job under that rule and under a rule that knows remaining work. State what the proxy would need to know to implement the second rule.

## 8. Feedback and correction

Show your event order before READY. If two traces differ, first check whether they use the same tie rule and the same definition of active.
