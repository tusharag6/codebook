---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 21 — Further reading

Choose one question after its Lesson, with all reading optional and never required for READY.

## Lesson 01 — Can you replay the call?

- **[Designing robust and predictable APIs with idempotency](https://stripe.com/blog/idempotency)** — Stripe, 2017. **What happened.** Stripe explains how a payment can succeed while the HTTP client loses the reply. **Why it matters here.** An uncertain outcome changes the evidence needed before another attempt. **Look for** Which identifier must survive a broken connection?

- **[Making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)** — Amazon Builders’ Library, undated. **What happened.** Amazon uses EC2, its virtual server service, to show what can go wrong when a caller wants to start only one machine. **Why it matters here.** Identical inputs can describe two genuine purchases. **Look for** How does the service handle a reused identifier with different intent?

## Lesson 02 — What the second attempt costs

- **[Timeouts, retries, and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)** — Amazon Builders’ Library, 2019. **What happened.** Amazon saw timeouts just after deployments when new connections took longer to establish. **Why it matters here.** The cause of a timeout changes whether delaying another attempt helps. **Look for** Which cost disappeared on an existing connection?

- **[Addressing Cascading Failures](https://sre.google/sre-book/addressing-cascading-failures/)** — Google SRE, 2017. **What happened.** Google describes how retries can keep overloaded servers busy long after demand falls. **Why it matters here.** Per-request limits and total retry traffic answer different questions. **Look for** Which layer should own the retry budget?

## Lesson 03 — When to test recovery

- **[Your Circuit Breaker is Misconfigured](https://shopify.engineering/circuit-breaker-misconfigured)** — Shopify, 2020. **What happened.** Shopify analysed how many workers could remain stuck even with a breaker installed. **Why it matters here.** Recovery traffic still uses capacity. **Look for** Which setting changes how long a trial occupies a worker?

- **[10 Tips for Building Resilient Payment Systems](https://shopify.engineering/building-resilient-payment-systems)** — Shopify, 2022. **What happened.** Shopify faced payment gateways that use different local providers behind one address. **Why it matters here.** A single decision can exclude unrelated buyers. **Look for** Which requests should share evidence of failure?

## Lesson 04 — Containing a slowdown

- **[Avoiding fallback in distributed systems](https://aws.amazon.com/builders-library/avoiding-fallback-in-distributed-systems/)** — Amazon Builders’ Library, 2019. **What happened.** Amazon’s shipping estimate caches failed together. Direct queries overwhelmed a database shared with fulfilment centres. **Why it matters here.** A rarely used alternative can spread an incident. **Look for** Which traffic estimate would you ask for before enabling this alternative?

- **[Bulkhead pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/bulkhead)** — Microsoft Azure, undated. **What happened.** Microsoft traces how requests to a failing service can consume a caller’s connection pool. **Why it matters here.** Separating pools changes who can still work. **Look for** Which resources remain shared after the split?

## After the Tasks

- **[Exponential Backoff and Jitter](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/)** — AWS Architecture Blog, 2015. **What happened.** AWS simulated callers competing to update the same item. **Why it matters here.** The graphs and delay rules reveal details of the retry Task and Experiment, so read after both. **Look for** How do total attempts and peak attempts differ?

- **[Circuit Breaker](https://martinfowler.com/bliki/CircuitBreaker.html)** — Martin Fowler, 2014. **What happened.** Fowler describes callers blocked by a failing remote operation. **Why it matters here.** The code demonstrates a breaker implementation, so compare it only after your attempt. **Look for** How would overlapping calls challenge this example?
