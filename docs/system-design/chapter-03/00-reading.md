---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 03 — Further reading

Read one article after each Lesson and answer its question in your own words. Optional, never required for READY.

## Lesson 01 — one click and an unknown outcome

- **[Designing robust and predictable APIs with idempotency](https://stripe.com/blog/idempotency)** — Stripe, 2017. **What happened.** Stripe lists the points where a payment request can fail, including the case where the work succeeds and the reply is lost. **Why it matters here.** The client sees the same silence in each case. **Look for** Which failure leaves the client unable to tell whether the charge happened?
- **[Tracing at Slack: Thinking in Causal Graphs](https://slack.engineering/tracing-at-slack-thinking-in-causal-graphs/)** — Slack, 2020. **What happened.** Slack found that ordinary request traces did not fit all of its work, such as actions in the desktop client, so it modelled events as a graph. **Why it matters here.** You drew one click as a chain of steps with causes. **Look for** What does each span record?
- **[10 Tips for Building Resilient Payment Systems](https://shopify.engineering/building-resilient-payment-systems)** — Shopify, 2022. **What happened.** A Shopify engineer shares lessons from running payments, such as shorter timeouts and one identifier carried through every service. **Why it matters here.** Support can answer "did the order go through?" only if the steps can be joined. **Look for** How does the shared identifier travel between services?

## Lesson 02 — reused connections

- **[Clouds, caches and connection conundrums](https://incident.io/blog/clouds-caches-and-connection-conundrums)** — incident.io, 2023. **What happened.** After a cloud move, database and cache calls timed out. The application was opening hundreds of new connections a second, which overloaded a network agent on the machine. **Why it matters here.** Opening a connection costs work outside your process too. **Look for** Why did requests to unrelated services time out together?
- **[How we built Pingora, the proxy that connects Cloudflare to the Internet](https://blog.cloudflare.com/how-we-built-pingora-the-proxy-that-connects-cloudflare-to-the-internet/)** — Cloudflare, 2022. **What happened.** In the old proxy, each worker process kept its own connections, so reuse was poor. For one customer, the new design raised reuse from 87.1% to 99.92%. **Why it matters here.** An idle connection helps only if the next request can reach it. **Look for** Why did adding workers make reuse worse?

## Lesson 03 — which limit was reached

- **[How to stop running out of ephemeral ports and start to love long-lived connections](https://blog.cloudflare.com/how-to-stop-running-out-of-ephemeral-ports-and-start-to-love-long-lived-connections/)** — Cloudflare, 2022. **What happened.** Programs that open many outgoing connections can fail with "cannot assign requested address" when local ports run out. **Why it matters here.** It puts real limits on the ports you counted. **Look for** Why does the limit depend on the destination as well as the source?
- **[The complete guide to Go net/http timeouts](https://blog.cloudflare.com/the-complete-guide-to-golang-net-http-timeouts/)** — Cloudflare, 2016. **What happened.** Slow or vanished clients held connections open until servers ran out of file descriptors. **Why it matters here.** Descriptors are the first limit in this Lesson, and here is one way to use them all up. **Look for** Which default setting does the author warn you about?

## Lesson 04 — a limited number of clients

- **[Post-mortem: Exhausted Host Connection Pool](https://blog.val.town/post-mortem-host-connection-pool)** — Val Town, 2024. **What happened.** Deadlocked queries held every connection slot overnight, and no query timeout released them. **Why it matters here.** A full pool can come from long holds and not only from more traffic. **Look for** Which two changes would have shortened the outage?
- **[Database connection exhaustion](https://buttondown.com/blog/incident-0024)** — Buttondown, 2026. **What happened.** The service had two short outages. The database was healthy but had reached its connection limit. **Why it matters here.** The scarce resource was the connection and not the processor. **Look for** Why did the health check keep reporting success?
- **[Database connection exhaustion caused intermittent dashboard and API errors](https://fly.io/infra-log/database-connection-exhaustion/)** — Fly.io, 2026. **What happened.** Many background processes each kept their own pool. Together they held about 2,000 connections, and hourly jobs and deploys added more. **Why it matters here.** The database sees the sum of all pools, not the size you set in one. **Look for** Why did a deploy make the total worse for a while?

## Lesson 05 — when the caller stops waiting

- **[gRPC and Deadlines](https://grpc.io/blog/deadlines/)** — gRPC, 2018. **What happened.** The authors explain what a server wastes when a client has no deadline or has already given up. **Why it matters here.** Your checkout can finish work that nobody will see. **Look for** When should a server check whether the call was cancelled?
- **[All you need to know about timeouts](https://engineering.zalando.com/posts/2023/07/all-you-need-to-know-about-timeouts.html)** — Zalando, 2023. **What happened.** Zalando describes how to choose a timeout from measured latency and an accepted rate of false timeouts. **Why it matters here.** It links the percentiles from Chapter 01 to a number in your code. **Look for** What does choosing p99.9 as the limit cost you?
- **[Addressing Cascading Failures](https://sre.google/sre-book/addressing-cascading-failures/)** — Google, undated. **What happened.** Google describes services that spend their time on requests whose callers have already left, until the overload spreads. **Why it matters here.** One absolute deadline passed down the call chain stops that waste. **Look for** In its example of three servers, how much time does the last one receive?

## After the Tasks

- **[About Pool Sizing](https://github.com/brettwooldridge/HikariCP/wiki/About-Pool-Sizing)** — HikariCP, 2021. **What happened.** In a load test, making the pool smaller cut response time from about 100 milliseconds to about 2. **Why it matters here.** Read it after the pool Task because it gives a sizing formula. **Look for** Which mix of work does the page call the hardest to tune?
- **[Making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)** — Amazon, undated. **What happened.** Amazon needed callers to retry after an unclear result without creating a second resource. **Why it matters here.** It continues from the unknown outcome in Lesson 01 and previews Chapter 08. **Look for** Why is it risky to guess that two identical requests are duplicates?
