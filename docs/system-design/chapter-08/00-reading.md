---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 08 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — no reply is not "no"

- **[Billing Incident Post-Mortem: Breakdown, Analysis and Root Cause](https://www.twilio.com/en-us/blog/company/communications/billing-incident-post-mortem-breakdown-analysis-and-root-cause-html)** — Twilio, 2013. **What happened.** Twilio charged customers' cards but could not store the new balance. The automatic top-up saw a low balance and charged the same cards again and again. **Why it matters here.** It is arrow 3 from this Lesson, repeated by a program. **Look for** which part of the system was asked for the truth, and why its answer was wrong.
- **[Designing robust and predictable APIs with idempotency](https://stripe.com/blog/idempotency)** — Stripe, 2017. **What happened.** Stripe explains why a payment API must expect broken connections at every point and lets callers repeat requests safely. **Why it matters here.** It draws the same failure points and leads on to the next Lessons. **Look for** what the calling side has to contribute.

## Lesson 02 — trying again

- **[Timeouts, retries, and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)** — AWS, 2019. **What happened.** Amazon learned that retries at several levels turn a small fault into a large one. **Why it matters here.** It contains the multiplication from this Lesson with five levels. **Look for** how Amazon limits retries when most requests fail.
- **[Exponential Backoff And Jitter](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/)** — AWS, 2015. **What happened.** An engineer simulated many callers competing for one record and compared several kinds of pause. **Why it matters here.** You can see the crowd in the charts and watch it dissolve. **Look for** which kind of jitter caused the least work.

## Lesson 03 — one key per intention

- **[Making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)** — AWS, 2021. **What happened.** A caller that asks for one server and gets no answer may end up paying for two. AWS lets callers name each request. **Why it matters here.** It explains why guessing from the content is not enough. **Look for** what should happen when a repeat arrives after the created thing has been deleted.
- **[How to do distributed locking](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html)** — Martin Kleppmann, 2016. **What happened.** The author shows how a program can pause, lose its lock without noticing and then write anyway. **Why it matters here.** It explains why a time-limited lock alone does not protect a payment. Read it again after Lesson 05. **Look for** the difference between a lock that saves work and one that prevents damage.

## Lesson 04 — the record

- **[Idempotent requests](https://docs.stripe.com/api/idempotent_requests)** — Stripe documentation, undated. **What happened.** Stripe publishes which responses it saves, for how long, and what it does when parameters change. **Why it matters here.** It is a real contract to compare with the tables in this Lesson. **Look for** which failures are not saved.
- **[Delivering billions of messages exactly once](https://www.twilio.com/en-us/blog/insights/exactly-once-delivery)** — Segment, 2017. **What happened.** Phones on weak networks sent the same events again, sometimes much later. Segment remembers event identifiers for four weeks to drop repeats. **Why it matters here.** It is a decision about expiry, with the storage bill attached. Read the title critically, since messages still arrive more than once. **Look for** how the system avoids looking up each identifier on disk.

## Lesson 05 — the crash in the middle

- **[October 21 post-incident analysis](https://github.blog/news-insights/company-news/oct21-post-incident-analysis/)** — GitHub, 2018. **What happened.** A connection failed for 43 seconds, and databases switched to another site. Each site then held writes that the other had never seen. Repair took more than a day. **Why it matters here.** A record you have saved can still be missing after a switch-over. **Look for** what GitHub chose to protect, and what it gave up for that.
- **[10 Tips for Building Resilient Payment Systems](https://shopify.engineering/building-resilient-payment-systems)** — Shopify, 2022. **What happened.** A payments engineer collects habits learned from years of incidents. **Why it matters here.** It covers low timeouts, keys and reconciliation in one place. **Look for** what reconciliation finds that keys cannot prevent.

## After the Tasks

These show how to build what the Task asks for. Read them once your own guard works.

- **[Implementing Stripe-like Idempotency Keys in Postgres](https://brandur.org/idempotency-keys)** — Brandur Leach, 2017. **What happened.** The author builds a ride-booking service that charges cards and survives crashes at any step. **Why it matters here.** It replaces the simulated table with a real database and transactions. **Look for** where one transaction ends and the next begins.
- **[Building Resilient GraphQL APIs Using Idempotency](https://shopify.engineering/building-resilient-graphql-apis-using-idempotency)** — Shopify, 2019. **What happened.** Shopify's payment service had to survive lost connections and repeated calls between its own systems. **Why it matters here.** It uses a lock and named steps where your guard uses a lease and "unknown". **Look for** how it continues an attempt that stopped halfway.
