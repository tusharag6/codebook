---
mdx:
  format: md
---

# Lesson 02 — Equal turns, unequal work

**Chapter 05** · **Estimated time**: 15 min

## 1. The dashboard looks balanced

At PulseShop, two identical workers each received two requests. One is still busy after the other has gone idle. A worker here means an application instance that can serve a request. A **peer** is one candidate in the balancer's list of upstream servers.

What did the dashboard count, and what did it miss?

## 2. Why a selection rule exists

After deciding which service a request needs, you may have several eligible instances. A selection rule distributes work without asking a human to assign every arrival. The rule can only use signals it can observe. A count of starts, a count of active connections and the amount of computation left describe different things.

## 3. Three ways to choose

**Round robin** gives eligible peers turns in a repeating order. With equal weights and stable membership, it spreads the number of assignments evenly over complete rounds. It knows nothing about their duration.

**Weighted round robin** gives a peer a larger target share. With weights 2 and 1 the target over many assignments is about two thirds and one third. The weights express relative capacity, not a mandatory three-request sequence. A capacity estimate can go stale after a release.

**Least connections** favors peers with fewer active connections, accounting for weights in NGINX. The idea is that long work stays visible to the next decision. Idle pooled connections and outstanding requests are different quantities. Even an active connection can be waiting for a slow client or carrying many concurrent streams.

## 4. Work the timeline

This is a **theoretical estimate** for an invented workload. Assume one active upstream connection per unfinished request, no queue, no retries, equal weights and completion events before new arrivals at the same time.

| Arrival | Time | Service duration | Round robin assignment | Finish |
| --- | --- | --- | --- | --- |
| A | 0 ms | 90 ms | East | 90 ms |
| B | 1 ms | 5 ms | West | 6 ms |
| C | 7 ms | 80 ms | East | 87 ms |
| D | 8 ms | 4 ms | West | 12 ms |

At 7 ms, B has finished and A has 83 ms left. East receives C even though West is idle. By 12 ms each peer has started two requests. East has two unfinished requests, West has zero. One connection open for 1 ms is one **connection-millisecond**. East's total is 90 + 80 = 170 and West's is 5 + 4 = 9. Overlapping work means that total is not elapsed wall time.

![Round robin on two workers. East works on A from 0 to 90 milliseconds and also on C from 7 to 87. West only has B from 1 to 6 and D from 8 to 12, then sits idle.](../figures/05-02-turns.svg "Time in milliseconds. Each worker got two requests, so the counts look equal. The two small blue boxes are B and D.")

## 5. When the signal misleads

Least connections could choose a machine running one expensive report over another running three tiny lookups. A new peer with zero connections can attract a rush before its caches warm up. If all requests are equally short, extra state may buy little.

**Affinity**, also called sticky sessions, means trying to return a client to the same peer. A cookie can carry a routing token that names the peer.

The client's address can serve instead. A **hash** is a repeatable calculation that maps an input such as an IP address to a value used to choose a peer. Many shoppers behind one shared address can land together, and moving networks can change their assignment. NGINX `ip_hash` uses the first three parts of an IPv4 address as the key. Different addresses with that prefix normally go to the same available peer. Losing that peer can expose any cart stored only in its memory.

## 6. Knowledge Check

1. At 8 ms in the trace, immediately before D arrives, how many active connections does each peer have? Show which completions you counted.
2. If you reroute C to the least busy peer at 7 ms, which later decision becomes a tie? Why does that change the trace?
3. A branch office shares one public address. What might go wrong with affinity based on client IP?
4. Name a workload where a connection count is a poor estimate of remaining work. What would you measure alongside it?

## 7. Micro-exercise

At 8 ms, suppose East has one job with 82 ms left and West has one with 3 ms left. Least connections breaks a tie in favor of East. Each machine handles only one job at a time. Predict the waiting time for a new job under that rule and under a rule that knows remaining work. State what the proxy would need to know to implement the second rule.

## 8. Feedback and correction

Show your event order before READY. If two traces differ, first check whether they use the same tie rule and the same definition of active.
