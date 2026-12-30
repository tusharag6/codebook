---
mdx:
  format: md
---

# Lesson 03 — What did a successful retry hide?

**Chapter 05** · **Estimated time**: 25 min

## 1. Green responses, slow checkout

The PulseShop catalog still returns HTTP 200, meaning success. Some reads now take an extra 250 ms. One application instance has lost its network path. The customer sees a single response. The proxy may have made several **attempts**, each a separate effort to reach an upstream for that request. This Lesson is about how the proxy decides. Lesson 04 asks whether the remaining servers have room.

## 2. A running process can be unable to serve

A **health check** collects evidence about whether a peer should receive traffic. A liveness check asks if a process can function at all. A readiness check asks whether it can safely take work now. A process warming its required data can be alive and temporarily unready.

**Failover** shifts work away from a failed component to another that can handle it. It needs a signal, a decision about what to remove and a way to return recovered capacity. A **retry** makes another attempt at an operation. A proxy can stop assigning future work to a peer even when it cannot retry the current operation.

## 3. What counts as evidence?

**Passive checks** learn from real traffic. A request fails, and the proxy takes note. With little traffic, a dead peer can go unnoticed for a long time.

NGINX Open Source works this way in a group with several peers. Two settings control it:

- `max_fails` says how many failures are too many.
- `fail_timeout` does two jobs. It is the time in which those failures are counted, and the time the peer is then avoided.

After the pause the peer may receive work again. That does not mean it has recovered, and the next attempt may still fail. NGINX can also bring a returning peer back with a smaller share of the work at first. So “allowed to receive work” and “receiving a full share” are two separate moments.

**Not every bad answer is a failure of the peer.**

| What the proxy sees | Does NGINX count it as a failure? |
| --- | --- |
| Connection refused or timed out | Yes |
| 404 | Never. The server is fine, the page does not exist. |
| 503 | Only if you configure it |

Two settings can surprise you. With a single server in the group, NGINX ignores these limits. And NGINX runs several worker processes. Unless the group shares its state through a `zone`, each worker counts alone, and one worker can avoid a peer while another still uses it.

**Active checks** send small test requests, called probes, on a schedule, even when no customer is around. In NGINX, built-in scheduled HTTP checks need the commercial NGINX Plus.

Docker has its own check. Docker runs programs in isolated environments called **containers** and can test whether each one is healthy. That result stays with Docker. It does not change the list of peers in an Open Source proxy. For every decision, know who made it.

## 4. Reconstruct an incident

Illustrative trace for a read. Assume no response bytes have reached the client and the retry policy permits one more attempt.

![Request 71 starts at 0 milliseconds. The proxy tries peer X, which reaches its connection timeout at 250. The proxy tries peer Y at 251, which returns 200 at 268. The client has the complete response at 270.](../figures/05-03-attempts.svg "The client sees one successful request. The proxy made two attempts, and the first one cost 250 ms.")

A final-status counter records one success. Attempt logs show a failed connection followed by a success. Counting both attempts as new customer requests would double the apparent demand. Looking only at the final 200 would hide the extra wait. Pair the addresses and statuses in order under one request identifier.

## 5. Trade-offs and common traps

**Where the retry stops.** Once response bytes reach the client, appending a second server's answer can corrupt the response. Before that, it depends on what the first server may have done.

- **Connection refused.** The first server received no request, so NGINX can safely try another one.
- **Timeout after sending.** The outcome is uncertain. If a checkout was saved and only the reply got lost, an automatic repeat can charge twice.

An **idempotent** operation has the same intended effect when it is repeated identically. A proxy must not repeat any other kind by itself. By default NGINX does not pass a POST to another peer once it has been sent.

**How sensitive should a check be?** A low failure threshold removes a broken peer quickly, and it also removes a healthy one after a brief hiccup. A high threshold is calmer and leaves customers on a bad peer for longer. Write down which mistake costs your customers more before you choose the number.

A probe that rejects every peer when a shared recommendations service fails can turn a partial outage into a store-wide outage. Choose the smallest safe reason to exclude one peer.

## 6. Knowledge Check

1. Why might users observe slow reads before a passive health check excludes a peer? Which two measurements would you compare?
2. One log shows an accepted order followed by a lost response. Why is trying another peer unsafe? What changes for a read-only lookup?
3. If every probe depends on the same optional service, what evidence could distinguish a bad peer from a shared outage?

## 7. Micro-exercise

Draw a timeline with a failed attempt, an exclusion interval and the first eligible attempt after recovery. Label one moment when the proxy lacks enough information to know whether the application has recovered.

## 8. Feedback and correction

Submit the timeline and your reasoning. Before READY, distinguish a new client request, a retry of the same request and a decision about future traffic. Task 3 in this Chapter lets you watch these events on real servers.
